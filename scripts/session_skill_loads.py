#!/usr/bin/env python3
"""Count how often each installed skill loads in real local Codex and Claude Code sessions.

Covers every skill linked into ~/.agents/skills, ~/.codex/skills and the local skill groups, grouped
by the repository its files come from. Reads the session logs on this machine (~/.codex/sessions,
~/.codex/archived_sessions and ~/.claude/projects) and prints counts and skill names only.

A session counts as a load when one of its tool calls reads or invokes the skill, or when the
runtime puts a skill the person named into the chat. Sessions working inside a checkout that
supplies skills are reported separately as authoring, because editing a skill reads its SKILL.md
without using it, and a session that reads many skills as a survey, which is research rather
than use.

A possible miss is a typed request whose words are close to a skill's description in a session
that could use the skill and never loaded it. It is a candidate for review, not a verdict: the
match compares words, not meaning. Request excerpts go only to the optional --details file, which
belongs in the ignored agent-skills-workspace/ directory.

Plugins are counted by chat, from Codex logs only. A chat uses a plugin when it reads one of the
plugin's skills or calls one of its tools. A subagent's use counts for the chat that started it.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import tomllib
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from itertools import pairwise
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CODEX_LOGS = (Path.home() / ".codex" / "sessions", Path.home() / ".codex" / "archived_sessions")
CLAUDE_PROJECTS = Path.home() / ".claude" / "projects"
SKILL_FOLDERS = (
    Path.home() / ".agents" / "skills",
    Path.home() / ".codex" / "skills",
    # Links to the skills that load through local plugin groups.
    Path.home() / ".codex" / "local" / "skill-groups" / "sources",
    Path.home() / ".codex" / "skills" / ".system",
)
CODEX_CONFIG = Path.home() / ".codex" / "config.toml"
PLUGIN_CACHE = Path.home() / ".codex" / "plugins" / "cache"
# Plugins from the ChatGPT account aren't in config.toml. Everything in this folder is installed.
ACCOUNT_PLUGINS = "openai-curated-remote"
# Plugins that come with the app, and groups made of skills that are already counted one by one.
SKIPPED_MARKETS = {"openai-bundled", "openai-primary-runtime", "skill-groups"}
# A connected app's tools are named after the app. One plugin's app goes by another name there.
APP_NAMES = {"pages": "chatgpt_space"}
# Messages the runtime adds in the user's turn start with instructions or a tag such as <hook_prompt>,
# <system-reminder> or <send_user_message_question_reply>. A request that starts with a Markdown link is real.
INJECTED = re.compile(r"^(?:# AGENTS\.md|<[a-z][a-z0-9_-]*[\s>/])")
# Motion and release work can load several skills at once, so only a wide read is a survey.
SURVEY_SIZE = 9
# Codex shortens descriptions to fit a long list. Below this average, little more than the name is left.
SHORT_DESCRIPTION = 100
# How close a request must be to a description, from 0 to 1, and how many words they must share. At these
# settings, checked on 60 days of logs, the closest skill had really loaded in about a third of matches.
MATCH_SCORE = 0.13
MATCH_WORDS = 3
PHRASE_WEIGHT = 0.7
# A pasted brief mentions too much to match one skill, so only the start of a request is compared.
REQUEST_WORDS = 200


@dataclass(frozen=True)
class Skill:
    name: str
    source: str = ""
    description: str = ""
    automatic: bool = True


@dataclass(frozen=True)
class Plugin:
    identifier: str
    name: str
    skills: int
    # How the names of its tools start, after "mcp__".
    tools: tuple[str, ...]
    # When its folder was made here. An update can remake the folder, so it may be older than this.
    since: str


@dataclass
class Session:
    source: str
    path: Path
    cwd: str = ""
    repository: str = ""
    identifier: str = ""
    parent: str = ""
    # False when an agent, a schedule or a script started the session, so its requests aren't typed.
    typed: bool = True
    # Whether anything happened inside the reporting window.
    active: bool = False
    # When the session started. Codex keeps the skill list it was given then, even in later weeks.
    started: str | None = None
    # The average length of a description in that list, or 0 when it only gave names.
    description_length: float = 0.0
    # The skills the session's own list offered, and whether that list described them.
    offered: set[str] | None = None
    described: bool | None = None
    requests: list[str] = field(default_factory=list)
    loaded: set[str] = field(default_factory=set)
    named: set[str] = field(default_factory=set)
    served: set[str] = field(default_factory=set)
    # Plugins the starting skill list included, the plugin skills it read, and the tools it called.
    plugins: set[str] = field(default_factory=set)
    plugin_skills: set[tuple[str, str]] = field(default_factory=set)
    tools: set[str] = field(default_factory=set)


def git(directory: Path, *arguments: str) -> str:
    result = subprocess.run(["git", "-C", str(directory), *arguments], capture_output=True, text=True, check=False)
    return result.stdout.strip()


def repository_name(url: str) -> str:
    return re.sub(r"\.git$", "", url.rstrip("/")).rsplit("/", 1)[-1].rsplit(":", 1)[-1]


def frontmatter(text: str) -> dict[str, str]:
    """Top-level keys of a SKILL.md header, with quoted, folded and wrapped values joined."""
    match = re.match(r"---\n(.*?)\n---", text, re.DOTALL)
    values: dict[str, str] = {}
    key = ""
    for line in match.group(1).splitlines() if match else []:
        entry = re.match(r"([A-Za-z][\w-]*):\s*(.*)", line)
        if entry:
            key = entry.group(1)
            values[key] = "" if re.fullmatch(r"[>|][+-]?", entry.group(2)) else entry.group(2)
        elif key and line.startswith((" ", "\t")):
            values[key] = f"{values[key]} {line.strip()}".strip()
    return {name: value.strip("\"'") for name, value in values.items()}


def repository_of(directory: Path) -> str:
    """The name of the repository a folder is in, from its remote or else its own folder."""
    return repository_name(
        git(directory, "remote", "get-url", "origin") or git(directory, "rev-parse", "--show-toplevel")
    )


def installed_skills(folders: Iterable[Path] = SKILL_FOLDERS) -> list[Skill]:
    """Every installed skill, with the repository its real files are in. The first copy of a name wins."""
    skills: dict[str, Skill] = {}
    sources: dict[Path, str] = {}
    for folder in folders:
        for entry in sorted(folder.iterdir()) if folder.is_dir() else []:
            if entry.name in skills or not (entry / "SKILL.md").is_file():
                continue
            real = (entry / "SKILL.md").resolve().parent
            if real.parent not in sources:
                fallback = "codex-system" if real.parent.name == ".system" else real.parent.name
                sources[real.parent] = repository_of(real) or fallback
            header = frontmatter((real / "SKILL.md").read_text(encoding="utf-8", errors="ignore"))
            metadata = real / "agents" / "openai.yaml"
            policy = metadata.read_text(encoding="utf-8", errors="ignore") if metadata.is_file() else ""
            automatic = header.get("disable-model-invocation") != "true" and not re.search(
                r"allow_implicit_invocation:\s*false", policy
            )
            skills[entry.name] = Skill(entry.name, sources[real.parent], header.get("description", ""), automatic)
    return sorted(skills.values(), key=lambda skill: (skill.source, skill.name))


def json_file(path: Path) -> dict[str, Any]:
    return record(json.loads(path.read_text(encoding="utf-8"))) if path.is_file() else {}


def tool_prefix(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", re.sub(r"\(.*?\)", "", name).lower()).strip("_")


def installed_plugins(cache: Path = PLUGIN_CACHE, config: Path = CODEX_CONFIG) -> list[Plugin]:
    """Every plugin installed in Codex, apart from the ones that come with the app."""
    settings = tomllib.loads(config.read_text(encoding="utf-8")) if config.is_file() else {}
    found = []
    for folder in sorted(cache.glob("*/*/")):
        market, identifier = folder.parent.name, f"{folder.name}@{folder.parent.name}"
        versions = sorted(folder.glob("*/"), key=lambda path: path.stat().st_mtime)
        listed = market == ACCOUNT_PLUGINS or identifier in record(settings.get("plugins"))
        if market in SKIPPED_MARKETS or not listed or not versions:
            continue
        version = versions[-1]
        manifest = json_file(version / ".codex-plugin/plugin.json") or json_file(version / ".claude-plugin/plugin.json")
        servers = manifest.get("mcpServers")
        if not isinstance(servers, dict):
            declared = json_file(version / ".mcp.json")
            servers = declared.get("mcpServers", declared)
        apps = list(record(json_file(version / ".app.json").get("apps")))
        shown = str(record(manifest.get("interface")).get("displayName") or "")
        names = [shown, *apps, folder.name]
        name = next((name for name in names if name and not name.startswith("app-")), folder.name)
        # Two underscores follow a server's name and one follows an app's, which tells "design" from "design_search".
        tools = {f"{tool_prefix(server)}__" for server in record(servers)}
        if apps:
            tools |= {f"codex_apps__{tool_prefix(app)}_" for app in [name, *apps]}
            tools |= {f"codex_apps__{APP_NAMES[folder.name]}_"} if folder.name in APP_NAMES else set()
        status = folder.stat()
        made = datetime.fromtimestamp(getattr(status, "st_birthtime", status.st_mtime))
        skills = len(list(version.glob("skills/*/SKILL.md")))
        label = name if shown else name.replace("-", " ").title()
        found.append(Plugin(identifier, label, skills, tuple(sorted(tools)), f"{made:%Y-%m-%d}"))
    return found


def text_of(content: Any) -> str:
    """The text a person typed: a plain string, or the text blocks of a list, skipping tool results."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            str(part.get("text", ""))
            for part in content
            if isinstance(part, dict) and part.get("type") in ("text", "input_text")
        )
    return ""


