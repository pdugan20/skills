"""Exercise the distributed comparator with real static PNG files and the eval fixtures."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from eval_paths import eval_dir
from PIL import Image

SKILL = Path(__file__).resolve().parents[1] / "skills" / "compare-ui-pixels"
FIXTURES = eval_dir(SKILL) / "fixtures"


class ComparePixelsTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def compare(self, code: int, left: Path, right: Path, *args: Path | str) -> dict[str, Any]:
        result = subprocess.run(
            [sys.executable, "-I", SKILL / "scripts" / "compare.py", left, right, *args],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        report: dict[str, Any] = json.loads(result.stdout)
        self.assertEqual(report["status"], ["identical", "changed", "invalid"][code])
        return report

    def test_reference_outputs_match_real_comparisons(self) -> None:
        references = json.loads((eval_dir(SKILL) / "references.json").read_text())
        for reference, name, code in zip(references, ("opacity", "matrix", "export"), (1, 0, 2), strict=True):
            with self.subTest(name=name):
                inputs = FIXTURES / name
                actual = self.compare(code, inputs / "before", inputs / "after")
                command = reference["pass"]["commands"][-1]
                self.assertEqual(command["exit_code"], code)
                self.assertEqual(actual, json.loads(command["output"]))

    def test_alpha_only_change_produces_exact_mask(self) -> None:
        inputs = FIXTURES / "opacity"
        masks = self.root / "masks"
        report = self.compare(1, inputs / "before", inputs / "after", "--masks", masks)
        self.assertEqual(report["pairs"][0]["bounds"], [5, 8, 6, 9])
        with Image.open(masks / "save.png") as mask:
            self.assertEqual(mask.histogram()[255], 1)
            self.assertEqual(mask.getpixel((5, 8)), 255)

    def test_missing_pair_takes_precedence_over_rgb_change(self) -> None:
        left, right = self.root / "a", self.root / "b"
        for folder in (left, right):
            (folder / "sub").mkdir(parents=True)
        self.compare(2, left, right)
        image = Image.new("RGB", (3, 2), "white")
        image.save(left / "sub/save.png")
        image.save(left / "dark.png")
        image.putpixel((0, 1), (254, 255, 255))
        image.save(right / "sub/save.png")
        report = self.compare(2, left, right)
        missing, changed = report["pairs"]
        self.assertEqual((missing["name"], missing["status"]), ("dark.png", "invalid"))
        self.assertEqual((changed["name"], changed["changed"], changed["bounds"]), ("sub/save.png", 1, [0, 1, 1, 2]))

    def test_invalid_inputs_and_mask_destinations(self) -> None:
        a, b = self.root / "a.png", self.root / "b.png"
        Image.new("RGB", (1, 1)).save(a)
        Image.new("RGB", (2, 1)).save(b)
        self.compare(2, a, a)
        self.compare(2, a, b)
        Image.new("I;16", (1, 1)).save(b)
        self.compare(2, a, b)
        b.write_bytes(a.read_bytes())
        self.compare(0, a, b)
        self.compare(2, a, b, "--masks", self.root)
        self.compare(2, self.root, FIXTURES / "matrix/before", "--masks", self.root / "out")
        self.assertFalse((self.root / "out").exists())

    def test_rejects_linked_files_and_directories(self) -> None:
        before, after = self.root / "before", self.root / "after"
        before.mkdir()
        after.mkdir()
        original = self.root / "original.png"
        Image.new("RGB", (2, 2)).save(original)
        (after / "save.png").write_bytes(original.read_bytes())
        link = before / "save.png"
        link.symlink_to(original)
        self.compare(2, link, after / "save.png")
        self.compare(2, before, after)
        link.unlink()
        link.write_bytes(original.read_bytes())
        alias = self.root / "alias"
        alias.symlink_to(before, target_is_directory=True)
        self.compare(2, alias, after)
        (before / "nested").symlink_to(after, target_is_directory=True)
        self.compare(2, before, after)
