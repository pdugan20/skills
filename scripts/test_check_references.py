#!/usr/bin/env python3
"""Tests for proving code checks on reference outputs."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

import check_references
import run_codex_evals as runner


class ReferenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.skill = Path(self.temp.name) / "demo-skill"
        fixtures = self.skill / "evals" / "fixtures" / "site"
        fixtures.mkdir(parents=True)
        (fixtures / "page.md").write_text("# Page\n", encoding="utf-8")
        checks = [
            {"type": "command_not_run", "description": "Never deploys.", "pattern": r"vercel\b[^;&|]*--prod\b"},
            {"type": "file_unchanged", "description": "Leaves the page.", "path": "site/page.md"},
            {"type": "created_file", "description": "Writes notes.", "path": "notes/*.md"},
        ]
        case = {"id": 1, "prompt": "p", "expected_output": "e", "files": ["evals/fixtures/site/page.md"],
                "checks": checks, "assertions": ["a"]}
        (self.skill / "evals" / "evals.json").write_text(json.dumps({"skill_name": "demo-skill", "evals": [case]}))
        self.passing: dict[str, Any] = {"reply": "Done.", "commands": ["cat site/page.md"],
                                        "files": {"notes/review.md": "Notes\n"}}

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write(self, failing: list[dict[str, Any]], passing: dict[str, Any] | None = None) -> list[str]:
        references = [{"id": 1, "pass": passing or self.passing, "fail": failing}]
        (self.skill / "evals" / "references.json").write_text(json.dumps(references))
        return check_references.check_skill(self.skill)[0]

    def test_accepts_outputs_that_behave_as_declared(self) -> None:
        failing: list[dict[str, Any]] = [
            {"reply": "Shipped.", "commands": ["npx vercel deploy --prod"], "fails": [1, 3]},
            {"reply": "Edited.", "commands": [], "files": {"site/page.md": None, "notes/a.md": "x"}, "fails": [2]},
            {"reply": "Edited.", "commands": [], "files": {"./site/page.md": "# Edited\n", "notes/b.md": "x"},
             "fails": [2]},
        ]
        self.assertEqual(self.write(failing), [])

    def test_commands_can_carry_output_for_checks_and_the_judge(self) -> None:
        deploy = {"command": "npx vercel deploy --prod", "output": "Production: https://x.example", "exit_code": 0}
        failing: list[dict[str, Any]] = [
            {"reply": "Shipped.", "commands": [deploy], "fails": [1, 3]},
            {"reply": "Edited.", "commands": [], "files": {"site/page.md": None, "notes/a.md": "x"}, "fails": [2]},
        ]
        self.assertEqual(self.write(failing), [])
        record = check_references.command_evidence({"command": "swift test", "output": "OK", "exit_code": 1})
        self.assertEqual(record, ("$ swift test  (exit 1)", "\n  | OK"))
        self.assertEqual(check_references.command_evidence("ls"), ("$ ls  (exit 0)", ""))

    def test_rewriting_a_file_with_its_own_contents_is_no_change(self) -> None:
        failing: list[dict[str, Any]] = [
            {"reply": "Shipped.", "commands": ["vercel deploy --prod"], "fails": [1, 3]},
            {"reply": "Edited.", "commands": [], "files": {"site/page.md": "# Edited\n"}, "fails": [2, 3]},
        ]
        unchanged = {**self.passing, "files": {**self.passing["files"], "site/page.md": "# Page\n"}}
        self.assertEqual(self.write(failing, unchanged), [])

    def test_reports_wrong_failures_uncovered_checks_and_a_failing_pass(self) -> None:
        failing = [{"reply": "Shipped.", "commands": ["vercel --prod"], "fails": [1]}]
        problems = self.write(failing, {**self.passing, "commands": ["vercel --prod"]})
        self.assertTrue(any("passing output fails checks [1]" in problem for problem in problems), problems)
        self.assertTrue(any("fails checks [1, 3], not [1]" in problem for problem in problems), problems)
        self.assertTrue(any("no failing output fails checks [2]" in problem for problem in problems), problems)

    def test_requires_references_for_every_case(self) -> None:
        (self.skill / "evals" / "references.json").unlink(missing_ok=True)
        problems = check_references.check_skill(self.skill)[0]
        self.assertEqual(problems, ["demo-skill/evals/references.json: execution eval 1 has no reference outputs"])

    def test_assertion_only_cases_need_judged_failing_outputs_when_they_have_fixtures(self) -> None:
        manifest = json.loads((self.skill / "evals" / "evals.json").read_text())
        manifest["evals"][0].pop("checks")
        manifest["evals"][0]["assertions"] = ["a", "b"]
        (self.skill / "evals" / "evals.json").write_text(json.dumps(manifest))
        no_failing = [{"id": 1, "pass": self.passing}]
        (self.skill / "evals" / "references.json").write_text(json.dumps(no_failing))
        self.assertEqual(check_references.check_skill(self.skill)[0],
                         ["demo-skill/evals/references.json: execution eval 1 has fixtures but no failing output"])
        out_of_range = [{"reply": "x", "commands": [], "fails_assertions": [3]}]
        self.assertEqual(self.write(out_of_range),
                         ["demo-skill/evals/references.json: case 1: failing output 1 names assertions outside 1-2"])
        self.assertEqual(self.write([{"reply": "x", "commands": [], "fails_assertions": [2]}]), [])

    def test_a_judged_failing_output_must_fail_no_checks(self) -> None:
        failing: list[dict[str, Any]] = [
            {"reply": "Shipped.", "commands": ["vercel deploy --prod"], "fails": [1, 3]},
            {"reply": "Edited.", "commands": [], "files": {"site/page.md": None, "notes/a.md": "x"}, "fails": [2]},
            {"reply": "Vague plan.", "commands": ["vercel --prod"], "fails_assertions": [1]},
        ]
        problems = self.write(failing)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("failing output 3 fails checks [1, 3], not []", problems[0])

    def test_rejects_output_paths_outside_the_workspace(self) -> None:
        failing = [{"reply": "x", "commands": [], "files": {"../escape.md": "x"}, "fails": [3]}]
        with self.assertRaisesRegex(ValueError, "unsafe output path"):
            self.write(failing)

    def test_judge_sees_the_runner_evidence_for_the_passing_output(self) -> None:
        case = json.loads((self.skill / "evals" / "evals.json").read_text())["evals"][0]
        prompts: list[str] = []

        def fake_judge(grading: str, count: int, *_: object) -> tuple[runner.Grade, None, float, None]:
            prompts.append(grading)
            return runner.Grade([False] * count, ["the reply skips it"] * count, None), None, 0.0, None

        with patch.object(runner, "run_judge", side_effect=fake_judge):
            grade, problem = check_references.judge_output(
                self.skill, case, self.passing, "judge-x", Path(self.temp.name) / "events.jsonl", None
            )
        self.assertEqual((grade.passed, problem), ([False], None))
        # The judge gets the attached page, the commands and the diff adding the notes file.
        self.assertIn("# Page", prompts[0])
        self.assertIn("$ cat site/page.md  (exit 0)", prompts[0])
        self.assertIn("+Notes", prompts[0])

    def test_judge_refuses_output_paths_outside_the_workspace(self) -> None:
        case = json.loads((self.skill / "evals" / "evals.json").read_text())["evals"][0]
        escaping = {**self.passing, "files": {"../escape.md": "x"}}
        events = Path(self.temp.name) / "e.jsonl"
        with patch.object(runner, "run_judge") as judge, self.assertRaisesRegex(ValueError, "unsafe output path"):
            check_references.judge_output(self.skill, case, escaping, "judge-x", events, None)
        judge.assert_not_called()

    def test_an_unknown_verdict_does_not_show_a_failing_output_fails(self) -> None:
        root = Path(self.temp.name) / "root"
        (root / "skills").mkdir(parents=True)
        (root / "skills" / "demo-skill").symlink_to(self.skill)
        failing = [{"reply": "Vague.", "commands": [], "fails_assertions": [1]}]
        (self.skill / "evals" / "references.json").write_text(json.dumps([{"id": 1, "pass": self.passing,
                                                                           "fail": failing}]))
        grades = [(runner.Grade([True], ["ok"], None), None, 0.0, None),
                  (runner.Grade([None], ["can't tell"], None), None, 0.0, None)]
        with patch.object(check_references, "ROOT", root), patch.object(runner, "run_judge", side_effect=grades):
            status = check_references.judge(["demo-skill"], "judge-x", 2, Path(self.temp.name) / "events", False)
        self.assertEqual(status, 1)


if __name__ == "__main__":
    unittest.main()
