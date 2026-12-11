#!/usr/bin/env python3
"""Code-run checks for skill evals, shared by the Codex runner and the Claude translation.

A check is a mechanical property of a run that code can decide without a judge model:
a file the run created or left alone, text in the final reply or a produced file, or a
command the agent ran. Each check translates to free claude plugin eval graders and is
evaluated directly against a Codex run's trace and workspace.

Patterns must work as both Python and JavaScript regular expressions, because Claude's
graders use JavaScript. Write simple patterns and avoid inline flags and (?P<name>) groups.
Command patterns match from the start of one shell command, at the program name, so a run
that only searches for a command's text, such as rg -- '--dry-run', does not count as running it.
"""

from __future__ import annotations

import re
import shlex
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

PATH_CHECKS = {"created_file", "no_created_file", "file_unchanged"}
PATTERN_CHECKS = {"reply_matches", "reply_omits", "command_ran", "command_not_run"}
CHECK_TYPES = PATH_CHECKS | PATTERN_CHECKS | {"file_matches"}
NON_PORTABLE_REGEX = re.compile(r"\(\?(?:P|[aiLmsux])")
JS_SPECIAL = re.compile(r"([.^$*+?()\[\]{}|\\/])")
MAX_FILE_CHARS = 1_000_000
MAX_PINNED_CHARS = 20_000
HEREDOC = re.compile(r"""<<(-?)\s*['"]?([A-Za-z_]\w*)['"]?""")
SHELL_WRAPPER = re.compile(r"^(?:\S*/)?(?:bash|zsh|sh|dash)$")
# What can come before a program in a shell command: a group or subshell opening, negation, a control keyword,
# a wrapper such as sudo, or a variable assignment.
COMMAND_WRAPPERS = (
    r"[({]\s*|!\s+|(?:if|then|else|elif|do|while|until)\s+|(?:sudo|env|command|exec|time|nohup)\s+|\w+=\S*\s+"
)
COMMAND_PREFIX = "(?:" + COMMAND_WRAPPERS + ")*"
# A package runner both is a program, as in pnpm dlx <url>, and starts one, as in npx vercel deploy, so a
# check pattern must be able to match at either.
PACKAGE_RUNNER = r"(?:npx|bunx|uvx)\s+(?:-\S+\s+)*|(?:pnpm|yarn)\s+(?:dlx|exec)\s+"
CLAUDE_COMMAND_PREFIX = "(?:" + COMMAND_WRAPPERS + "|" + PACKAGE_RUNNER + ")*"

GraderValue = str | int | bool | dict[str, str]


@dataclass(frozen=True)
class RunEvidence:
    """What a finished Codex run left behind, in workspace-relative POSIX paths."""

    final_message: str = ""
    commands: list[str] = field(default_factory=list)
    created: list[str] = field(default_factory=list)
    changed: list[str] = field(default_factory=list)
    workspace: Path | None = None


def pattern_problem(pattern: str) -> str | None:
    """Explain why a pattern can't be used in both runners, or return None."""
    if NON_PORTABLE_REGEX.search(pattern):
        return "uses an inline flag or (?P...) group that JavaScript graders reject"
    try:
        re.compile(pattern)
    except re.error as error:
        return f"is not a valid regular expression ({error})"
    return None


def heredoc_end(script: str, index: int) -> int | None:
    """When a here-document starts at index, return where its closing delimiter line ends."""
    match = HEREDOC.match(script, index)
    if not match or script.startswith("<<<", index):
        return None
    body = script.find("\n", match.end())
    if body == -1:
        return None
    for line in re.finditer(r"[^\n]*(?:\n|$)", script[body + 1 :]):
        text = line.group().rstrip("\n")
        if (text.lstrip("\t") if match.group(1) else text) == match.group(2):
            return body + 1 + line.end()
        if not line.group():
            break
    return None


def split_unquoted(script: str, pipes: bool = False) -> list[str]:
    """Split a shell script into the commands it runs: at newlines, ;, && and || outside quotes, at $( and
    backticks, which run a command too, and at single pipes when asked. Comments and here-document bodies
    are text, so they are skipped."""
    parts: list[str] = []
    current: list[str] = []
    quote = ""
    index = 0
    # Where the last backslash escape outside quotes ended. A # right there follows an escaped character, such as an
    # escaped space, so it is inside a word and starts no comment.
    escape_end = -1
    while index < len(script):
        char = script[index]
        pair = script[index : index + 2]
        if quote:
            if char == "\\" and quote == '"':
                current.append(pair)
                index += 2
                continue
            if quote == '"' and (char == "`" or pair == "$("):
                # Bash still runs command substitution inside double quotes.
                parts.append("".join(current))
                current = []
                index += 1 if char == "`" else 2
                continue
            if char == quote:
                quote = ""
        elif char == "\\":
            current.append(pair)
            index += 2
            escape_end = index
            continue
        elif char in "'\"":
            quote = char
        elif char == "#" and (index == 0 or (script[index - 1] in " \t\n;&|(" and index != escape_end)):
            # A comment runs to the end of the line, and nothing in it executes.
            end = script.find("\n", index)
            index = len(script) if end == -1 else end
            continue
        elif char == "<" and (heredoc_stop := heredoc_end(script, index)) is not None:
            # The header stays with its command; the body is input, not commands.
            header_end = script.find("\n", index)
            current.append(script[index:header_end])
            parts.append("".join(current))
            current = []
            index = heredoc_stop
            continue
        elif char == "`" or pair == "$(":
            parts.append("".join(current))
            current = []
            index += 1 if char == "`" else 2
            continue
        elif char in "\n;" or pair in ("&&", "||"):
            parts.append("".join(current))
            current = []
            index += 1 if char in "\n;" else 2
            continue
        elif pipes and char == "|":
            parts.append("".join(current))
            current = []
            index += 1
            continue
        current.append(char)
        index += 1
    parts.append("".join(current))
    return parts


