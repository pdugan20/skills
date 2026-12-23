#!/usr/bin/env python3
"""Tests for recording eval runs and the generated results table."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

import record_eval_run
import validate_repository
from eval_paths import eval_dir


def codex_document(**extra: Any) -> dict[str, Any]:
    return {
        "skill": "demo-skill",
        "skill_md_sha256": "a" * 64,
        "evals_sha256": {"evals.json": "b" * 64, "routing.json": "c" * 64},
        "codex_version": "codex-cli 0.153.4",
        "model": "gpt-6-astra",
        "judge_model": "gpt-6-astra",
        "isolated": True,
        "runs_per_case": 3,
        "planned_runs": 12,
        "completed_runs": 12,
        "finished_at": "2026-12-11T06:05:00+00:00",
        "summary": {
            "statistics": {
                "execution": {
                    "with_skill": {"cases": 2, "mean": 0.9, "low": 0.7, "high": 1.0},
                    "without_skill": {"cases": 2, "mean": 0.5, "low": 0.2, "high": 0.8},
                    "difference": {"cases": 2, "mean": 0.4, "low": 0.1, "high": 0.7},
                },
                "routing": {"precision": 1.0, "recall": 0.75},
            },
            "tokens_by_arm": {"with-skill": 100, "without-skill": 80},
            "seconds": {"with-skill": 60.0, "without-skill": 50.0},
        },
        **extra,
    }


class RecordTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.skill = self.root / "skills" / "demo-skill"
        self.skill.mkdir(parents=True)
        eval_dir(self.skill).mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("---\nname: demo-skill\n---\n", encoding="utf-8")
        (self.root / "docs").mkdir()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_codex_row_keeps_models_checksums_and_statistics(self) -> None:
        skill, row = record_eval_run.codex_row(codex_document())
        self.assertEqual(skill, "demo-skill")
        self.assertEqual(row["date"], "2026-12-11")
        self.assertEqual(row["routing_json_sha256"], "c" * 64)
        self.assertFalse(row["partial"])
        self.assertEqual(record_eval_run.row_problems(row), [])
        _, stopped = record_eval_run.codex_row(codex_document(completed_runs=7))
        self.assertTrue(stopped["partial"])
        _, crowded = record_eval_run.codex_row(codex_document(
            neighbors={"skills": 119, "sha256": "d" * 64}, description_shown={"chars": 104, "of": 480}))
        self.assertEqual((crowded["neighbors"]["skills"], crowded["description_shown"]["chars"]), (119, 104))
        self.assertEqual(record_eval_run.row_problems(crowded), [])
        older = {key: value for key, value in codex_document().items() if key not in ("finished_at", "planned_runs")}
        with self.assertRaisesRegex(ValueError, "pass --date"):
            record_eval_run.codex_row(older)
        with self.assertRaisesRegex(ValueError, "pass --planned-runs"):
            record_eval_run.codex_row(older, "2026-11-20")
        _, backfilled = record_eval_run.codex_row(older, "2026-11-20", 16)
        self.assertEqual((backfilled["date"], backfilled["partial"]), ("2026-11-20", True))

    def test_row_problems_name_missing_and_unknown_fields(self) -> None:
        _, row = record_eval_run.codex_row(codex_document())
        row.pop("judge_model")
        row["notes"] = "x"
        self.assertEqual(record_eval_run.row_problems(row), ["missing judge_model", "unknown fields notes"])

    def test_row_problems_reject_malformed_values(self) -> None:
        _, row = record_eval_run.codex_row(codex_document())
        row.update(trials=-1, isolated="false", skill_md_sha256="abc", statistics={}, date="2026-13-01")
        self.assertEqual(record_eval_run.row_problems(row), [
            "date must be YYYY-MM-DD",
            "skill_md_sha256 must be a SHA-256 hex digest",
            "trials must be a whole number of at least 1",
            "isolated must be true or false",
            "statistics must hold execution, routing, or both",
        ])
        row = record_eval_run.codex_row(codex_document())[1]
        row["statistics"] = {"execution": {"with_skill": {"mean": "high"}}, "routing": {"precision": "1"}}
        self.assertEqual(len(record_eval_run.row_problems(row)), 4)

    def test_claude_row_requires_one_skill(self) -> None:
        runs: list[dict[str, Any]] = [{"score": 1.0, "graders": [{"name": "assertion-01", "passed": True}]}] * 3
        snapshot = {"skill_md_sha256": "a" * 64, "evals_json_sha256": "b" * 64, "routing_json_sha256": "c" * 64,
                    "routing_should_trigger": [True], "floor_cases": []}
        manifest = {"skills": {"demo-skill": snapshot, "other-skill": snapshot}}
        document: dict[str, Any] = {"claudeVersion": "2.1.339", "costUsd": 1.25, "durationSeconds": 90,
                                    "startedAt": "2026-11-30T23:10:00Z", "cases": [
            {"name": "demo-skill-execution-01", "aggregates": {"score": 1.0, "delta": 0.5},
             "arms": {"with": runs, "without": runs}}]}
        skill, row = record_eval_run.claude_row(document, manifest, "claude-sonnet-5", "claude-sonnet-5")
        self.assertEqual((skill, row["trials"], row["cost_usd"]), ("demo-skill", 3, 1.25))
        self.assertEqual(row["date"], "2026-11-30")
        self.assertEqual(record_eval_run.row_problems(row), [])
        with self.assertRaisesRegex(ValueError, "no startedAt"):
            record_eval_run.claude_row({**document, "startedAt": None}, manifest, "m", "j")
        document["cases"].append({"name": "other-skill-execution-01", "aggregates": {"score": 1.0},
                                  "arms": {"with": runs}})
        with self.assertRaisesRegex(ValueError, "one skill per run"):
            record_eval_run.claude_row(document, manifest, "m", "j")

    def test_table_marks_runs_of_an_older_skill_version(self) -> None:
        _, row = record_eval_run.codex_row(codex_document())
        (eval_dir(self.skill) / "results.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
        table = record_eval_run.results_table(self.root)
        self.assertIn("| demo-skill | codex | 2026-12-11 | gpt-6-astra | 3 | 90% | 50% | +40 (+10 to +70) | "
                      "100% / 75% | older SKILL.md |", table)

    def test_table_shows_the_newest_run_even_when_an_older_one_is_recorded_later(self) -> None:
        _, newer = record_eval_run.codex_row(codex_document())
        _, older = record_eval_run.codex_row(codex_document(finished_at="2026-11-01T00:00:00+00:00", runs_per_case=5))
        lines = [json.dumps(newer), json.dumps(older)]
        (eval_dir(self.skill) / "results.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        table = record_eval_run.results_table(self.root)
        self.assertIn("| demo-skill | codex | 2026-12-11 |", table)
        self.assertNotIn("2026-11-01", table)

    def test_table_keeps_the_latest_routing_run_beside_a_newer_execution_run(self) -> None:
        document = codex_document()
        routing_only = {**document["summary"]["statistics"]}
        routing_only.pop("execution")
        routing_summary = {**document["summary"], "statistics": routing_only}
        _, routing = record_eval_run.codex_row(
            codex_document(finished_at="2026-11-01T00:00:00+00:00", summary=routing_summary)
        )
        execution_only = {**document["summary"]["statistics"]}
        execution_only.pop("routing")
        _, execution = record_eval_run.codex_row(
            codex_document(summary={**document["summary"], "statistics": execution_only})
        )
        lines = [json.dumps(routing), json.dumps(execution)]
        (eval_dir(self.skill) / "results.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        table = record_eval_run.results_table(self.root)
        self.assertIn("| demo-skill | codex | 2026-11-01 | gpt-6-astra | 3 | – | – | – | 100% / 75% |", table)
        self.assertIn("| demo-skill | codex | 2026-12-11 | gpt-6-astra | 3 | 90% | 50% | +40 (+10 to +70) | – / – |",
                      table)
        (eval_dir(self.skill) / "results.jsonl").write_text(json.dumps(record_eval_run.codex_row(document)[1]) + "\n")
        self.assertEqual(record_eval_run.results_table(self.root).count("| demo-skill |"), 1)

    def test_validation_rejects_bad_rows_and_a_stale_table(self) -> None:
        (eval_dir(self.skill) / "results.jsonl").write_text('{"runner": "codex"}\nnot json\n', encoding="utf-8")
        errors = validate_repository.validate_eval_results(self.root)
        self.assertTrue(any(":1: missing date" in error for error in errors), errors)
        self.assertTrue(any(":2: not JSON" in error for error in errors), errors)
        (eval_dir(self.skill) / "results.jsonl").write_text("", encoding="utf-8")
        self.assertIn("out of date", validate_repository.validate_eval_results(self.root)[0])
        (self.root / record_eval_run.TABLE).write_text(record_eval_run.results_table(self.root), encoding="utf-8")
        self.assertEqual(validate_repository.validate_eval_results(self.root), [])


if __name__ == "__main__":
    unittest.main()