READ_COMMANDS = r"\b(?:cat|sed|head|tail|less|more|nl|bat|awk|view)\b"


def shell_reads(text: str, names: list[str]) -> set[str]:
    """Skills whose SKILL.md a shell command reads. A path that only appears in written text doesn't count."""
    if "/SKILL.md" not in text:
        return set()
    return {
        name
        for name in names
        if re.search(READ_COMMANDS + r"[^;&|\n]*?(?:^|[/\s'\"])" + re.escape(name) + r"/SKILL\.md", text)
    }


def claude_loads(tool: dict[str, Any], names: list[str]) -> set[str]:
    """Skills a Claude tool call invokes or reads: the Skill tool, Read on SKILL.md, or a shell read."""
    name = tool.get("name")
    arguments = tool.get("input") or {}
    if name == "Skill":
        match = re.fullmatch(r"(?:[\w-]+:)?([a-z0-9-]+)", str(arguments.get("skill", "")))
        return {match.group(1)} & set(names) if match else set()
    if name == "Read":
        path = str(arguments.get("file_path", ""))
        return {skill for skill in names if path.endswith(f"/{skill}/SKILL.md")}
    if name == "Bash":
        return shell_reads(str(arguments.get("command", "")), names)
    return set()


Window = tuple[datetime, datetime]


