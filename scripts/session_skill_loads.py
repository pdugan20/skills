#!/usr/bin/env python3
"""Count how often this collection's skills load in real local Codex and Claude Code sessions.

Reads the session logs on this machine (~/.codex/sessions and ~/.claude/projects) and
prints aggregate counts only. A session counts as a load when one of its tool calls reads
or invokes the skill. Sessions working inside a checkout of this repository are reported
separately as authoring, because editing a skill reads its SKILL.md without using it, and a
session that reads four or more of these skills as a survey, which is research rather than use.
Requests that mention a skill's typical terms without loading it are listed as candidates
for routing review; their excerpts go only to the optional --details file, which belongs
in the ignored agent-skills-workspace/ directory.
"""

from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CODEX_SESSIONS = Path.home() / ".codex" / "sessions"
CLAUDE_PROJECTS = Path.home() / ".claude" / "projects"
# Messages the runtime adds in the user's turn start with instructions or a tag such as <hook_prompt>,
# <system-reminder> or <send_user_message_question_reply>. A request that starts with a Markdown link is real.
INJECTED = re.compile(r"^(?:# AGENTS\.md|<[a-z][a-z0-9_-]*[\s>/])")
SURVEY_SIZE = 4
# Phrases a request for the skill typically contains. They only flag sessions for review.
TERMS = {
    "align-ui-to-design-system": ("design system", "design-system"),
    "analyze-ui-video": ("screen recording", "recording of", ".mov", ".mp4"),
    "animate-watercolor": ("watercolor",),
    "audit-design-system-health": ("design system", "design-system", "design drift"),
    "bootstrap-repository": ("new repo", "new repository", "bootstrap", "set up a repo"),
    "capture-feature": ("review bundle", "capture the feature"),
    "code-native-ui-ideation": ("brainstorm", "directions", "variants"),
    "feature-delivery": ("rollout", "ship this feature", "end to end"),
    "feature-spike": ("spike", "proof of concept", "feasib"),
    "generate-mintlify-reference": ("mintlify",),
    "integrate-app-intents": ("app intent", "siri", "shortcuts", "spotlight"),
    "repair-photographic-assets": ("repair the photo", "photo repair", "retouch"),
    "review-deployment-constraints": ("deployment constraint",),
    "review-mintlify-docs": ("mintlify",),
    "run-remote-dev-server": ("tailscale serve", "remote dev", "dev server"),
    "scaffold-mintlify-site": ("mintlify",),
    "tune-mobile-client-performance": ("jank", "hitch", "stutter", "dropped frames", "scroll performance"),
    "write-mintlify-changelog": ("changelog.mdx", "mintlify changelog"),
}


@dataclass
class Session:
    source: str
    path: Path
    cwd: str = ""
    requests: list[str] = field(default_factory=list)
    loaded: set[str] = field(default_factory=set)


def skill_names(root: Path = ROOT) -> list[str]:
    return sorted(path.parent.name for path in (root / "skills").glob("*/SKILL.md"))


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


def recent(event: dict[str, Any], since: datetime | None) -> bool:
    """Keep events inside the reporting window. A resumed or copied log can be new on disk but old inside."""
    stamp = event.get("timestamp")
    if since is None or not isinstance(stamp, str):
        return True
    try:
        return datetime.fromisoformat(stamp.replace("Z", "+00:00")) >= since
    except ValueError:
        return True


def codex_session(path: Path, names: list[str], since: datetime | None = None) -> Session:
    session = Session("codex", path)
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "skills_instructions" in line and "SKILL.md" in line:
            continue  # the starting skill list names every skill's path without loading any
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        payload = event.get("payload") or {}
        kind = payload.get("type")
        if "session_meta" in (event.get("type"), kind) or "turn_context" in (event.get("type"), kind):
            session.cwd = session.cwd or str(payload.get("cwd", ""))
        elif not recent(event, since):
            continue
        elif kind == "message" and payload.get("role") == "user":
            request = text_of(payload.get("content")).strip()
            if request and not INJECTED.match(request):
                session.requests.append(request)
        elif kind in ("function_call", "custom_tool_call", "local_shell_call"):
            command = payload.get("arguments") or payload.get("input") or payload.get("action") or ""
            session.loaded |= shell_reads(str(command), names)
    return session