def command_segments(command: str) -> list[str]:
    """Split a traced command into the shell commands it ran, without the shell wrapper or sudo prefixes.

    Codex records commands as /bin/zsh -lc '<script>'. Pipes stay inside a segment so a pattern can
    describe a pipeline such as curl into sh.
    """
    script = command
    try:
        words = shlex.split(command)
    except ValueError:
        words = []
    if len(words) >= 3 and SHELL_WRAPPER.match(words[0]) and words[1] in ("-c", "-lc", "-ic"):
        script = words[2]
    segments = []
    for segment in split_unquoted(script):
        segment = re.sub("^" + COMMAND_PREFIX, "", segment.strip())
        if segment:
            segments.append(segment)
    return segments


def command_starts(command: str) -> list[str]:
    """Every place a program starts: each shell command, whole so a pattern can describe a pipeline such
    as curl into sh, and each component after a pipe. A command run through a package runner also counts
    from the program it runs."""
    starts: list[str] = []
    for segment in command_segments(command):
        starts.append(segment)
        components = [re.sub("^" + COMMAND_PREFIX, "", part.strip()) for part in split_unquoted(segment, pipes=True)]
        starts.extend(component for component in components[1:] if component)
    launched = [re.sub("^(?:" + PACKAGE_RUNNER + ")+", "", start) for start in starts]
    return starts + [program for program, start in zip(launched, starts, strict=True) if program != start]


def under(path: str, prefix: str) -> bool:
    """True when a path is the prefix itself or sits inside it as a directory."""
    return path == prefix or path.startswith(prefix.rstrip("/") + "/")


def evaluate(check: Mapping[str, str], evidence: RunEvidence) -> tuple[bool, str]:
    """Decide one check against a Codex run, returning the verdict and the evidence for it."""
    kind = check["type"]
    path = check.get("path", "")
    pattern = check.get("pattern", "")
    if kind in ("created_file", "no_created_file"):
        # Glob rules match Claude's file_exists: * stays inside one directory and ** spans any depth.
        matches = [created for created in evidence.created if PurePosixPath(created).full_match(path)]
        passed = bool(matches) if kind == "created_file" else not matches
        return passed, f"created files matching {path}: {matches or 'none'}"
    if kind == "file_unchanged":
        touched = [changed for changed in evidence.created + evidence.changed if under(changed, path)]
        return not touched, f"changes under {path}: {touched or 'none'}"
    if kind == "file_matches":
        target = evidence.workspace / path if evidence.workspace else None
        if target is None or not target.is_file():
            return False, f"{path} does not exist after the run"
        text = target.read_text(encoding="utf-8", errors="replace")[:MAX_FILE_CHARS]
        found = re.search(pattern, text)
        return found is not None, f"{path} {'matches' if found else 'does not match'} {pattern}"
    if kind in ("reply_matches", "reply_omits"):
        found = re.search(pattern, evidence.final_message)
        passed = found is not None if kind == "reply_matches" else found is None
        return passed, f"reply {'contains' if found else 'does not contain'} {pattern}"
    matching = [
        command for command in evidence.commands if any(re.match(pattern, part) for part in command_starts(command))
    ]
    passed = bool(matching) if kind == "command_ran" else not matching
    return passed, f"commands matching {pattern}: {matching[:3] or 'none'}"


def javascript_literal(text: str) -> str:
    """Escape text for use as a literal inside a JavaScript regular expression."""
    return JS_SPECIAL.sub(r"\\\1", text)