def recent(event: dict[str, Any], window: Window | None) -> bool:
    """Keep events inside the reporting window. A resumed or copied log can be new on disk but old inside."""
    stamp = event.get("timestamp")
    if window is None or stamp is None:
        return True
    try:
        return window[0] <= datetime.fromisoformat(str(stamp).replace("Z", "+00:00")) < window[1]
    except (TypeError, ValueError):
        return False  # not a time, or a time without a zone, so it can't be placed in a week


def record(value: Any) -> dict[str, Any]:
    """A JSON object, or an empty one when an odd log line holds something else."""
    return value if isinstance(value, dict) else {}


def log_lines(path: Path) -> Iterator[str]:
    """Lines of a session log. Codex compresses older logs with Zstandard."""
    if path.suffix != ".zst":
        with path.open(encoding="utf-8", errors="ignore") as stream:
            yield from stream
        return
    with subprocess.Popen(
        ["zstd", "-dcq", str(path)], stdout=subprocess.PIPE, encoding="utf-8", errors="ignore"
    ) as process:
        assert process.stdout is not None
        yield from process.stdout
    if process.returncode:
        raise RuntimeError(f"zstd could not read {path}")


# The event kinds that matter. Checking the start of a line avoids parsing gigabytes of other events.
CODEX_EVENT = re.compile(r'"(?:session_meta|turn_context|message|[a-z_]*_call(?:_output)?)"')
SKILL_FILE = re.compile(r"/SKILL\.md")
# The header a tool prints when it shows a SKILL.md, which finds skills read through a shell loop.
PRINTED_HEADER = re.compile(r"(?:^|\n)---\nname: [\"']?([a-z0-9-]+)[\"']?\n")
NAMED_SKILL = re.compile(r"^<skill>\s*<name>(?:[\w-]+:)?([a-z0-9-]+)</name>")
PLUGIN_SKILL = re.compile(r"plugins/cache/([\w.-]+)/([\w.-]+)/[^/\s\"'\\]+/skills/([\w.-]+)/SKILL\.md")
CALLED_TOOL = re.compile(r"\btools(?:\.|\[[\"'])mcp__(\w+)(?:[\"']\])?\s*\(")
LISTED_SKILL = re.compile(r"^- (?:[\w-]+:)?([a-z0-9-]+): (.*?)\s*\(file: ", re.MULTILINE)