def claude_session(path: Path, names: list[str], since: datetime | None = None) -> Session:
    session = Session("claude", path)
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        session.cwd = session.cwd or str(event.get("cwd", ""))
        if not recent(event, since):
            continue
        message = event.get("message") or {}
        request = text_of(message.get("content")).strip()
        if event.get("type") == "user" and request and not INJECTED.match(request):
            session.requests.append(request)
        if event.get("type") == "assistant":
            for part in message.get("content", []) if isinstance(message.get("content"), list) else []:
                if isinstance(part, dict) and part.get("type") == "tool_use":
                    session.loaded |= claude_loads(part, names)
    return session


def sessions(days: int, names: list[str]) -> Iterator[Session]:
    cutoff = time.time() - days * 86400
    since = datetime.now(UTC) - timedelta(days=days)
    # File times only skip logs that can't hold recent events; event timestamps set the actual window.
    for path in sorted(CODEX_SESSIONS.rglob("*.jsonl")):
        if path.stat().st_mtime >= cutoff:
            yield codex_session(path, names, since)
    for path in sorted(CLAUDE_PROJECTS.glob("*/*.jsonl")):
        if path.stat().st_mtime >= cutoff:
            yield claude_session(path, names, since)


def is_authoring(cwd: str) -> bool:
    """A session in a checkout of this repository, where reading SKILL.md is editing, not use."""
    directory = Path(cwd) if cwd else None
    while directory is not None and directory != directory.parent:
        manifest = directory / "plugin.json"
        if manifest.is_file() and '"name": "patrick-skills"' in manifest.read_text(encoding="utf-8", errors="ignore"):
            return True
        directory = directory.parent
    return False


def explicit(skill: str, requests: list[str]) -> bool:
    return any(re.search(rf"[$/@]{re.escape(skill)}\b|:{re.escape(skill)}\b", request) for request in requests)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--days", type=int, default=60)
    parser.add_argument("--details", type=Path, help="write request excerpts for review to this local file")
    args = parser.parse_args(argv)

    names = skill_names()
    counts: dict[str, Counter[str]] = {name: Counter() for name in names}
    details: list[dict[str, Any]] = []
    total = Counter[str]()
    for session in sessions(args.days, names):
        total[session.source] += 1
        authoring = is_authoring(session.cwd)
        first = session.requests[0] if session.requests else ""
        excerpt = first[:400]
        survey = len(session.loaded) >= SURVEY_SIZE
        for name in names:
            if name in session.loaded:
                if authoring:
                    kind = "authoring"
                elif survey:
                    kind = "survey"
                else:
                    kind = "explicit" if explicit(name, session.requests) else "implicit"
                counts[name][kind] += 1
                details.append({"skill": name, "kind": kind, "source": session.source, "request": excerpt})
            elif not authoring and any(term in first.lower() for term in TERMS.get(name, ())):
                counts[name]["unloaded mention"] += 1
                details.append(
                    {"skill": name, "kind": "unloaded mention", "source": session.source, "request": excerpt}
                )

    print(f"Sessions in the last {args.days} days: {total['codex']} Codex, {total['claude']} Claude Code")
    columns = ("implicit", "explicit", "survey", "authoring", "unloaded mention")
    print(f"{'skill':32}" + "".join(f"{column:>18}" for column in columns))
    for name in names:
        print(f"{name:32}" + "".join(f"{counts[name][column]:18}" for column in columns))
    if args.details:
        args.details.parent.mkdir(parents=True, exist_ok=True)
        args.details.write_text(json.dumps(details, indent=2), encoding="utf-8")
        print(f"Request excerpts for review: {args.details}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
