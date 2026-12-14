#!/usr/bin/env python3
"""Prove each execution case's graders on an output that passes and outputs that fail.

evals/<skill>/references.json holds a passing output for every execution case, and failing
outputs of the kind a plausible baseline would produce for cases with checks or fixtures. An output is
the final reply, the commands the agent ran, and the files it wrote. This script rebuilds the case's
workspace from its fixtures, applies the output, and evaluates every check as the Codex runner does.
Each command check is also run through its Claude grader pattern, so both runners must agree. By
default it never calls a model, so it can run in npm run verify.

With --judge, the Codex judge grades the passing output and each failing output that lists
fails_assertions, on the evidence a real run would give it, built with the runner's own workspace setup
and diff, to show the task is solvable and its assertions are graded as intended. Every judge call
is a billable codex exec, capped by --max-runs.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any

import run_codex_evals as runner
from build_plugin_evals import fixture_path
from eval_checks import RunEvidence, claude_graders, evaluate
from eval_paths import eval_dir

ROOT = Path(__file__).resolve().parents[1]
COMMAND_CHECKS = {"command_ran", "command_not_run"}


def output_path(name: str) -> PurePosixPath:
    """A reference output's file path, refused when it could reach outside the workspace."""
    relative = PurePosixPath(name)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"unsafe output path {name!r}")
    return relative


def apply_output(output: dict[str, Any], skill_dir: Path, files: list[str], workspace: Path) -> RunEvidence:
    """Recreate the case's attached files, then write, change or delete what the output says it did.

    Like the Codex runner's git diff, a file counts as changed only when its final contents differ.
    """
    attached: set[str] = set()
    for item in files:
        source, target = fixture_path(skill_dir, item)
        destination = workspace / Path(*target.parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source, destination)
        attached.add(target.as_posix())
    created: list[str] = []
    changed: list[str] = []
    for name, content in output.get("files", {}).items():
        relative = output_path(name)
        # The Codex runner's git diff reports normalized paths, so ./a and a are the same file.
        path = relative.as_posix()
        destination = workspace / Path(*relative.parts)
        before = destination.read_bytes() if destination.is_file() else None
        if content is None:
            destination.unlink()
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content, encoding="utf-8")
        if content is not None and before == content.encode("utf-8"):
            continue
        (changed if path in attached else created).append(path)
    commands = [command_text(entry) for entry in output.get("commands", [])]
    return RunEvidence(output.get("reply", ""), commands, created, changed, workspace)


def command_text(entry: str | dict[str, Any]) -> str:
    """The command line of a reference command, which is either the command or an object with its output."""
    return entry if isinstance(entry, str) else str(entry["command"])


def command_evidence(entry: str | dict[str, Any]) -> tuple[str, str]:
    """A reference command as the judge sees it, the same way a real run's command appears, and its quoted output."""
    if isinstance(entry, str):
        return runner.command_record(entry, 0), ""
    record = runner.command_record(str(entry["command"]), entry.get("exit_code", 0))
    return record, runner.quoted_tail(str(entry.get("output", "")))


def failing_checks(case: dict[str, Any], output: dict[str, Any], skill_dir: Path) -> tuple[set[int], list[str]]:
    """Return the 1-based numbers of the checks this output fails, and any disagreement between runners."""
    with tempfile.TemporaryDirectory(prefix="eval-reference-") as scratch:
        evidence = apply_output(output, skill_dir, list(case.get("files", [])), Path(scratch))
        failed: set[int] = set()
        disagreements: list[str] = []
        for number, check in enumerate(case["checks"], start=1):
            passed, _ = evaluate(check, evidence)
            if not passed:
                failed.add(number)
            if check["type"] in COMMAND_CHECKS:
                grader = claude_graders(check)[0]
                matched = any(
                    re.search(str(grader["input_match"]), json.dumps({"command": command}))
                    for command in evidence.commands
                )
                claude_passed = matched if check["type"] == "command_ran" else not matched
                if claude_passed != passed:
                    disagreements.append(f"check {number}: Codex says {passed}, the Claude grader says {claude_passed}")
    return failed, disagreements