def codex_metadata(session: Session, payload: dict[str, Any]) -> None:
    session.cwd = session.cwd or str(payload.get("cwd", ""))
    if session.identifier or "id" not in payload:
        return
    session.identifier = str(payload["id"])
    session.started = str(payload["timestamp"]) if payload.get("timestamp") else None
    session.parent = str(payload.get("parent_thread_id") or "")
    session.repository = repository_name(str(record(payload.get("git")).get("repository_url") or ""))
    session.typed = payload.get("thread_source", "user") == "user" and payload.get("originator") != "codex_exec"


def plugin_skills(text: str) -> set[tuple[str, str]]:
    return {(f"{plugin}@{market}", skill) for market, plugin, skill in PLUGIN_SKILL.findall(text)}


def read_plugin_skills(command: str) -> set[tuple[str, str]]:
    """Plugin skills a shell command reads. A path that another part of the command uses doesn't count."""
    found: set[tuple[str, str]] = set()
    for part in re.split(r"[;&|\n]|\\n", command):
        read = re.search(READ_COMMANDS, part)
        found |= plugin_skills(part[read.end() :]) if read else set()
    return found


def listed_plugins(text: str) -> set[str]:
    """The plugins in a starting skill list, which shortens each path to an alias for its folder."""
    folders = dict(re.findall(r"^- `(r\d+)` = `([^`]+)`$", text, re.MULTILINE))
    paths = (f"{folders.get(alias, '')}/{rest}" for alias, rest in re.findall(r"\(file: (r\d+)/([^)]+)\)", text))
    return {plugin for path in paths for plugin, _ in plugin_skills(path)}


def called_tools(payload: dict[str, Any]) -> set[str]:
    """Plugin and connector tools a call uses, by themselves or from a script. Naming one in text doesn't count."""
    called = "__".join(str(payload[key]) for key in ("namespace", "name") if payload.get(key))
    direct = {called.removeprefix("mcp__")} if called.startswith("mcp__") else set()
    return {tool.lower() for tool in direct | set(CALLED_TOOL.findall(str(payload.get("input") or "")))}


def typed_request(text: str) -> str:
    """The request itself, without the attachment list the desktop app puts above it."""
    return re.split(r"(?:^|\n)## My request[^\n]*\n", text)[-1].strip()


def codex_session(path: Path, names: list[str], window: Window | None = None) -> Session:
    session = Session("codex", path)
    reads: set[str] = set()
    for line in log_lines(path):
        if not CODEX_EVENT.search(line, 0, 400):
            continue
        try:
            event = record(json.loads(line))
        except json.JSONDecodeError:
            continue
        payload = record(event.get("payload"))
        kind = payload.get("type")
        if "session_meta" in (event.get("type"), kind) or "turn_context" in (event.get("type"), kind):
            codex_metadata(session, payload)
        elif kind == "message" and "<skills_instructions>" in line:
            # The starting skill list names every skill's path without loading any.
            listing = text_of(payload.get("content"))
            session.plugins |= listed_plugins(listing)
            listed = LISTED_SKILL.findall(listing)
            if listed:
                if session.offered is None:
                    session.description_length = sum(len(text) for _, text in listed) / len(listed)
                session.offered = (session.offered or set()) | {name for name, _ in listed}
                session.described = bool(session.described) or any(text for _, text in listed)
        elif not recent(event, window):
            continue
        else:
            session.active = True
        if kind == "message" and payload.get("role") == "user":
            request = typed_request(text_of(payload.get("content")))
            named = NAMED_SKILL.match(request)
            if named:
                session.plugin_skills |= plugin_skills(request)
                session.loaded |= {named.group(1)} & set(names)
                session.named |= {named.group(1)} & set(names)
            elif request and not INJECTED.match(request):
                session.requests.append(request)
        elif kind in ("function_call", "custom_tool_call", "local_shell_call"):
            command = str(payload.get("arguments") or payload.get("input") or payload.get("action") or "")
            session.loaded |= shell_reads(command, names)
            session.tools |= called_tools(payload)
            session.plugin_skills |= read_plugin_skills(command)
            if SKILL_FILE.search(command) and re.search(READ_COMMANDS, command):
                reads.add(str(payload.get("call_id", "")))
        elif str(kind).endswith("_call_output") and payload.get("call_id") in reads:
            output = payload.get("output")
            shown = output if isinstance(output, str) else text_of(output)
            session.loaded |= set(PRINTED_HEADER.findall(shown.replace("\\n", "\n"))) & set(names)
    return session


