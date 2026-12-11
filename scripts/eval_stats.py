#!/usr/bin/env python3
"""Statistics for skill eval results, shared by the Codex runner and Claude result summaries.

Each eval case is a cluster: its trials share a prompt and fixtures, so they are not
independent. Following Miller's "Adding Error Bars to Evals", every interval here is
computed over per-case means, and the skill's effect is the paired difference between
the with-skill and without-skill means of the same cases.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "agent-skills-workspace" / "plugin-evals" / "manifest.json"
CASE_NAME = re.compile(r"([a-z0-9]+(?:-[a-z0-9]+)*)-(execution|routing)-(\d+)")

# Two-sided 95% critical values of Student's t for 1 to 30 degrees of freedom.
T_CRITICAL_95 = (
    12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228,
    2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086,
    2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042,
)


@dataclass(frozen=True)
class CaseResult:
    """One eval case's per-arm mean score, its trial count, and whether every trial passed.

    For a routing case, fired_trials counts the with-skill trials that invoked the skill, whether or not
    the run then succeeded, so a failed run that never invoked it is never counted as a false invocation.
    """

    name: str
    kind: str
    trials: int
    with_mean: float | None = None
    without_mean: float | None = None
    with_all_passed: bool = False
    should_trigger: bool | None = None
    fired_trials: int = 0


def t_critical(degrees_of_freedom: int) -> float:
    if degrees_of_freedom <= len(T_CRITICAL_95):
        return T_CRITICAL_95[degrees_of_freedom - 1]
    return 1.96


def fully_graded(run: Mapping[str, Any]) -> bool:
    """A Claude run whose score reflects every grader: it has grader results and none were skipped.

    Claude scores a run that ended on an API error, aborted or failed to set up as 0 with no grader
    results, and a run that hit the cost ceiling on its free graders alone, so neither measures the
    skill. A run that timed out or hit its turn limit is still graded and counts.
    """
    return bool(run.get("graders")) and not run.get("skippedPaidGraders")


def interval(values: Sequence[float], lowest: float = 0.0, highest: float = 1.0) -> dict[str, float | int | None]:
    """Mean with a 95% interval across cases, clamped to the possible range. One case gives no interval."""
    count = len(values)
    if count == 0:
        return {"cases": 0, "mean": None, "low": None, "high": None}
    mean = statistics.fmean(values)
    if count == 1:
        return {"cases": 1, "mean": round(mean, 4), "low": None, "high": None}
    margin = t_critical(count - 1) * statistics.stdev(values) / math.sqrt(count)
    low = max(lowest, mean - margin)
    high = min(highest, mean + margin)
    return {"cases": count, "mean": round(mean, 4), "low": round(low, 4), "high": round(high, 4)}


def execution_statistics(cases: Sequence[CaseResult]) -> dict[str, object]:
    with_means = [case.with_mean for case in cases if case.with_mean is not None]
    without_means = [case.without_mean for case in cases if case.without_mean is not None]
    differences = [
        case.with_mean - case.without_mean
        for case in cases
        if case.with_mean is not None and case.without_mean is not None
    ]
    return {
        "with_skill": interval(with_means),
        "without_skill": interval(without_means),
        "difference": interval(differences, -1.0, 1.0),
    }


def routing_statistics(cases: Sequence[CaseResult]) -> dict[str, object]:
    """Run-level precision and recall, and pass^k: the share of cases right in every trial.

    Precision and recall count invocations alone. A positive trial that never invoked the skill is a
    miss, and a negative trial is a false invocation only when the skill fired. The every-trial
    counts use each case's pass result, so a run that failed still keeps its case from passing.
    """
    measured = [case for case in cases if case.with_mean is not None]
    positives = [case for case in measured if case.should_trigger]
    negatives = [case for case in measured if case.should_trigger is False]
    fired = sum(case.fired_trials for case in positives)
    missed = sum(case.trials - case.fired_trials for case in positives)
    false_fires = sum(case.fired_trials for case in negatives)
    trials = min((case.trials for case in positives + negatives), default=0)
    return {
        "precision": round(fired / (fired + false_fires), 4) if fired + false_fires else None,
        "recall": round(fired / (fired + missed), 4) if fired + missed else None,
        "trials": trials,
        "positives_right_every_trial": f"{sum(case.with_all_passed for case in positives)}/{len(positives)}",
        "negatives_right_every_trial": f"{sum(case.with_all_passed for case in negatives)}/{len(negatives)}",
    }


def summarize_cases(cases: Sequence[CaseResult]) -> dict[str, object]:
    summary: dict[str, object] = {}
    execution = [case for case in cases if case.kind == "execution"]
    routing = [case for case in cases if case.kind == "routing"]
    if execution:
        summary["execution"] = execution_statistics(execution)
    if routing:
        summary["routing"] = routing_statistics(routing)
    return summary


def claude_cases(document: Mapping[str, Any], manifest: Mapping[str, Any]) -> list[CaseResult]:
    """Read a claude plugin eval aggregate-result.json into case results.

    Case names come from build_plugin_evals.py, <skill>-execution-<id> or <skill>-routing-<nn>.
    The manifest that build_plugin_evals.py wrote for the run supplies routing polarity and floor cases,
    which the result document does not carry, and each routing case's graders must agree with it.
    Execution means come from the fully graded runs in each arm.
    """
    cases: list[CaseResult] = []
    for case in document.get("cases", []):
        match = CASE_NAME.fullmatch(str(case.get("name", "")))
        if not match:
            continue
        skill, kind, number = match.group(1), match.group(2), int(match.group(3))
        source = manifest.get("skills", {}).get(skill)
        if source is None or "routing_should_trigger" not in source:
            raise ValueError(f"the manifest has no snapshot for {skill}; use the manifest.json saved with the run")
        aggregates = case.get("aggregates", {})
        score = aggregates.get("score")
        runs = case.get("arms", {}).get("with", [])
        trials = len(runs)
        if not isinstance(score, (int, float)) or trials == 0:
            continue
        if kind == "routing":
            polarity = source["routing_should_trigger"]
            should_trigger = bool(polarity[number - 1]) if number <= len(polarity) else None
            expected_grader = "skill-fired" if should_trigger else "skill-not-fired"
            graders = {grader.get("name") for grader in case.get("graders", [])}
            if should_trigger is None or expected_grader not in graders:
                raise ValueError(f"{case['name']} doesn't match the manifest; use the manifest.json saved with the run")
            # build_plugin_evals.py grades a positive with skill-fired and a negative with skill-not-fired.
            fired = sum(
                1 for run in runs for grader in run.get("graders", [])
                if (grader.get("name"), grader.get("passed")) in (("skill-fired", True), ("skill-not-fired", False))
            )
            cases.append(
                CaseResult(case["name"], kind, trials, float(score), None, score == 1, should_trigger, fired)
            )
            continue
        if number in source["floor_cases"]:
            continue
        graded = [run for run in runs if fully_graded(run)]
        baseline = [run for run in case["arms"].get("without") or [] if fully_graded(run)]
        if not graded:
            continue
        with_mean = statistics.fmean(float(run["score"]) for run in graded)
        without = statistics.fmean(float(run["score"]) for run in baseline) if baseline else None
        cases.append(
            CaseResult(case["name"], kind, len(graded), with_mean, without, all(run["score"] == 1 for run in graded))
        )
    return cases


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize a claude plugin eval result with error bars.")
    parser.add_argument("result", type=Path, help="aggregate-result.json or a --json output file")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help="manifest.json saved with the run")
    args = parser.parse_args(argv)
    document = json.loads(args.result.read_text(encoding="utf-8"))
    summary = summarize_cases(claude_cases(document, json.loads(args.manifest.read_text(encoding="utf-8"))))
    if document.get("partial"):
        summary["partial"] = document.get("partialReason", True)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