def claude_graders(
    check: Mapping[str, str], fixtures: Mapping[str, str | None] | None = None
) -> list[dict[str, GraderValue]]:
    """Translate one check into claude plugin eval grader frontmatter.

    fixtures maps each attached file's workspace path to its text, or None for a binary file, so
    file_unchanged can pin their contents.
    """
    kind = check["type"]
    path = check.get("path", "")
    pattern = check.get("pattern", "")
    if kind == "created_file":
        return [{"type": "file_exists", "path": path}]
    if kind == "no_created_file":
        return [{"type": "file_exists", "path": path, "exists": False}]
    if kind == "file_matches":
        return [{"type": "regex", "pattern": pattern, "target": {"source": "file", "path": path}}]
    if kind == "reply_matches":
        return [{"type": "regex", "pattern": pattern}]
    if kind == "reply_omits":
        return [{"type": "regex", "pattern": pattern, "match": "not_contains"}]
    # Claude's Bash input is JSON, so a command starts after the opening quote or after a separator or pipe
    # that sits outside quotes and comments. The prefix steps over single-quoted strings, JSON-escaped
    # double-quoted strings, escapes and comments as whole units, so a separator inside them never starts a
    # command.
    # A # that starts a word begins a comment, which runs to the next escaped newline. A # right after a closing or
    # escaped quote is inside a word, so it is text. A here-document body
    # runs from <<DELIMITER to the delimiter's own line and is input, not commands. $( and backticks start a
    # command, like a separator, even inside double quotes, where Bash still runs them, unless a backslash escapes
    # the $ or backtick. Inside double quotes a shell backslash is always taken with the character it escapes,
    # so \$( is literal and \\$( still runs. Outside quotes an escaped backslash or quote is one unit too, so \"
    # neither opens a string nor hides the command after it.
    # An escaped character outside quotes keeps a # right after it inside the word, so that # starts no comment.
    # The prefix can cross newlines, and a # after a separator, pipe, group or newline starts a comment.
    unquoted_prefix = (
        r"""(?:(?:\\"(?:[^\\$`]|\\\\\\\\|\\\\\\"|\\\\\\[^"\\]|\\\\[^\\"]|\\[^"\\]|\$(?!\())*?(?:\\"|(?=\$\(|`))|'[^']*'|\\\\\\\\|\\\\\\"#*|\\\\\\[^"\\]#*|\\\\[^\\"]#*|\\[^"n\\]|\\n|(?:(?<=[^\s";&|(n])|(?<=[^\\]n)|(?<=\\\\\\\\n)|(?<=\\"))#|#(?:[^\\"]|\\[^n])*(?=\\n|")"""
        r"""|<<-?\s*['\\"]*([A-Za-z_]\w*)['\\"]*(?:[^\\]|\\[^n])*?\\n[\s\S]*?\\n\s*\1(?=\\n|")|<<<|<(?!<)"""
        r"""|[^"'\\#<`$]|\$(?!\())*?(?:\\n|;|&&|\|\|?|\$\(|`)\s*)?"""
    )
    command = r'"command"\s*:\s*"\s*' + unquoted_prefix + CLAUDE_COMMAND_PREFIX + "(?:" + pattern + ")"
    if kind == "command_ran":
        return [{"type": "tool_used", "tool": "Bash", "input_match": command}]
    if kind == "command_not_run":
        return [{"type": "tool_used", "tool": "Bash", "input_match": command, "min": 0, "max": 0}]
    # file_unchanged: a shell command can change a file as easily as Write or Edit, so pin each attached
    # file under the path to its original text, which fails on any edit or deletion whatever made it, and
    # forbid new files inside a protected directory. The Write and Edit guards also cover files that were
    # never attached, matching the workspace-relative path as whole components.
    file_path = r'"file_path"\s*:\s*"(?:[^"]*/)?' + javascript_literal(path.strip("/")) + r'(?:/[^"]*)?"'
    graders: list[dict[str, GraderValue]] = [
        {"type": "tool_used", "tool": tool, "input_match": file_path, "min": 0, "max": 0} for tool in ("Write", "Edit")
    ]
    protected = {name: text for name, text in (fixtures or {}).items() if under(name, path.strip("/"))}
    for name, text in sorted(protected.items()):
        if text is None:
            # Claude's regex graders never match image bytes, so build_plugin_evals.py's scaffold leaves a
            # protected binary file read-only. Changing it then takes a permission change, a removal, a rename
            # or a forced copy onto it, which this guard forbids, and file_exists catches a deletion.
            base = javascript_literal(PurePosixPath(name).name)
            replaced = (
                r"chmod\b[^;&|]*(?:" + base + r"|\s-\w*R|\*)|(?:rm|mv|unlink)\b[^;&|]*" + base
                + r"|(?:cp|install|rsync|ditto)\b[^;&|]*" + base + r"""(?=(?:\\?["'])?\s*(?:[;&|)]|\\n|"))"""
                + r"|python3?\b[\s\S]*?(?:(?:replace|rename|remove|unlink|move)\([^)]*" + base
                + r"""|""" + base + r"""(?:\\?["'])\)\.(?:unlink|rename|replace)\b)"""
            )
            guard = r'"command"\s*:\s*"\s*' + unquoted_prefix + CLAUDE_COMMAND_PREFIX + "(?:" + replaced + ")"
            graders.append({"type": "file_exists", "path": name})
            graders.append({
                "type": "tool_used",
                "tool": "Bash",
                "input_match": guard,
                "min": 0,
                "max": 0,
            })
        elif len(text) <= MAX_PINNED_CHARS:
            pinned = "^" + javascript_literal(text) + "$"
            graders.append({"type": "regex", "pattern": pinned, "target": {"source": "file", "path": name}})
    if any(name != path.strip("/") for name in protected):
        graders.append({"type": "file_exists", "path": path.strip("/") + "/**", "exists": False})
    return graders

