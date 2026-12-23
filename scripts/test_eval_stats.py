#!/usr/bin/env python3
"""Tests for eval statistics shared by the Codex runner and Claude result summaries."""

from __future__ import annotations

import unittest

import eval_stats
from eval_stats import CaseResult


class IntervalTests(unittest.TestCase):
    def test_interval_uses_t_over_case_means(self) -> None:
        result = eval_stats.interval([0.5, 0.7, 0.9])
        self.assertEqual(result["mean"], 0.7)
        # stdev 0.2, n 3, t(2) 4.303: margin 0.4969, and a score can't exceed 1.
        self.assertEqual(result["low"], 0.2031)
        self.assertEqual(result["high"], 1.0)
        self.assertEqual(eval_stats.interval([-0.5, -0.9], -1.0, 1.0)["low"], -1.0)

    def test_one_case_has_no_interval_and_none_has_no_mean(self) -> None:
        self.assertEqual(eval_stats.interval([0.4]), {"cases": 1, "mean": 0.4, "low": None, "high": None})
        self.assertEqual(eval_stats.interval([])["mean"], None)

    def test_large_samples_fall_back_to_the_normal_critical_value(self) -> None:
        self.assertEqual(eval_stats.t_critical(30), 2.042)
        self.assertEqual(eval_stats.t_critical(200), 1.96)


class SummaryTests(unittest.TestCase):
    def test_difference_pairs_only_cases_with_both_arms(self) -> None:
        cases = [
            CaseResult("execution-01", "execution", 3, 1.0, 0.5),
            CaseResult("execution-02", "execution", 3, 0.8, 0.6),
            CaseResult("execution-03", "execution", 3, 0.9, None),
        ]
        summary = eval_stats.summarize_cases(cases)["execution"]
        self.assertEqual(summary["with_skill"]["cases"], 3)  # type: ignore[index]
        self.assertEqual(summary["difference"]["cases"], 2)  # type: ignore[index]
        self.assertEqual(summary["difference"]["mean"], 0.35)  # type: ignore[index]

    def test_routing_precision_recall_and_every_trial_counts(self) -> None:
        cases = [
            CaseResult("routing-01", "routing", 3, 1.0, None, True, True, 3),
            CaseResult("routing-02", "routing", 3, 2 / 3, None, False, True, 2),
            CaseResult("routing-03", "routing", 3, 2 / 3, None, False, False, 1),
        ]
        routing = eval_stats.summarize_cases(cases)["routing"]
        # 5 of 6 positive trials fired, 1 of 3 negative trials fired.
        self.assertEqual(routing["recall"], round(5 / 6, 4))  # type: ignore[index]
        self.assertEqual(routing["precision"], round(5 / 6, 4))  # type: ignore[index]
        self.assertEqual(routing["positives_right_every_trial"], "1/2")  # type: ignore[index]
        self.assertEqual(routing["negatives_right_every_trial"], "0/1")  # type: ignore[index]

    def test_failed_runs_that_never_fired_are_not_false_invocations(self) -> None:
        cases = [
            CaseResult("routing-01", "routing", 1, 1.0, None, True, True, 1),
            # A negative run that exited nonzero: wrong for pass^k, but the skill never fired.
            CaseResult("routing-02", "routing", 1, 0.0, None, False, False, 0),
        ]
        routing = eval_stats.summarize_cases(cases)["routing"]
        self.assertEqual(routing["precision"], 1.0)  # type: ignore[index]
        self.assertEqual(routing["negatives_right_every_trial"], "0/1")  # type: ignore[index]


class ClaudeResultTests(unittest.TestCase):
    def test_reads_case_means_polarity_and_skips_floor_cases(self) -> None:
        manifest = {"skills": {"demo-skill": {"routing_should_trigger": [True, False], "floor_cases": [2]}}}
        graded = [{"name": "assertion-01", "passed": True}]
        # A run that timed out is still graded, so it counts.
        timed_out: dict[str, object] = {"score": 0.7, "error": "timed out", "graders": graded}
        runs: list[dict[str, object]] = [{"score": 1.0, "graders": graded}, timed_out,
                                         {"score": 1.0, "graders": graded}]
        # The cost ceiling skipped this run's judge graders, so its score covers only the free ones.
        skipped: dict[str, object] = {"score": 0.0, "skippedPaidGraders": True, "graders": graded}
        # A baseline run that ended on an API error scores 0 with no grader results.
        failed: dict[str, object] = {"score": 0.0, "error": "API error: 429 Too Many Requests", "graders": []}
        baseline: list[dict[str, object]] = [{"score": 0.6, "graders": graded}] * 3 + [failed]
        negative_runs: list[dict[str, object]] = [
            {"graders": [{"name": "skill-not-fired", "passed": True}]},
            {"graders": [{"name": "skill-not-fired", "passed": False}]},
            {"error": "timed out", "graders": []},
        ]
        routing_case = {"name": "demo-skill-routing-02", "aggregates": {"score": 1 / 3},
                        "graders": [{"name": "skill-not-fired"}], "arms": {"with": negative_runs}}
        document = {"cases": [
            {"name": "demo-skill-execution-01", "aggregates": {"score": 0.9, "delta": 0.3},
             "arms": {"with": [*runs, skipped], "without": baseline}},
            {"name": "demo-skill-execution-02", "aggregates": {"score": 1.0, "delta": 0.0},
             "arms": {"with": runs, "without": runs}},
            routing_case,
        ]}
        cases = eval_stats.claude_cases(document, manifest)
        self.assertEqual([case.name for case in cases], ["demo-skill-execution-01", "demo-skill-routing-02"])
        self.assertAlmostEqual(cases[0].with_mean or 0, 0.9)
        self.assertEqual(cases[0].trials, 3)
        self.assertAlmostEqual(cases[0].without_mean or 0, 0.6)
        self.assertEqual(cases[1].should_trigger, False)
        self.assertFalse(cases[1].with_all_passed)
        self.assertEqual(cases[1].fired_trials, 1)

    def test_refuses_a_result_that_disagrees_with_the_manifest(self) -> None:
        # A rebuilt suite flipped this routing case to positive after the run graded it as negative.
        manifest = {"skills": {"demo-skill": {"routing_should_trigger": [True, True], "floor_cases": []}}}
        document = {"cases": [{"name": "demo-skill-routing-02", "aggregates": {"score": 1.0},
                               "graders": [{"name": "skill-not-fired"}], "arms": {"with": [{}]}}]}
        with self.assertRaisesRegex(ValueError, "doesn't match the manifest"):
            eval_stats.claude_cases(document, manifest)
        with self.assertRaisesRegex(ValueError, "no snapshot for demo-skill"):
            eval_stats.claude_cases(document, {"skills": {"demo-skill": {"skill_md_sha256": "a"}}})


if __name__ == "__main__":
    unittest.main()