def claude_session(path: Path, names: list[str], window: Window | None = None) -> Session:
    session = Session("claude", path)
    for line in log_lines(path):
        try:
            event = record(json.loads(line))
        except json.JSONDecodeError:
            continue
        session.cwd = session.cwd or str(event.get("cwd", ""))
        # The SDK starts evaluations and reviews. Nobody typed their requests.
        session.typed = session.typed and not str(event.get("entrypoint", "")).startswith("sdk")
        if not recent(event, window):
            continue
        session.active = True
        message = record(event.get("message"))
        request = text_of(message.get("content")).strip()
        if event.get("type") == "user" and request and not INJECTED.match(request):
            session.requests.append(request)
        if event.get("type") == "assistant":
            for part in message.get("content", []) if isinstance(message.get("content"), list) else []:
                if isinstance(part, dict) and part.get("type") == "tool_use":
                    session.loaded |= claude_loads(part, names)
    return session


def sessions(window: Window, names: list[str]) -> Iterator[Session]:
    # File times only skip logs that can't hold recent events; event timestamps set the actual window.
    cutoff = window[0].timestamp()
    for folder in CODEX_LOGS:
        for path in sorted([*folder.rglob("*.jsonl"), *folder.rglob("*.jsonl.zst")]):
            if path.stat().st_mtime >= cutoff:
                yield codex_session(path, names, window)
    for path in sorted(CLAUDE_PROJECTS.glob("*/*.jsonl")):
        if path.stat().st_mtime >= cutoff:
            yield claude_session(path, names, window)


def is_authoring(session: Session, repositories: set[str]) -> bool:
    """A session in a checkout that supplies skills, where reading SKILL.md is editing, not use."""
    if session.repository:
        return session.repository in repositories
    directory = Path(session.cwd) if session.cwd else None
    while directory is not None and directory != directory.parent:
        if (directory / ".git").exists():
            return repository_of(directory) in repositories
        directory = directory.parent
    return False


def explicit(skill: str, requests: list[str]) -> bool:
    return any(re.search(rf"[$/@]{re.escape(skill)}\b|:{re.escape(skill)}\b", request) for request in requests)


def share_loads(found: list[Session]) -> None:
    """Credit a chat with the skills its subagents loaded, so handing work off isn't a miss."""
    chats = {session.identifier: session for session in found if session.identifier}
    for session in found:
        parent, seen = chats.get(session.parent), {session.identifier}
        while parent is not None and parent.identifier not in seen:
            parent.served |= session.loaded
            seen.add(parent.identifier)
            parent = chats.get(parent.parent)


def plugin_counts(found: list[Session], plugins: list[Plugin]) -> list[dict[str, Any]]:
    """How many chats had each plugin's skills in their list, and how many used its skills or tools."""
    parents = {session.identifier: session.parent for session in found if session.identifier}

    def chat(session: Session) -> str:
        current, seen = session.identifier or str(session.path), set()
        while parents.get(current) and current not in seen:
            seen.add(current)
            current = parents[current]
        return current

    listed, by_skill, by_tool = (defaultdict[str, set[str]](set) for _ in range(3))
    for session in found:
        if not session.active or session.source != "codex":
            continue
        for identifier in session.plugins:
            listed[identifier].add(chat(session))
        if len(session.loaded | {skill for _, skill in session.plugin_skills}) < SURVEY_SIZE:
            for identifier, _ in session.plugin_skills:
                by_skill[identifier].add(chat(session))
        for plugin in plugins:
            if any(tool.startswith(plugin.tools) for tool in session.tools):
                by_tool[plugin.identifier].add(chat(session))
    return [
        {
            "id": plugin.identifier,
            "name": plugin.name,
            "skills": plugin.skills,
            "since": plugin.since,
            "listed": len(listed[plugin.identifier]),
            "used": len(by_skill[plugin.identifier] | by_tool[plugin.identifier]),
            "by skill": len(by_skill[plugin.identifier]),
            "by tool": len(by_tool[plugin.identifier]),
        }
        for plugin in plugins
    ]


