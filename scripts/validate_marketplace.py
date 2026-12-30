#!/usr/bin/env python3
"""Check that the Claude Code and Codex marketplaces list the same released plugins."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
# Plugin IDs end in this name, so changing it breaks every existing install.
MARKETPLACE = "patrick-plugins"
PLUGINS = {"claudelint": "pdugan20/claudelint", "patrick-skills": "pdugan20/skills"}


def entries(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {entry["name"]: entry for entry in manifest["plugins"]}


def validate(root: Path = ROOT) -> list[str]:
    claude: dict[str, Any] = json.loads((root / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    codex: dict[str, Any] = json.loads((root / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    errors = []
    for client, manifest in (("Claude", claude), ("Codex", codex)):
        if manifest["name"] != MARKETPLACE:
            errors.append(f"{client} marketplace must be named {MARKETPLACE}")
        if set(entries(manifest)) != set(PLUGINS):
            errors.append(f"{client} marketplace must list {', '.join(sorted(PLUGINS))}")
    if errors:
        return errors
    for name, repository in PLUGINS.items():
        listed, codex_entry = entries(claude)[name], entries(codex)[name]
        version = str(listed.get("version"))
        if not re.fullmatch(r"\d+\.\d+\.\d+", version):
            errors.append(f"{name} needs a released version")
        if listed["source"] != {"source": "github", "repo": repository, "ref": f"v{version}"}:
            errors.append(f"Claude must install {name} from {repository} at v{version}")
        if codex_entry["source"] != {
            "source": "url",
            "url": f"https://github.com/{repository}.git",
            "ref": f"v{version}",
        }:
            errors.append(f"Codex must install {name} from {repository} at v{version}")
    return errors


def main() -> int:
    errors = validate()
    print("\n".join(errors) or "Marketplaces match.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