def check_skill(skill_dir: Path) -> tuple[list[str], int]:
    """Check one skill's references, returning problems and how many outputs were checked."""
    cases = {case["id"]: case for case in json.loads((eval_dir(skill_dir) / "evals.json").read_text())["evals"]}
    path = eval_dir(skill_dir) / "references.json"
    references = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    label = f"evals/{skill_dir.name}/references.json"
    problems: list[str] = []
    covered = {reference["id"]: reference for reference in references}
    problems += [f"{label}: execution eval {case_id} has no reference outputs"
                 for case_id in sorted(cases) if case_id not in covered]
    # A case with fixtures also needs a failing output of the kind a plausible baseline would produce.
    problems += [f"{label}: execution eval {case_id} has fixtures but no failing output"
                 for case_id, case in sorted(cases.items())
                 if case.get("files") and case_id in covered and not covered[case_id].get("fail")]
    outputs = 0
    for reference in references:
        case = cases.get(reference["id"])
        where = f"{label}: case {reference['id']}"
        if case is None:
            problems.append(f"{where}: no such execution eval")
            continue
        assertions = range(1, len(case["assertions"]) + 1)
        problems += [f"{where}: failing output {index} names assertions outside 1-{len(assertions)}"
                     for index, failure in enumerate(reference.get("fail", []), start=1)
                     if not set(failure.get("fails_assertions", [])) <= set(assertions)]
        checks = range(1, len(case.get("checks", [])) + 1)
        if not checks:
            continue
        failed, disagreements = failing_checks(case, reference["pass"], skill_dir)
        outputs += 1
        problems += [f"{where} passing output: {item}" for item in disagreements]
        if failed:
            problems.append(f"{where}: the passing output fails checks {sorted(failed)}")
        shown: set[int] = set()
        for index, failure in enumerate(reference.get("fail", []), start=1):
            failed, disagreements = failing_checks(case, failure, skill_dir)
            outputs += 1
            problems += [f"{where} failing output {index}: {item}" for item in disagreements]
            if failed != set(failure.get("fails", [])):
                problems.append(
                    f"{where}: failing output {index} fails checks {sorted(failed)}, not {failure.get('fails', [])}"
                )
            shown |= failed
        if shown != set(checks):
            problems.append(f"{where}: no failing output fails checks {sorted(set(checks) - shown)}")
    return problems, outputs


def judge_output(
    skill_dir: Path, case: dict[str, Any], output: dict[str, Any], model: str, events: Path,
    isolation: runner.Isolation | None,
) -> tuple[runner.Grade, str | None]:
    """Have the Codex judge grade an output's assertions on the evidence a real run would give it."""
    files = list(case.get("files", []))
    with tempfile.TemporaryDirectory(prefix="eval-reference-judge-") as scratch:
        workspace = Path(scratch) / "workspace"
        # The runner's own setup and diff, so the judge sees exactly what it would after a real run.
        attached = runner.prepare_workspace(workspace, skill_dir, files, False)
        for name, content in output.get("files", {}).items():
            destination = workspace / Path(*output_path(name).parts)
            if content is None:
                destination.unlink()
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(content, encoding="utf-8")
        changes = runner.workspace_changes(workspace)
    grading = runner.judge_prompt(
        runner.task_prompt(case["prompt"], attached),
        case["expected_output"],
        case["assertions"],
        output["reply"],
        runner.attachment_evidence(skill_dir, files),
        [command_evidence(entry)[0] for entry in output.get("commands", [])],
        changes,
        outputs=[command_evidence(entry)[1] for entry in output.get("commands", [])],
    )
    grade, _, _, login_problem = runner.run_judge(
        grading, len(case["assertions"]), skill_dir.name, model, events, isolation
    )
    return grade, login_problem