STOP_WORDS = frozenset(
    "a about all also an and any are as at be been before but by can could do does for from get had has have how i if "
    "in into is it its just like me more my need needs no not now of on one only or other our out over please rather "
    "should so some such than that the their them then there these they this those to too up us use used uses using "
    "want was way we were what when where whether which who why will with without would you your".split()
)


def words(text: str) -> list[str]:
    """Lowercase words with common endings removed, so "animations" and "animating" both become "animat"."""
    found = []
    for word in re.findall(r"[a-z][a-z0-9]+", re.sub(r"https?://\S+|\S*/\S*/\S*", " ", text.lower())):
        if word not in STOP_WORDS:
            found.append(re.sub(r"(?:ations?|ating|ated|ates?|ings?|ed|es|s|e)$", "", word) if len(word) > 4 else word)
    return found


def purpose(skill: Skill) -> str:
    """The name and the parts of a description that say when to use the skill, without its exclusions."""
    parts = re.split(r"(?<=[.;])\s+", skill.description)
    wanted = [part for part in parts if not re.match(r"(?:skip|not|do not|don't|never)\b", part, re.IGNORECASE)]
    return f"{skill.name.replace('-', ' ')} {' '.join(wanted)}"


def terms(text: str) -> set[str]:
    """The words in a text and the two-word phrases inside each clause."""
    found: set[str] = set()
    for clause in re.split(r"[.,;:()\"\n]|\band\b|\bor\b", text):
        clause_words = words(clause)
        found.update(clause_words)
        found.update(f"{first} {second}" for first, second in pairwise(clause_words))
    return found


class Matcher:
    """Finds the skill whose description is closest to a request, favoring terms that few descriptions
    and few requests use. Everything it knows comes from the installed skills and the requests."""

    def __init__(self, skills: list[Skill], requests: list[str]) -> None:
        described = {skill.name: terms(purpose(skill)) for skill in skills if skill.automatic}
        in_skills = Counter(term for found in described.values() for term in found)
        in_requests = Counter(term for request in requests for term in self.asked(request))
        self.weights = {
            term: (PHRASE_WEIGHT if " " in term else 1.0)
            * math.log(1 + len(described) / count)
            * math.log(1 + (1 + len(requests)) / (1 + in_requests[term]))
            for term, count in in_skills.items()
        }
        self.vectors = {name: self.vector(found) for name, found in described.items()}

    @staticmethod
    def asked(request: str) -> set[str]:
        return terms(" ".join(re.findall(r"\S+\s*", request)[:REQUEST_WORDS]))

    def vector(self, found: set[str]) -> dict[str, float]:
        weighted = {term: self.weights[term] for term in found if term in self.weights}
        length = math.sqrt(sum(weight * weight for weight in weighted.values()))
        return {term: weight / length for term, weight in weighted.items()} if length else {}

    def closest(self, request: str) -> tuple[float, str]:
        asked = self.vector(self.asked(request))
        best = (0.0, "")
        for name, vector in self.vectors.items():
            shared = asked.keys() & vector.keys()
            score = sum(asked[term] * vector[term] for term in shared)
            if sum(" " not in term for term in shared) >= MATCH_WORDS and score >= MATCH_SCORE:
                best = max(best, (score, name))
        return best


def possible_misses(session: Session, skills: list[Skill], matcher: Matcher) -> dict[str, tuple[float, str]]:
    """Skills the session could have used, that a typed request resembles, and that never loaded."""
    if not session.typed:
        return {}
    known = {skill.name for skill in skills}
    available = known if session.offered is None else known & session.offered
    missing = available - session.loaded - session.served
    misses: dict[str, tuple[float, str]] = {}
    for request in session.requests:
        for name in missing:
            if explicit(name, [request]):
                misses[name] = (1.0, request)
        score, name = matcher.closest(request)
        if name in missing and score > misses.get(name, (0.0, ""))[0]:
            misses[name] = (score, request)
    return misses


COLUMNS = ("implicit", "explicit", "survey", "authoring", "possible miss")
PLUGIN_COLUMNS = ("listed", "used", "by skill", "by tool")


