#!/usr/bin/env python3
"""Tests for the overlap routing suite runner and its confusion matrices."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import build_plugin_evals
import run_overlap_evals as overlaps

GROUPS = [
    {
        "name": "pair",
        "skills": ["alpha", "beta"],
        "cases": [
            {"query": "do alpha work", "expected": "alpha"},
            {"query": "do beta work", "expected": "beta", "held_out": True},
            {"query": "unrelated", "expected": None},
        ],
    }
]


def command_event(command: str) -> str:
    return json.dumps({"type": "item.completed", "item": {"type": "command_execution", "command": command}})


class ScoringTests(unittest.TestCase):
    def test_loaded_skills_keep_the_order_codex_read_them(self) -> None:
        lines = [
            command_event("cat .agents/skills/beta/SKILL.md"),
            "not json",
            command_event("sed -n 1,80p .agents/skills/alpha/SKILL.md"),
            command_event("cat .agents/skills/beta/SKILL.md"),
            command_event("cat .agents/skills/alphabet/notes.md"),
        ]
        self.assertEqual(overlaps.loaded_skills(lines, ["alpha", "beta", "gamma"]), ["beta", "alpha"])

    def test_outcome_names_one_skill_none_or_multiple(self) -> None:
        runs = overlaps.plan(GROUPS, None, 1)
        self.assertEqual([run.number for run in runs], [1, 2, 3])
        alpha, beta, unrelated = runs
        self.assertEqual(overlaps.outcome(alpha, ["alpha", "gamma"], 0)["predicted"], "alpha")
        self.assertTrue(overlaps.outcome(alpha, ["alpha", "gamma"], 0)["correct"])
        self.assertFalse(overlaps.outcome(alpha, ["alpha"], 1)["correct"])
        self.assertEqual(overlaps.outcome(beta, ["alpha", "beta"], 0)["predicted"], "multiple")
        self.assertTrue(overlaps.outcome(unrelated, ["gamma"], 0)["correct"])
        self.assertEqual(overlaps.outcome(unrelated, [], 0)["expected"], "none")

    def test_plan_rejects_unknown_groups_and_repeats_trials(self) -> None:
        self.assertEqual(len(overlaps.plan(GROUPS, ["pair"], 3)), 9)
        self.assertEqual([run.number for run in overlaps.plan(GROUPS, None, 1, ["overlap-pair-03"])], [3])
        with self.assertRaisesRegex(ValueError, "unknown groups: other"):
            overlaps.plan(GROUPS, ["other"], 1)

    def test_summary_builds_the_matrix_and_held_out_accuracy(self) -> None:
        alpha, beta, unrelated = overlaps.plan(GROUPS, None, 1)
        results = [
            overlaps.outcome(alpha, ["alpha"], 0),
            overlaps.outcome(beta, ["alpha"], 0),
            overlaps.outcome(unrelated, [], 0),
        ]
        summary = overlaps.summarize(results, GROUPS)["pair"]
        self.assertEqual(summary["accuracy"], 0.6667)
        self.assertEqual(summary["held_out_accuracy"], 0.0)
        self.assertEqual(summary["matrix"]["beta"], {"alpha": 1, "beta": 0, "none": 0, "multiple": 0})
        self.assertEqual(summary["misses"], ["overlap-pair-02"])
        table = overlaps.matrix_table("pair", summary)
        self.assertIn("| Expected \\ loaded | alpha | beta | none | multiple |", table)
        self.assertIn("| beta | 1 | 0 | 0 | 0 |", table)

    def test_failed_runs_stay_out_of_the_matrix_and_a_rerun_replaces_them(self) -> None:
        alpha, beta, unrelated = overlaps.plan(GROUPS, None, 1)
        limited = overlaps.outcome(beta, [], 1)
        first = [overlaps.outcome(alpha, ["alpha"], 0), limited, overlaps.outcome(unrelated, [], 0)]
        summary = overlaps.summarize(first, GROUPS)["pair"]
        self.assertEqual((summary["runs"], summary["failed_runs"], summary["accuracy"]), (2, 1, 1.0))
        self.assertEqual(summary["matrix"]["beta"]["none"], 0)
        self.assertIn("100% correct over 2 runs, 1 failed", overlaps.matrix_table("pair", summary))

        def document(results: list[dict[str, object]], date: str) -> dict[str, object]:
            return {"date": date, "runner": "codex", "runner_version": "codex-cli 1", "model": "m",
                    "isolated": True, "trials": 1, "overlaps_sha256": "a" * 64, "results": results}

        # The original ran a second trial of alpha; the one-trial rerun must not relabel that evidence.
        second_alpha = {**overlaps.outcome(alpha, ["alpha"], 0), "attempt": 2}
        first = [*first, second_alpha]
        rerun = [overlaps.outcome(beta, ["beta"], 0)]
        row = overlaps.report_row([document(first, "2026-12-10"), document(rerun, "2026-12-11")], GROUPS)
        combined = row["groups"]["pair"]
        self.assertEqual((row["date"], row["trials"]), ("2026-12-11", 2))
        self.assertEqual((combined["runs"], combined["failed_runs"]), (4, 0))
        self.assertEqual(combined["matrix"]["beta"]["beta"], 1)
        with self.assertRaisesRegex(ValueError, "same model"):
            overlaps.report_row([document(first, "x"), {**document(rerun, "y"), "model": "other"}], GROUPS)


class ClaudeResultTests(unittest.TestCase):
    def test_graders_say_which_skills_loaded(self) -> None:
        def run(*graders: tuple[str, bool], error: str | None = None) -> dict[str, object]:
            return {"error": error, "graders": [{"name": name, "passed": passed} for name, passed in graders]}

        document = {
            "claudeVersion": "2.1.339",
            "startedAt": "2026-12-11T08:00:00Z",
            "suite": {},
            "cases": [
                {"name": "overlap-pair-01", "promptMarkdown": "do alpha work",
                 "graders": [{"name": "loads-alpha"}, {"name": "skips-beta"}], "arms": {"with": [
                    run(("loads-alpha", True), ("skips-beta", True)),
                    run(("loads-alpha", False), ("skips-beta", False)),
                    run(error="timed out"),
                ]}},
                {"name": "overlap-pair-03", "promptMarkdown": "unrelated",
                 "graders": [{"name": "skips-alpha"}, {"name": "skips-beta"}],
                 "arms": {"with": [run(("skips-alpha", False), ("skips-beta", True))]}},
                {"name": "feature-spike-routing-01", "arms": {"with": [run(("skill-fired", True))]}},
            ],
        }
        results = overlaps.claude_results(document, GROUPS)
        self.assertEqual([result["predicted"] for result in results], ["alpha", "beta", "none", "alpha"])
        self.assertEqual([result["exit_code"] for result in results], [0, 0, 1, 0])
        self.assertEqual([result["correct"] for result in results], [True, False, False, False])
        row = overlaps.report_row([document], GROUPS)
        self.assertEqual((row["runner"], row["date"], row["trials"]), ("claude", "2026-12-11", 3))
        self.assertEqual(row["groups"]["pair"]["failed_runs"], 1)
        self.assertEqual(row["groups"]["pair"]["matrix"]["none"]["alpha"], 1)
        with self.assertRaisesRegex(ValueError, "no overlap cases"):
            overlaps.report_row([{"cases": []}], GROUPS)

    def test_refuses_a_result_from_a_different_suite(self) -> None:
        # The suite since moved beta's request into case 1, so the result's alpha graders no longer fit it.
        reordered = [{**GROUPS[0], "cases": [GROUPS[0]["cases"][1], GROUPS[0]["cases"][0], GROUPS[0]["cases"][2]]}]
        case = {"name": "overlap-pair-01", "promptMarkdown": "do alpha work",
                "graders": [{"name": "loads-alpha"}, {"name": "skips-beta"}], "arms": {"with": []}}
        with self.assertRaisesRegex(ValueError, "doesn't match evals/overlaps.json"):
            overlaps.claude_results({"cases": [case]}, reordered)


class GenerationTests(unittest.TestCase):
    def test_each_group_skill_gets_a_loads_or_skips_grader(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "evals").mkdir()
            (root / "evals" / "overlaps.json").write_text(json.dumps({"groups": GROUPS}), encoding="utf-8")
            output = root / "out"
            count = build_plugin_evals.generate_overlap_cases(output, root, ["alpha", "beta"])
            graders = sorted(path.name for path in (output / "overlaps" / "overlap-pair-01" / "graders").iterdir())
            skips = (output / "overlaps" / "overlap-pair-03" / "graders" / "skips-alpha.md").read_text()
            prompt = (output / "overlaps" / "overlap-pair-02" / "prompt.md").read_text()
            with self.assertRaisesRegex(build_plugin_evals.ConversionError, "must name known skills"):
                build_plugin_evals.generate_overlap_cases(output, root, ["alpha"])
        self.assertEqual(count, 3)
        self.assertEqual(graders, ["loads-alpha.md", "skips-beta.md"])
        self.assertIn("max: 0", skips)
        self.assertIn('tags: ["overlap", "pair", "held-out"]', prompt)


if __name__ == "__main__":
    unittest.main()
