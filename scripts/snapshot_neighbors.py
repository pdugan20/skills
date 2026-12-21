#!/usr/bin/env python3
"""Snapshot the public skills installed beside this collection into evals/neighbors.json.

Runs codex debug prompt-input with the user's configuration in an empty directory, which lists every
installed skill as Codex shows it without calling a model. A skill is kept only when its source is
public: Codex's system skills, Apple's Xcode skills, plugins from public marketplaces, or a skill that
agent-tooling's skills-lock.json locks from a public repository other than this one. Personal and
organization skills, and this collection's own skills, stay out of the snapshot.
"""

from __future__ import annotations

import argparse
import datetime
import functools
import json
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

from run_codex_evals import NEIGHBORS, RunnerError, skill_catalog

HOME = Path.home()
PLUGIN_CACHE = HOME / ".codex" / "plugins" / "cache"
PUBLIC_MARKETPLACES = {
    "claude-plugins-official", "cloudflare", "firebase", "mintlify-marketplace",
    "openai-bundled", "openai-curated-remote", "openai-primary-runtime",
}
DEFAULT_LOCK = HOME / "Documents" / "Github" / "agent-tooling" / "skills-lock.json"
THIS_REPOSITORY = "pdugan20/skills"


@functools.cache
def is_public_repository(source: str) -> bool:
    """True only when GitHub reports the repository as public; a private or unreachable one is not."""
    result = subprocess.run(["gh", "api", f"repos/{source}", "--jq", ".private"],
                            capture_output=True, text=True, check=False)
    return result.returncode == 0 and result.stdout.strip() == "false"


def source_of(
    skill_file: Path,
    locks: dict[str, str],
    agent_tooling: Path,
    is_public: Callable[[str], bool] = is_public_repository,
) -> str | None:
    """Where a listed skill comes from when that source is public, or None to leave it out."""
    real = skill_file.resolve()
    home = HOME.resolve()
    cache = PLUGIN_CACHE.resolve()
    if real.is_relative_to(home / ".codex" / "skills" / ".system"):
        return "codex-system"
    if real.is_relative_to(home / ".agents" / "xcode-skills"):
        return "xcode"
    if real.is_relative_to(cache):
        marketplace = real.relative_to(cache).parts[0]
        return f"plugin:{marketplace}" if marketplace in PUBLIC_MARKETPLACES else None
    locked = locks.get(real.parent.name)
    if real.is_relative_to(agent_tooling.resolve()) and locked and locked != THIS_REPOSITORY and is_public(locked):
        return locked
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--lock", type=Path, default=DEFAULT_LOCK, help="agent-tooling's skills-lock.json")
    args = parser.parse_args(argv)
    locks = {name: entry["source"] for name, entry in json.loads(args.lock.read_text())["skills"].items()}
    with tempfile.TemporaryDirectory() as empty:
        subprocess.run(["git", "init", "--quiet"], cwd=empty, check=True)
        # Stubs require descriptions even when the default routing prompt omits them.
        command = ["codex", "debug", "prompt-input", "--disable", "omit_skill_descriptions", "hi"]
        listing = subprocess.run(command, cwd=empty, capture_output=True, text=True, check=True).stdout
    version = subprocess.run(["codex", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    try:
        catalog = skill_catalog(listing)
    except RunnerError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    neighbors = []
    seen: set[str] = set()
    for (name, path), description in sorted(catalog.items()):
        source = source_of(path, locks, args.lock.parent)
        if source is not None:
            if not description.strip() or name in seen:
                print("ERROR: public skills need descriptions and unique names. Check codex debug prompt-input.",
                      file=sys.stderr)
                return 1
            seen.add(name)
            neighbors.append({"name": name, "description": description, "source": source})
    if not neighbors:
        print("ERROR: no public skills found; is Codex installed with its usual configuration?", file=sys.stderr)
        return 1
    snapshot = {"codex_version": version, "date": datetime.date.today().isoformat(), "listed": len(catalog),
                "skills": neighbors}
    NEIGHBORS.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Kept {len(neighbors)} of {len(catalog)} listed skills in {NEIGHBORS.relative_to(NEIGHBORS.parents[1])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
