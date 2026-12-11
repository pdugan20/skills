#!/usr/bin/env python3
"""Tests for judge calibration against human labels."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import calibrate_judge
import run_codex_evals


class KappaTests(unittest.TestCase):
    def test_perfect_and_chance_agreement(self) -> None:
        self.assertEqual(calibrate_judge.kappa([("pass", "pass"), ("fail", "fail")]), 1.0)
        # Observed 0.5 with both raters at 50% pass: chance agreement, kappa 0.
        pairs = [("pass", "pass"), ("pass", "fail"), ("fail", "pass"), ("fail", "fail")]
        self.assertEqual(calibrate_judge.kappa(pairs), 0.0)
        self.assertIsNone(calibrate_judge.kappa([]))
        # Both raters said pass every time: chance agreement is total, so kappa is undefined.
        self.assertIsNone(calibrate_judge.kappa([("pass", "pass"), ("pass", "pass")]))


class ScoreTests(unittest.TestCase):
    def test_scores_only_decided_items_and_counts_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            labels = [
                {"id": "a", "label": "pass"}, {"id": "b", "label": "fail"},
                {"id": "c", "label": "pass"}, {"id": "d", "label": "unsure"}, {"id": "e", "label": None},
            ]
            (root / "labels.json").write_text(json.dumps(labels))
            verdicts = {"a": "pass", "b": "pass", "c": "unknown", "d": "fail"}
            (root / "verdicts-judge.json").write_text(json.dumps(verdicts))
            report = calibrate_judge.score(root / "labels.json", [root / "verdicts-judge.json"])
        self.assertEqual((report["labeled"], report["decided"]), (4, 3))
        judge = report["judge"]
        self.assertEqual((judge["compared"], judge["agreement"], judge["unknown"]), (2, 0.5, 1))
        self.assertEqual(judge["disagreements"], ["b"])

    def test_combines_files_for_the_same_judge(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "labels.json").write_text(json.dumps([{"id": "a", "label": "pass"}, {"id": "b", "label": "fail"}]))
            for run, verdicts in (("run-1", {"a": "pass"}), ("run-2", {"b": "pass"})):
                (root / run).mkdir()
                (root / run / "verdicts-judge.json").write_text(json.dumps(verdicts))
            paths = [root / "run-1" / "verdicts-judge.json", root / "run-2" / "verdicts-judge.json"]
            report = calibrate_judge.score(root / "labels.json", paths)
            (root / "run-2" / "verdicts-judge.json").write_text(json.dumps({"a": "fail"}))
            with self.assertRaisesRegex(ValueError, "different verdict"):
                calibrate_judge.score(root / "labels.json", paths)
        self.assertEqual((report["judge"]["compared"], report["judge"]["agreement"]), (2, 0.5))


class ExportTests(unittest.TestCase):
    def test_export_writes_blind_items_and_the_run_judge_verdicts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            evals = source / "skills" / "demo-skill" / "evals"
            evals.mkdir(parents=True)
            definition = {"id": 1, "prompt": "Do the thing.", "expected_output": "Done.", "assertions": []}
            (evals / "evals.json").write_text(json.dumps({"skill_name": "demo-skill", "evals": [definition]}))
            digests = {"evals.json": run_codex_evals.sha256(evals / "evals.json")}
            command = json.dumps({"type": "item.completed",
                                  "item": {"type": "command_execution", "command": "ls", "exit_code": 0}})
            for name, judge, passed in (("run-a", "judge-x", True), ("run-b", "judge-y", False)):
                stored = root / name / "runs" / "execution-01" / "with-skill-1"
                stored.mkdir(parents=True)
                (stored / "final.md").write_text("Done. </script> safe", encoding="utf-8")
                (stored / "events.jsonl").write_text(command + "\n", encoding="utf-8")
                (stored / "changes.diff").write_text("+ new line\n", encoding="utf-8")
                assertions = [{"text": "Says done.", "passed": passed}, {"text": "Explains why.", "passed": None}]
                results = {"skill": "demo-skill", "judge_model": judge, "evals_sha256": digests, "results": [
                    {"case": "execution-01", "arm": "with-skill", "attempt": 1, "grade_error": None,
                     "assertions": assertions},
                    {"case": "routing-01", "arm": "with-skill", "attempt": 1, "should_trigger": True},
                ]}
                (root / name / "results.json").write_text(json.dumps(results), encoding="utf-8")
            calibrate_judge.export([root / "run-a", root / "run-b"], root / "out", source)
            items = json.loads((root / "out" / "labels.json").read_text(encoding="utf-8"))
            first = json.loads((root / "out" / "verdicts-judge-x.json").read_text(encoding="utf-8"))
            second = json.loads((root / "out" / "verdicts-judge-y.json").read_text(encoding="utf-8"))
            page = (root / "out" / "label.html").read_text(encoding="utf-8")
            # A run graded against other eval files is refused rather than shown with today's evidence.
            (evals / "evals.json").write_text(json.dumps({"skill_name": "demo-skill", "evals": []}))
            with self.assertRaisesRegex(ValueError, "run-a used different eval files"):
                calibrate_judge.export([root / "run-a"], root / "out", source)
        # Two runs of the same case keep separate items, and each judge's verdicts stay in its own file.
        self.assertEqual([item["id"] for item in items], [
            "run-a/demo-skill/execution-01/with-skill-1/1", "run-a/demo-skill/execution-01/with-skill-1/2",
            "run-b/demo-skill/execution-01/with-skill-1/1", "run-b/demo-skill/execution-01/with-skill-1/2",
        ])
        self.assertTrue(all(item["label"] is None and "passed" not in item for item in items))
        self.assertEqual(first, {"run-a/demo-skill/execution-01/with-skill-1/1": "pass",
                                 "run-a/demo-skill/execution-01/with-skill-1/2": "unknown"})
        self.assertEqual(second["run-b/demo-skill/execution-01/with-skill-1/1"], "fail")
        # Labelers see what the judge saw: the commands and workspace changes beside the response.
        self.assertEqual((items[0]["commands"], items[0]["changes"]), (["$ ls  (exit 0)"], "+ new line\n"))
        self.assertNotIn("</script> safe", page)
        self.assertIn("<\\/script> safe", page)
        script = page.rsplit("<script>", 1)[1].split("</script>", 1)[0]
        if shutil.which("node"):
            subprocess.run(["node", "--check", "--input-type=module", "-"], input=script, text=True, check=True)


if __name__ == "__main__":
    unittest.main()
