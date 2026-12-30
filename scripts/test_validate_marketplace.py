from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Any

import validate_marketplace as marketplace

CLAUDE = ".claude-plugin/marketplace.json"
CODEX = ".agents/plugins/marketplace.json"


class MarketplaceTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for name in (CLAUDE, CODEX):
            (self.root / name).parent.mkdir(parents=True)
            shutil.copy(marketplace.ROOT / name, self.root / name)

    def edit(self, name: str, change: Callable[[dict[str, Any]], object]) -> list[str]:
        path = self.root / name
        manifest = json.loads(path.read_text(encoding="utf-8"))
        change(manifest)
        path.write_text(json.dumps(manifest), encoding="utf-8")
        return marketplace.validate(self.root)

    def test_repository_marketplaces_match(self) -> None:
        self.assertEqual(marketplace.validate(self.root), [])

    def test_name_is_fixed(self) -> None:
        errors = self.edit(CODEX, lambda manifest: manifest.update(name="skills"))
        self.assertEqual(errors, ["Codex marketplace must be named patrick-plugins"])

    def test_missing_plugin(self) -> None:
        errors = self.edit(CLAUDE, lambda manifest: manifest["plugins"].pop())
        self.assertIn("Claude marketplace must list claudelint, patrick-skills", errors)

    def test_version_changed_in_one_place(self) -> None:
        errors = self.edit(CODEX, lambda manifest: manifest["plugins"][1]["source"].update(ref="v9.9.9"))
        self.assertEqual(len(errors), 1)
        self.assertIn("Codex must install patrick-skills", errors[0])

    def test_branch_instead_of_a_release(self) -> None:
        errors = self.edit(CLAUDE, lambda manifest: manifest["plugins"][1]["source"].update(ref="main"))
        self.assertEqual(len(errors), 1)
        self.assertIn("Claude must install patrick-skills", errors[0])

    def test_another_repository(self) -> None:
        errors = self.edit(CLAUDE, lambda manifest: manifest["plugins"][1]["source"].update(repo="someone/skills"))
        self.assertEqual(len(errors), 1)
        self.assertIn("Claude must install patrick-skills", errors[0])


if __name__ == "__main__":
    unittest.main()
