#!/usr/bin/env python3
"""Tests for the pinned tool version check."""

from __future__ import annotations

import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import check_tool_pins
from check_tool_pins import Occurrence, Pin

PIN = Pin(
    "Example",
    "npm:example",
    (
        Occurrence("a.txt", rf"example@{check_tool_pins.VERSION}"),
        Occurrence("b.txt", rf"example@{check_tool_pins.VERSION}"),
    ),
)


class ToolPinTests(unittest.TestCase):
    def write(self, root: Path, a: str, b: str) -> None:
        (root / "a.txt").write_text(a, encoding="utf-8")
        (root / "b.txt").write_text(b, encoding="utf-8")

    def test_repository_pins_agree(self) -> None:
        self.assertEqual(check_tool_pins.consistency_errors(), [])

    def test_reports_files_that_disagree(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "npx example@1.2.3", "npx example@1.3.0")
            errors = check_tool_pins.consistency_errors((PIN,), root)
        self.assertEqual(errors, ["Example: files disagree on the version (1.2.3, 1.3.0)"])

    def test_reports_a_missing_pin(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "npx example@1.2.3", "no version here")
            errors = check_tool_pins.consistency_errors((PIN,), root)
        self.assertEqual(errors, ["Example: no pinned version found in b.txt"])

    def test_outdated_uses_the_newest_release_past_the_cooldown(self) -> None:
        now = datetime(2026, 12, 10, tzinfo=UTC)
        history = [
            ("1.2.3", datetime(2026, 9, 1, tzinfo=UTC)),
            ("1.3.0", datetime(2026, 11, 1, tzinfo=UTC)),
            ("1.3.1", datetime(2026, 12, 9, tzinfo=UTC)),
        ]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "example@1.2.3", "example@1.2.3")
            with patch.object(check_tool_pins, "release_history", return_value=history):
                reports = check_tool_pins.outdated_pins(now, (PIN,), root)
        self.assertEqual(reports, ["Example: pinned 1.2.3, 1.3.0 released 2026-11-01"])

    def test_a_release_inside_the_cooldown_is_not_reported(self) -> None:
        now = datetime(2026, 12, 10, tzinfo=UTC)
        history = [("1.2.3", datetime(2026, 9, 1, tzinfo=UTC)), ("1.3.0", datetime(2026, 12, 8, tzinfo=UTC))]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "example@1.2.3", "example@1.2.3")
            with patch.object(check_tool_pins, "release_history", return_value=history):
                self.assertEqual(check_tool_pins.outdated_pins(now, (PIN,), root), [])

if __name__ == "__main__":
    unittest.main()