def report(window: Window) -> dict[str, Any]:
    """Counts by skill for the window, plus the review details that must stay on this machine."""
    skills = installed_skills()
    names = [skill.name for skill in skills]
    found = list(sessions(window, names))
    share_loads(found)
    repositories = {skill.source for skill in skills}
    authoring = {session.path: is_authoring(session, repositories) for session in found}
    active = [session for session in found if session.active]
    using = [session for session in active if not authoring[session.path]]
    matcher = Matcher(skills, [request for session in using if session.typed for request in session.requests])
    counts: dict[str, Counter[str]] = {name: Counter() for name in names}
    details: list[dict[str, Any]] = []
    repeated: set[tuple[str, str]] = set()

    def add(session: Session, name: str, kind: str, request: str, score: float = 0.0) -> None:
        counts[name][kind] += 1
        details.append(
            {
                "skill": name,
                "kind": kind,
                "source": session.source,
                "log": session.path.name,
                "score": round(score, 3),
                "described": session.described,
                "request": request[:600],
            }
        )

    for session in active:
        first = session.requests[0] if session.requests else ""
        for name in session.loaded:
            if authoring[session.path]:
                kind = "authoring"
            elif len(session.loaded) >= SURVEY_SIZE:
                kind = "survey"
            else:
                kind = "explicit" if name in session.named or explicit(name, session.requests) else "implicit"
            add(session, name, kind, first)
        if not authoring[session.path] and len(session.loaded) < SURVEY_SIZE:
            for name, (score, request) in possible_misses(session, skills, matcher).items():
                if (name, request) in repeated:
                    continue  # the same prompt run again, such as a test, says nothing new
                repeated.add((name, request))
                add(session, name, "possible miss", request, score)

    # A chat from an earlier week still shows that week's settings, so only new chats count here.
    listed = [
        session
        for session in active
        if session.offered is not None and recent({"timestamp": session.started}, window)
    ]
    return {
        "sessions": Counter(session.source for session in active),
        "typed": sum(session.typed for session in active),
        "listed": len(listed),
        "described": sum(bool(session.described) for session in listed),
        "shortened": sum(0 < session.description_length < SHORT_DESCRIPTION for session in listed),
        "skills": [
            {"name": skill.name, "source": skill.source, "automatic": skill.automatic}
            | {column: counts[skill.name][column] for column in COLUMNS}
            for skill in skills
        ],
        "plugins": plugin_counts(found, installed_plugins()),
        "details": details,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--days", type=int, default=60)
    parser.add_argument(
        "--until", type=datetime.fromisoformat, help="local date or time to count back from, now by default"
    )
    parser.add_argument("--json", action="store_true", help="print the counts as JSON, without any request text")
    parser.add_argument("--details", type=Path, help="write request excerpts for review to this local file")
    args = parser.parse_args(argv)
    if shutil.which("zstd") is None:
        parser.error("zstd is not installed, and Codex compresses its older session logs with it")

    # Count back on the local calendar, so a week that crosses a clock change still starts at midnight.
    until = args.until or datetime.now()
    start = until - timedelta(days=args.days)
    result = report((start.astimezone(UTC), until.astimezone(UTC)))
    details = result.pop("details")
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        total = result["sessions"]
        end = f"{until:%Y-%m-%d}"
        print(f"Sessions in the {args.days} days to {end}: {total['codex']} Codex, {total['claude']} Claude Code")
        print(
            f"New sessions with skill descriptions: {result['described']} of {result['listed']}, "
            f"{result['shortened']} of them cut to under {SHORT_DESCRIPTION} characters on average"
        )
        source = None
        for skill in result["skills"]:
            if skill["source"] != source:
                source = skill["source"]
                print(f"\n{source:32}" + "".join(f"{column:>15}" for column in COLUMNS))
            print(f"{skill['name']:32}" + "".join(f"{skill[column]:15}" for column in COLUMNS))
        print(f"\n{'plugins':32}" + "".join(f"{column:>15}" for column in PLUGIN_COLUMNS))
        for plugin in sorted(result["plugins"], key=lambda plugin: (-plugin["used"], plugin["id"])):
            print(f"{plugin['name']:32}" + "".join(f"{plugin[column]:15}" for column in PLUGIN_COLUMNS))
    if args.details:
        args.details.parent.mkdir(parents=True, exist_ok=True)
        args.details.write_text(json.dumps(details, indent=2), encoding="utf-8")
        if not args.json:
            print(f"Request excerpts for review: {args.details}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
