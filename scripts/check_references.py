#!/usr/bin/env python3
"""Prove each execution case's code checks on an output that passes and outputs that fail.

skills/<skill>/evals/references.json holds, for each case with checks, a passing output and one or
more failing outputs of the kind a plausible baseline would produce. An output is the final reply,
the commands the agent ran, and the files it wrote. This script rebuilds the case's workspace from
its fixtures, applies the output, and evaluates every check as the Codex runner does. Each command
check is also run through its Claude grader pattern, so both runners must agree. It never calls a model.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any

from build_plugin_evals import fixture_path
from eval_checks import RunEvidence, claude_graders, evaluate

ROOT = Path(__file__).resolve().parents[1]
COMMAND_CHECKS = {"command_ran", "command_not_run"}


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
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"unsafe output path {name!r}")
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
    return RunEvidence(output.get("reply", ""), list(output.get("commands", [])), created, changed, workspace)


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
    cases = {case["id"]: case for case in json.loads((skill_dir / "evals" / "evals.json").read_text())["evals"]}
    path = skill_dir / "evals" / "references.json"
    references = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    label = f"{skill_dir.name}/evals/references.json"
    problems: list[str] = []
    covered = {reference["id"] for reference in references}
    problems += [f"{label}: execution eval {case_id} has checks but no reference outputs"
                 for case_id, case in sorted(cases.items()) if case.get("checks") and case_id not in covered]
    outputs = 0
    for reference in references:
        case = cases.get(reference["id"])
        where = f"{label}: case {reference['id']}"
        if case is None:
            problems.append(f"{where}: no such execution eval")
            continue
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
            if failed != set(failure["fails"]):
                problems.append(f"{where}: failing output {index} fails {sorted(failed)}, not {failure['fails']}")
            shown |= failed
        if shown != set(checks):
            problems.append(f"{where}: no failing output fails checks {sorted(set(checks) - shown)}")
    return problems, outputs


def main() -> int:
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
