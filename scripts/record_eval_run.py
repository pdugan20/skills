#!/usr/bin/env python3
"""Record a kept eval run as one row in the skill's evals/<skill>/results.jsonl.

Model runs stay in the ignored agent-skills-workspace/ directory with their transcripts.
This script keeps the part worth reviewing: which models and which version of the skill
ran, how many trials, the statistics from eval_stats.py, and what the run cost. It also
regenerates docs/eval-results.md, which shows each skill's latest recorded result.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from eval_paths import eval_dir
from eval_stats import claude_cases, summarize_cases

ROOT = Path(__file__).resolve().parents[1]
TABLE = Path("docs") / "eval-results.md"
REQUIRED_FIELDS = (
    "date", "runner", "runner_version", "model", "judge_model", "skill_md_sha256",
    "evals_json_sha256", "routing_json_sha256", "trials", "isolated", "partial", "statistics",
)
# neighbors and description_shown say whether a Codex run routed among the snapshot's neighbors and how much
# of the skill's description its prompt showed.
OPTIONAL_FIELDS = ("tokens", "seconds", "cost_usd", "neighbors", "description_shown", "skipped_cases")
SHA256 = re.compile(r"[0-9a-f]{64}")
TEXT_FIELDS = ("runner_version", "model", "judge_model")
CHECKSUM_FIELDS = ("skill_md_sha256", "evals_json_sha256", "routing_json_sha256")
INTERVALS = ("with_skill", "without_skill", "difference")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def codex_row(
    document: Mapping[str, Any], run_date: str | None = None, planned_runs: int | None = None
) -> tuple[str, dict[str, Any]]:
    """Turn a run_codex_evals.py results.json into a row.

    Reports written before run_codex_evals.py recorded finished_at and planned_runs need the day they
    ran and how many agent runs were planned, so an interrupted run is never recorded as complete.
    """
    summary = document["summary"]
    finished = str(document.get("finished_at") or run_date or "")
    if not valid_date(finished[:10]):
        raise ValueError("the report has no finished_at; pass --date with the day it ran")
    planned = document.get("planned_runs", planned_runs)
    if not isinstance(planned, int) or "completed_runs" not in document:
        raise ValueError("the report has no planned_runs; pass --planned-runs with the agent runs it planned")
    row = {
        "date": finished[:10],
        "runner": "codex",
        "runner_version": document["codex_version"],
        "model": document["model"],
        "judge_model": document["judge_model"],
        "skill_md_sha256": document["skill_md_sha256"],
        "evals_json_sha256": document["evals_sha256"]["evals.json"],
        "routing_json_sha256": document["evals_sha256"]["routing.json"],
        "trials": document["runs_per_case"],
        "isolated": document["isolated"],
        "partial": document["completed_runs"] < planned,
        "statistics": summary["statistics"],
        "tokens": summary.get("tokens_by_arm"),
        "seconds": summary.get("seconds"),
        "cost_usd": None,
        "neighbors": document.get("neighbors"),
        "description_shown": document.get("description_shown"),
        # Results written before manual cases existed name their skips skipped_network_cases.
        "skipped_cases": document.get("skipped_cases") or document.get("skipped_network_cases") or None,
    }
    return str(document["skill"]), row


def claude_row(
    document: Mapping[str, Any], manifest: Mapping[str, Any], model: str, judge_model: str
) -> tuple[str, dict[str, Any]]:
    """Turn a claude plugin eval result for one skill into a row, with checksums from the suite it ran."""
    cases = claude_cases(document, manifest)
    skills = {case.name.rsplit("-", 2)[0] for case in cases}
    if len(skills) != 1:
        raise ValueError(f"record one skill per run; this result covers {sorted(skills) or 'no known cases'}")
    skill = skills.pop()
    checksums = manifest["skills"][skill]
    trials = max(len(case.get("arms", {}).get("with", [])) for case in document["cases"])
    started = document.get("startedAt") or document.get("started_at")
    if not isinstance(started, str) or not valid_date(started[:10]):
        raise ValueError("the result has no startedAt date, so the run date is unknown")
    row = {
        "date": started[:10],
        "runner": "claude",
        "runner_version": document.get("claudeVersion"),
        "model": model,
        "judge_model": judge_model,
        "skill_md_sha256": checksums["skill_md_sha256"],
        "evals_json_sha256": checksums["evals_json_sha256"],
        "routing_json_sha256": checksums["routing_json_sha256"],
        "trials": trials,
        "isolated": True,
        "partial": bool(document.get("partial")),
        "statistics": summarize_cases(cases),
        "tokens": None,
        "seconds": document.get("durationSeconds"),
        "cost_usd": document.get("costUsd"),
    }
    return skill, row


def rows(skill_dir: Path) -> list[dict[str, Any]]:
    path = eval_dir(skill_dir) / "results.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def row_problems(row: Mapping[str, Any]) -> list[str]:
    """Name what is missing, unknown, or malformed in a recorded row."""
    missing = [name for name in REQUIRED_FIELDS if row.get(name) is None]
    unknown = sorted(set(row) - set(REQUIRED_FIELDS) - set(OPTIONAL_FIELDS))
    problems = [f"missing {', '.join(missing)}"] if missing else []
    if unknown:
        problems.append(f"unknown fields {', '.join(unknown)}")
    if row.get("runner") not in (None, "codex", "claude"):
        problems.append("runner must be codex or claude")
    if row.get("date") is not None and not valid_date(row["date"]):
        problems.append("date must be YYYY-MM-DD")
    problems += [f"{name} must be text" for name in TEXT_FIELDS
                 if row.get(name) is not None and not (isinstance(row[name], str) and row[name].strip())]
    problems += [f"{name} must be a SHA-256 hex digest" for name in CHECKSUM_FIELDS
                 if row.get(name) is not None and not (isinstance(row[name], str) and SHA256.fullmatch(row[name]))]
    trials = row.get("trials")
    if trials is not None and (isinstance(trials, bool) or not isinstance(trials, int) or trials < 1):
        problems.append("trials must be a whole number of at least 1")
    problems += [f"{name} must be true or false" for name in ("isolated", "partial")
                 if row.get(name) is not None and not isinstance(row[name], bool)]
    if row.get("statistics") is not None:
        problems += statistics_problems(row["statistics"])
    if row.get("cost_usd") is not None and not is_number(row["cost_usd"]):
        problems.append("cost_usd must be a number")
    return problems


def valid_date(value: object) -> bool:
    try:
        return isinstance(value, str) and datetime.date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def statistics_problems(statistics: object) -> list[str]:
    """Check the shape eval_stats.summarize_cases produces: execution intervals, routing rates, or both."""
    if not isinstance(statistics, dict) or not statistics or set(statistics) - {"execution", "routing"}:
        return ["statistics must hold execution, routing, or both"]
    problems: list[str] = []
    execution = statistics.get("execution")
    if execution is not None:
        for name in INTERVALS:
            interval = execution.get(name) if isinstance(execution, dict) else None
            if not isinstance(interval, dict) or not all(
                interval.get(key) is None or is_number(interval[key]) for key in ("mean", "low", "high")
            ):
                problems.append(f"statistics.execution.{name} must be an interval with numeric mean, low, and high")
    routing = statistics.get("routing")
    if routing is not None and not (
        isinstance(routing, dict)
        and all(routing.get(key) is None or is_number(routing[key]) for key in ("precision", "recall"))
    ):
        problems.append("statistics.routing must have numeric precision and recall")
    return problems


def percent(value: object) -> str:
    return f"{value * 100:.0f}%" if isinstance(value, (int, float)) else "–"


def difference(stats: Mapping[str, Any]) -> str:
    mean = stats.get("mean")
    if not isinstance(mean, (int, float)):
        return "–"
    text = f"{mean * 100:+.0f}"
    low, high = stats.get("low"), stats.get("high")
    if isinstance(low, (int, float)) and isinstance(high, (int, float)):
        text += f" ({low * 100:+.0f} to {high * 100:+.0f})"
    return text


def results_table(root: Path = ROOT) -> str:
    lines = [
        "# Eval results",
        "",
        "Generated by `scripts/record_eval_run.py` from `evals/<skill>/results.jsonl`. Each row is",
        "the skill's latest recorded execution or routing run for one runner, and a run that measured both",
        "fills both. Scores are per-case means over trials, and the difference is with-skill minus",
        "without-skill in percentage points with its 95% interval. The last column says whether the run",
        "used the skill's current `SKILL.md`.",
        "",
        "| Skill | Runner | Date | Model | Trials | With skill | Without | Difference "
        "| Routing precision / recall | Current |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for skill_dir in sorted(path.parent for path in (root / "skills").glob("*/SKILL.md")):
        current = sha256(skill_dir / "SKILL.md")
        latest: dict[tuple[str, str], dict[str, Any]] = {}
        # Execution and routing runs are tracked apart, so recording one kind never hides the other. The newest
        # date wins, and a later line breaks a tie, so backfilled older runs never hide newer ones.
        for row in rows(skill_dir):
            for kind in row["statistics"]:
                key = (row["runner"], kind)
                if key not in latest or row["date"] >= latest[key]["date"]:
                    latest[key] = row
        if not latest:
            lines.append(f"| {skill_dir.name} | – | – | – | – | – | – | – | – | no recorded run |")
            continue
        shown: list[dict[str, Any]] = []
        for _, row in sorted(latest.items(), key=lambda item: item[0]):
            if not any(row is earlier for earlier in shown):
                shown.append(row)
        for row in shown:
            runner = row["runner"]
            stats = row["statistics"]
            execution = stats.get("execution", {})
            routing = stats.get("routing", {})
            lines.append(
                f"| {skill_dir.name} | {runner} | {row['date']} | {row['model']} | {row['trials']} | "
                f"{percent(execution.get('with_skill', {}).get('mean'))} | "
                f"{percent(execution.get('without_skill', {}).get('mean'))} | "
                f"{difference(execution.get('difference', {}))} | "
                f"{percent(routing.get('precision'))} / {percent(routing.get('recall'))} | "
                f"{'yes' if row['skill_md_sha256'] == current else 'older SKILL.md'}"
                f"{', partial' if row['partial'] else ''} |"
            )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--codex", type=Path, help="results.json from npm run evals:codex")
    source.add_argument("--claude", type=Path, help="aggregate-result.json or --json output for one skill")
    parser.add_argument(
        "--manifest",
        type=Path,
        help="the manifest.json saved with a Claude run, which records the sources it ran",
    )
    parser.add_argument("--model", help="agent model of a Claude run")
    parser.add_argument("--judge-model", help="judge model of a Claude run")
    parser.add_argument("--date", help="the day an older Codex report ran, as YYYY-MM-DD, when it has no finished_at")
    parser.add_argument("--planned-runs", type=int, help="agent runs an older Codex report planned, when it has none")
    args = parser.parse_args(argv)

    recorded: tuple[str, dict[str, Any]] | None = None
    if args.codex:
        try:
            recorded = codex_row(json.loads(args.codex.read_text(encoding="utf-8")), args.date, args.planned_runs)
        except ValueError as error:
            print(f"ERROR: cannot record {args.codex}: {error}", file=sys.stderr)
            return 1
    elif args.claude:
        if not args.model or not args.judge_model or not args.manifest:
            parser.error("--claude needs --manifest, --model and --judge-model, which the result does not record")
        document = json.loads(args.claude.read_text(encoding="utf-8"))
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        try:
            recorded = claude_row(document, manifest, args.model, args.judge_model)
        except ValueError as error:
            print(f"ERROR: cannot record {args.claude}: {error}", file=sys.stderr)
            return 1
    if recorded:
        skill, row = recorded
        problems = row_problems(row)
        if problems:
            print(f"ERROR: refusing to record {skill}: {'; '.join(problems)}", file=sys.stderr)
            return 1
        path = ROOT / "evals" / skill / "results.jsonl"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
        print(f"Recorded {row['runner']} run for {skill} in {path.relative_to(ROOT)}")
    (ROOT / TABLE).write_text(results_table(), encoding="utf-8")
    print(f"Updated {TABLE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
