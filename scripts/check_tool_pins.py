#!/usr/bin/env python3
"""Check that tool versions pinned outside package manifests agree and stay current.

Dependabot updates npm, uv, and GitHub Actions dependencies. It cannot read versions
written into npm scripts, workflow inputs, or documentation, so this script lists those
pins, confirms every occurrence of a tool names the same version, and with --online
reports pins that a release older than the cooldown has passed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import cast
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
COOLDOWN = timedelta(days=7)
VERSION = r"(\d+\.\d+\.\d+)"


@dataclass(frozen=True)
class Occurrence:
    path: str
    pattern: str


@dataclass(frozen=True)
class Pin:
    name: str
    source: str
    occurrences: tuple[Occurrence, ...]


PINS = (
    Pin(
        "Skills CLI",
        "npm:skills",
        (
            Occurrence("package.json", rf"skills@{VERSION}"),
            Occurrence("scripts/refresh_skills_sh.mjs", rf'cliVersion = "{VERSION}"'),
            Occurrence("scripts/test_installation.mjs", rf'"skills@{VERSION}"'),
            Occurrence("docs/skill-authoring.md", rf"skills@{VERSION}"),
        ),
    ),
    Pin(
        "skill-validator",
        "github:agent-ecosystem/skill-validator",
        (
            Occurrence(".github/actions/setup-repository/action.yml", rf"SKILL_VALIDATOR_VERSION: {VERSION}"),
            Occurrence("CONTRIBUTING.md", rf"skill-validator@v{VERSION}"),
            Occurrence("docs/skill-authoring.md", rf"Version `v{VERSION}` is pinned"),
        ),
    ),
    Pin(
        "actionlint",
        "github:rhysd/actionlint",
        (Occurrence(".github/workflows/ci.yml", rf"ACTIONLINT_VERSION: {VERSION}"),),
    ),
    Pin(
        "zizmor",
        "github:zizmorcore/zizmor",
        (Occurrence(".github/workflows/ci.yml", rf"zizmor-action@[\s\S]*?version: v{VERSION}"),),
    ),
    Pin(
        "uv",
        "github:astral-sh/uv",
        (
            Occurrence(".github/actions/setup-repository/action.yml", rf'setup-uv@[\s\S]*?version: "{VERSION}"'),
            Occurrence(".github/workflows/skills-sh.yml", rf'setup-uv@[\s\S]*?version: "{VERSION}"'),
            Occurrence(".github/workflows/tool-pins.yml", rf'setup-uv@[\s\S]*?version: "{VERSION}"'),
        ),
    ),
)


def pinned_versions(pin: Pin, root: Path = ROOT) -> dict[str, set[str]]:
    """Map each file to the versions it pins for this tool."""
    found: dict[str, set[str]] = {}
    for occurrence in pin.occurrences:
        text = (root / occurrence.path).read_text(encoding="utf-8")
        found[occurrence.path] = set(re.findall(occurrence.pattern, text))
    return found


def consistency_errors(pins: tuple[Pin, ...] = PINS, root: Path = ROOT) -> list[str]:
    errors = []
    for pin in pins:
        found = pinned_versions(pin, root)
        missing = [path for path, versions in found.items() if not versions]
        if missing:
            errors.append(f"{pin.name}: no pinned version found in {', '.join(missing)}")
        distinct = set().union(*found.values())
        if len(distinct) > 1:
            errors.append(f"{pin.name}: files disagree on the version ({', '.join(sorted(distinct))})")
    return errors


def fetch_json(url: str) -> object:
    headers = {"Accept": "application/json", "User-Agent": "pdugan20-skills-tool-pins"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def release_history(source: str) -> list[tuple[str, datetime]]:
    """Return a source's stable releases with their publication times."""
    kind, name = source.split(":", 1)
    if kind == "npm":
        document = cast(dict[str, dict[str, str]], fetch_json(f"https://registry.npmjs.org/{name}"))
        entries = [
            (version, published)
            for version, published in document["time"].items()
            if version not in {"created", "modified"}
        ]
    else:
        url = f"https://api.github.com/repos/{name}/releases?per_page=100"
        listing = cast(list[dict[str, object]], fetch_json(url))
        entries = [
            (str(release["tag_name"]).removeprefix("v"), str(release["published_at"]))
            for release in listing
            if not release["draft"] and not release["prerelease"]
        ]
    return [
        (version, datetime.fromisoformat(published.replace("Z", "+00:00")))
        for version, published in entries
        if re.fullmatch(VERSION, version)
    ]


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def newest_eligible(releases: list[tuple[str, datetime]], now: datetime) -> tuple[str, datetime] | None:
    """Pick the newest release that has been out at least as long as the cooldown."""
    eligible = [release for release in releases if now - release[1] >= COOLDOWN]
    return max(eligible, key=lambda release: version_key(release[0]), default=None)


def outdated_pins(now: datetime, pins: tuple[Pin, ...] = PINS, root: Path = ROOT) -> list[str]:
    """Report pins behind the newest release that has cleared the cooldown."""
    reports = []
    for pin in pins:
        pinned = max(set().union(*pinned_versions(pin, root).values()), key=version_key)
        newest = newest_eligible(release_history(pin.source), now)
        if newest and version_key(newest[0]) > version_key(pinned):
            reports.append(f"{pin.name}: pinned {pinned}, {newest[0]} released {newest[1].date().isoformat()}")
    return reports


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="also compare pins with the latest releases")
    args = parser.parse_args(argv)

    problems = consistency_errors()
    if args.online and not problems:
        problems = outdated_pins(datetime.now(UTC))
    for problem in problems:
        print(f"ERROR: {problem}", file=sys.stderr)
    if not problems:
        print(f"{len(PINS)} pinned tools agree" + (" and are current" if args.online else ""))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
