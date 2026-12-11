#!/usr/bin/env python3
"""Run the overlap routing suite in evals/overlaps.json and report a confusion matrix per group.

Each case names the one skill in its group that should load, or none. A Codex run installs every
skill in the collection, as the Claude plugin loads them, sends the request through codex exec
--json, and records which of the group's skills Codex read. With --report, the same matrices come
from an earlier Codex results.json or from a claude plugin eval result for the cases that
scripts/build_plugin_evals.py generates from the same file, without any model call.
"""

from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from build_plugin_evals import ConversionError
from run_codex_evals import (
    AGENT_TIMEOUT_SECONDS,
    DEFAULT_MODEL,
    DEFAULT_OUTPUT_ROOT,
    ROOT,
    Isolation,
    RunnerError,
    codex_command,
    fatal,
    find_isolation,
    installed_skill_files,
    isolated_env,
    login_link_problem,
    parse_trace,
    preflight,
    prepare_workspace,
    run_all,
    run_codex,
    scratch_dir,
    sha256,
    skill_read_pattern,
)

OVERLAPS = ROOT / "evals" / "overlaps.json"
RESULTS = ROOT / "evals" / "overlap-results.jsonl"
NO_SKILL = "none"
MULTIPLE = "multiple"


@dataclass(frozen=True)
class OverlapRun:
    group: str
    skills: tuple[str, ...]
    number: int
    attempt: int
    query: str
    expected: str | None
    held_out: bool


def case_name(group: str, number: int) -> str:
    """Name a case the way build_plugin_evals.py names its Claude counterpart."""
    return f"overlap-{group}-{number:02d}"


def load_groups(path: Path = OVERLAPS) -> list[dict[str, Any]]:
    groups: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))["groups"]
    return groups


def plan(
    groups: list[dict[str, Any]], selected: list[str] | None, trials: int, cases: list[str] | None = None
) -> list[OverlapRun]:
    unknown = sorted(set(selected or []) - {group["name"] for group in groups})
    if unknown:
        raise ValueError(f"unknown groups: {', '.join(unknown)}")
    planned = [
        OverlapRun(group["name"], tuple(group["skills"]), number, attempt, case["query"], case["expected"],
                   case.get("held_out") is True)
        for group in groups
        if not selected or group["name"] in selected
        for number, case in enumerate(group["cases"], start=1)
        for attempt in range(1, trials + 1)
    ]
    if cases:
        planned = [run for run in planned if case_name(run.group, run.number) in cases]
    return planned


def loaded_skills(lines: list[str], skills: list[str]) -> list[str]:
    """Skills whose SKILL.md a command read, in the order Codex first read them."""
    patterns = {skill: skill_read_pattern(skill) for skill in skills}
    loaded: list[str] = []
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        item = event.get("item") if isinstance(event, dict) else None
        if not isinstance(item, dict) or item.get("type") != "command_execution":
            continue
        command = str(item.get("command", ""))
        loaded += [skill for skill, pattern in patterns.items() if skill not in loaded and pattern.search(command)]
    return loaded


def outcome(run: OverlapRun, loaded: list[str], exit_code: int) -> dict[str, Any]:
    """Score one run: which group skill loaded, alone, against the one the case expects."""
    in_group = [skill for skill in loaded if skill in run.skills]
    predicted = in_group[0] if len(in_group) == 1 else (NO_SKILL if not in_group else MULTIPLE)
    correct = exit_code == 0 and predicted == (run.expected or NO_SKILL)
    return {
        "group": run.group,
        "case": case_name(run.group, run.number),
        "arm": "with-skill",
        "attempt": run.attempt,
        "expected": run.expected or NO_SKILL,
        "held_out": run.held_out,
        "loaded": loaded,
        "predicted": predicted,
        "correct": correct,
        "exit_code": exit_code,
        # run_codex_evals.run_all prints these two for progress.
        "skill_fired": bool(in_group),
        "routing_pass": correct,
    }


def execute(
    run: OverlapRun,
    collection: list[Path],
    output: Path,
    model: str,
    disabled: list[str],
    isolation: Isolation | None,
) -> dict[str, Any]:
    run_dir = output / "runs" / case_name(run.group, run.number) / f"attempt-{run.attempt}"
    with scratch_dir("codex-overlap-", isolation) as scratch:
        workspace = Path(scratch) / "workspace"
        prepare_workspace(workspace, collection[0], [], True, collection[1:])
        env = isolated_env(isolation, Path(scratch) / "isolation", writable=False) if isolation else None
        exit_code, lines = run_codex(
            codex_command(workspace, model, disabled, isolation=isolation),
            run.query,
            run_dir / "events.jsonl",
            AGENT_TIMEOUT_SECONDS,
            env,
        )
        login_problem = login_link_problem(env)
    trace = parse_trace(lines, run.skills[0])
    result = outcome(run, loaded_skills(lines, [path.name for path in collection]), exit_code)
    result["tokens"] = {
        "input": trace.input_tokens,
        "cached_input": trace.cached_input_tokens,
        "output": trace.output_tokens,
    }
    result["errors"] = trace.errors
    result["fatal"] = login_problem or fatal(trace)
    return result