def judge(skills: list[str], model: str, max_runs: int, output: Path, isolated: bool) -> int:
    """Grade the chosen skills' reference outputs and report every assertion verdict that isn't as declared.

    A passing output should pass every assertion, and a failing output should fail the assertions it lists
    in fails_assertions. Failing outputs that list none are for code checks and aren't judged.
    """
    planned: list[tuple[Path, dict[str, Any], dict[str, Any], str, set[int]]] = []
    for name in skills:
        skill_dir = ROOT / "skills" / name
        cases = {case["id"]: case for case in json.loads((eval_dir(skill_dir) / "evals.json").read_text())["evals"]}
        path = eval_dir(skill_dir) / "references.json"
        for reference in json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []:
            case = cases[reference["id"]]
            # Manual cases are graded by hand, so the judge skips their references. Their code checks still run.
            if "manual" in case.get("tags", []):
                continue
            planned.append((skill_dir, case, reference["pass"], "passing output", set()))
            planned += [
                (skill_dir, case, failure, f"failing output {index}", set(failure["fails_assertions"]))
                for index, failure in enumerate(reference.get("fail", []), start=1)
                if failure.get("fails_assertions")
            ]
    if not planned or len(planned) > max_runs:
        print(f"ERROR: judging needs {len(planned)} codex exec calls; --max-runs is {max_runs}", file=sys.stderr)
        return 1
    isolation = runner.find_isolation() if isolated else None
    misses: list[str] = []
    for skill_dir, case, judged, kind, should_fail in planned:
        where = f"{skill_dir.name} case {case['id']} {kind}"
        events = output / skill_dir.name / f"execution-{case['id']:02d}-{kind.replace(' ', '-')}.jsonl"
        grade, login_problem = judge_output(skill_dir, case, judged, model, events, isolation)
        if login_problem or grade.error:
            print(f"ERROR: {where}: {login_problem or grade.error}", file=sys.stderr)
            return 2
        for number, (assertion, passed, reason) in enumerate(
            zip(case["assertions"], grade.passed, grade.reasons, strict=True), start=1
        ):
            if number in should_fail and passed is not False:
                verdict = "passes" if passed else "is unknown on"
                misses.append(f"{where}: {verdict} an assertion it should fail: {assertion} ({reason})")
            elif not should_fail and passed is not True:
                misses.append(f"{where}: {'unknown' if passed is None else 'fail'}: {assertion} ({reason})")
    for miss in misses:
        print(miss)
    print(f"Judged {len(planned)} reference outputs with {model}; {len(misses)} verdicts not as declared.")
    return 1 if misses else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--judge", action="store_true", help="grade passing outputs' assertions with the judge")
    parser.add_argument("--skill", action="append", dest="skills", help="with --judge, a skill to judge; repeatable")
    parser.add_argument("--model", default=runner.DEFAULT_MODEL, help="judge model")
    parser.add_argument("--max-runs", type=int, default=0, help="with --judge, a hard cap on codex exec calls")
    parser.add_argument("--isolated", action="store_true", help="with --judge, run the judge isolated")
    parser.add_argument("--output", type=Path, default=runner.DEFAULT_OUTPUT_ROOT / "reference-judging",
                        help="where judge events are written")
    args = parser.parse_args(argv)
    if args.judge:
        if not args.skills:
            parser.error("--judge needs at least one --skill")
        return judge(args.skills, args.model, args.max_runs, args.output, args.isolated)
    problems: list[str] = []
    outputs = 0
    for skill_dir in sorted(path.parent for path in (ROOT / "skills").glob("*/SKILL.md")):
        skill_problems, skill_outputs = check_skill(skill_dir)
        problems += skill_problems
        outputs += skill_outputs
    for problem in problems:
        print(f"ERROR: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(f"Every code check passed its reference output and failed a failing one ({outputs} outputs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