def claude_results(document: dict[str, Any], groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Read the with-plugin runs of generated overlap cases from a claude plugin eval result.

    Each case grades every group skill: loads-<skill> passes when the expected skill fired, and
    skips-<skill> fails when another one did, so the graders together say which skills loaded.
    A run that errored or ended before grading counts as a failed run. Each case's prompt and graders
    must match today's evals/overlaps.json, so a result from an older suite is refused rather than misread.
    """
    runs = {
        case_name(group["name"], number): OverlapRun(
            group["name"], tuple(group["skills"]), number, 1, case["query"], case["expected"],
            case.get("held_out") is True,
        )
        for group in groups
        for number, case in enumerate(group["cases"], start=1)
    }
    results: list[dict[str, Any]] = []
    for case in document.get("cases", []):
        planned = runs.get(str(case.get("name")))
        if planned is None:
            continue
        expected = {f"loads-{skill}" if skill == planned.expected else f"skips-{skill}" for skill in planned.skills}
        graders_match = {grader.get("name") for grader in case.get("graders", [])} == expected
        if not graders_match or planned.query not in str(case.get("promptMarkdown", "")):
            raise ValueError(f"{case['name']} doesn't match evals/overlaps.json; report it with the suite it ran")
        for attempt, run in enumerate(case.get("arms", {}).get("with", []), start=1):
            graders = {grader["name"]: grader["passed"] for grader in run.get("graders", [])}
            loaded = [
                skill for skill in planned.skills
                if graders.get(f"loads-{skill}") is True or graders.get(f"skips-{skill}") is False
            ]
            result = outcome(planned, loaded, 1 if run.get("error") or not graders else 0)
            result["attempt"] = attempt
            results.append(result)
    return results


def summarize(results: list[dict[str, Any]], groups: list[dict[str, Any]]) -> dict[str, Any]:
    """Per group: accuracy overall and on held-out cases, the confusion matrix, and cases with a miss.

    A run that failed, such as one stopped by a rate limit, says nothing about routing, so it is counted
    apart and left out of the matrix and the accuracy.
    """
    summary: dict[str, Any] = {}
    for group in groups:
        in_group = [result for result in results if result["group"] == group["name"]]
        runs = [result for result in in_group if result["exit_code"] == 0]
        if not in_group:
            continue
        labels = [*group["skills"], NO_SKILL]
        matrix = {expected: {predicted: 0 for predicted in [*labels, MULTIPLE]} for expected in labels}
        for result in runs:
            matrix[result["expected"]][result["predicted"]] += 1
        held_out = [result for result in runs if result["held_out"]]
        summary[group["name"]] = {
            "runs": len(runs),
            "failed_runs": len(in_group) - len(runs),
            "accuracy": round(sum(result["correct"] for result in runs) / len(runs), 4) if runs else None,
            "held_out_accuracy": (
                round(sum(result["correct"] for result in held_out) / len(held_out), 4) if held_out else None
            ),
            "matrix": matrix,
            "misses": sorted({result["case"] for result in runs if not result["correct"]}),
        }
    return summary


def matrix_table(name: str, group: dict[str, Any]) -> str:
    """Render one group's matrix as Markdown: a row per expected outcome, a column per loaded one."""
    columns = list(next(iter(group["matrix"].values())))
    accuracy = "no scored runs" if group["accuracy"] is None else f"{group['accuracy']:.0%} correct"
    failed = f", {group['failed_runs']} failed" if group["failed_runs"] else ""
    lines = [
        f"### {name}: {accuracy} over {group['runs']} runs{failed}",
        "",
        "| Expected \\ loaded | " + " | ".join(columns) + " |",
        "| --- | " + " | ".join("---" for _ in columns) + " |",
    ]
    lines += [
        f"| {expected} | " + " | ".join(str(row[column]) for column in columns) + " |"
        for expected, row in group["matrix"].items()
    ]
    return "\n".join(lines) + "\n"


def record(row: dict[str, Any], path: Path = RESULTS) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")


def combine_codex(documents: list[dict[str, Any]], groups: list[dict[str, Any]]) -> dict[str, Any]:
    """Merge Codex overlap runs of the same suite and model, letting a rerun replace a failed attempt."""
    settings = {(document["model"], document["overlaps_sha256"], document["isolated"]) for document in documents}
    if len(settings) != 1:
        raise ValueError("combine only runs of the same model, isolation and overlaps.json")
    latest: dict[tuple[str, int], dict[str, Any]] = {}
    for document in documents:
        for result in document["results"]:
            key = (result["case"], result["attempt"])
            if key not in latest or result["exit_code"] == 0:
                latest[key] = result
    newest = max(documents, key=lambda document: document["date"])
    return {
        **{key: newest[key] for key in ("date", "runner", "runner_version", "model", "isolated")},
        # A rerun of failed cases can have fewer trials than the run it completes.
        "trials": max(result["attempt"] for result in latest.values()),
        "overlaps_sha256": newest["overlaps_sha256"],
        "groups": summarize(list(latest.values()), groups),
    }


def report_row(documents: list[dict[str, Any]], groups: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a recorded row from Codex overlap results.json files or one claude plugin eval result."""
    if all(document.get("runner") == "codex" for document in documents):
        return combine_codex(documents, groups)
    if len(documents) != 1:
        raise ValueError("report one Claude result at a time")
    document = documents[0]
    results = claude_results(document, groups)
    if not results:
        raise ValueError("the document has no overlap cases")
    suite = document.get("suite", {})
    return {
        "date": str(document.get("startedAt") or datetime.date.today().isoformat())[:10],
        "runner": "claude",
        "runner_version": document.get("claudeVersion"),
        "model": suite.get("modelOverride"),
        "isolated": True,
        "trials": max(result["attempt"] for result in results),
        "overlaps_sha256": sha256(OVERLAPS),
        "groups": summarize(results, groups),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--group", action="append", dest="groups", help="limit to a group; repeatable")
    parser.add_argument("--case", action="append", dest="cases", help="limit to a case such as overlap-mintlify-02")
    parser.add_argument("--runs", type=int, default=1, help="runs per case (default 1)")
    parser.add_argument("--max-runs", type=int, help="hard cap on codex exec calls; required to run Codex")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--output", type=Path, help="results directory (default: under codex-runs/)")
    parser.add_argument("--dry-run", action="store_true", help="plan and preflight without calling a model")
    parser.add_argument("--isolated", action="store_true", help="run with a throwaway Codex and user home")
    parser.add_argument(
        "--report", type=Path, nargs="+",
        help="report earlier Codex results.json files, combined, or one Claude result",
    )
    parser.add_argument("--record", action="store_true", help="append the summary to evals/overlap-results.jsonl")
    args = parser.parse_args(argv)
    groups = load_groups()

    if args.report:
        try:
            row = report_row([json.loads(path.read_text(encoding="utf-8")) for path in args.report], groups)
        except (OSError, ValueError, KeyError) as error:
            print(f"ERROR: cannot report {' '.join(map(str, args.report))}: {error}", file=sys.stderr)
            return 1
        print("\n".join(matrix_table(name, group) for name, group in row["groups"].items()))
        if args.record:
            record(row)
            print(f"Recorded {row['runner']} overlap results in {RESULTS.relative_to(ROOT)}")
        return 0

    try:
        planned = plan(groups, args.groups, args.runs, args.cases)
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if not planned:
        print("ERROR: no cases matched the filter", file=sys.stderr)
        return 1
    if args.max_runs is None or len(planned) > args.max_runs:
        print(f"ERROR: plan needs {len(planned)} codex exec calls; pass --max-runs of at least that", file=sys.stderr)
        return 1
    collection = sorted(path.parent for path in (ROOT / "skills").glob("*/SKILL.md"))
    tested = sorted({skill for run in planned for skill in run.skills})
    try:
        isolation = find_isolation() if args.isolated else None
        disabled = [] if isolation else [path for skill in collection for path in installed_skill_files(skill.name)]
        for skill in tested:
            # Each preflight builds its own isolated home beside the workspace, so each needs fresh scratch.
            with scratch_dir("codex-overlap-preflight-", isolation) as scratch:
                workspace = Path(scratch) / "workspace"
                prepare_workspace(workspace, collection[0], [], True, collection[1:])
                preflight(workspace, skill, disabled, True, isolation, args.model)
    except (RunnerError, ConversionError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"Plan: {len(planned)} codex exec calls across {len({run.group for run in planned})} groups")
    if args.dry_run:
        return 0

    stamp = datetime.datetime.now(datetime.UTC).strftime("%Y%m%dT%H%M%SZ")
    output = (args.output or DEFAULT_OUTPUT_ROOT / f"overlaps-{stamp}").resolve()
    output.mkdir(parents=True, exist_ok=True)
    version = subprocess.run(["codex", "--version"], capture_output=True, text=True, check=False).stdout.strip()
    results = run_all(planned, lambda run: execute(run, collection, output, args.model, disabled, isolation), args.jobs)
    results.sort(key=lambda result: (result["case"], result["attempt"]))
    complete = len(results) == len(planned) and not any(result["fatal"] for result in results)
    document = {
        "date": stamp[:4] + "-" + stamp[4:6] + "-" + stamp[6:8],
        "runner": "codex",
        "runner_version": version,
        "model": args.model,
        "isolated": isolation is not None,
        "trials": args.runs,
        "overlaps_sha256": sha256(OVERLAPS),
        "complete": complete,
        "groups": summarize(results, groups),
        "results": results,
    }
    (output / "results.json").write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print("\n".join(matrix_table(name, group) for name, group in document["groups"].items()))
    print(f"Results: {output}/results.json")
    if args.record and complete:
        record(report_row([document], groups))
        print(f"Recorded codex overlap results in {RESULTS.relative_to(ROOT)}")
    return 0 if complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
