#!/usr/bin/env python3
"""Calibrate eval judges against human labels.

export   Turn stored Codex runs into a blind labeling page and a labels.json to fill in, and
         record the run's own judge verdicts beside them.
regrade  Grade the same stored responses with another judge model, so candidates are compared
         on identical evidence. Every judge call is a billable codex exec, capped by --max-runs.
score    Compare each judge's verdicts with the labels: agreement and Cohen's kappa on the
         assertions both sides decided, plus how often the judge answered unknown.

Run directories come from npm run evals:codex and stay in the ignored workspace. The labels
themselves are small and can be committed as a calibration set once reviewed.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import run_codex_evals as runner
from build_plugin_evals import fixture_path
from eval_paths import eval_dir

ROOT = Path(__file__).resolve().parents[1]
VERDICT_TEXT = {True: "pass", False: "fail", None: "unknown"}


def stored_runs(run_dir: Path, source: Path = ROOT) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Load a run's graded results, refusing one whose eval files differ from those in the source checkout.

    The judge's evidence is rebuilt from the source checkout's case definitions and fixtures, so they
    must be the ones the run used. Pass --source with a checkout at that version for an older run.
    """
    document = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    skill_dir = source / "skills" / document["skill"]
    same_evals = runner.sha256(eval_dir(skill_dir) / "evals.json") == document["evals_sha256"]["evals.json"]
    # Runs from before fixtures_sha256 was recorded can only be checked against evals.json.
    fixtures = runner.fixtures_sha256(skill_dir)
    same_fixtures = document.get("fixtures_sha256", fixtures) == fixtures
    if not same_evals or not same_fixtures:
        raise ValueError(f"{run_dir.name} used different eval files than {source}; pass --source with that version")
    graded = [result for result in document["results"] if result.get("assertions") and not result.get("grade_error")]
    return document, graded


def case_definition(skill: str, case: str, source: Path = ROOT) -> dict[str, Any]:
    manifest = json.loads((source / "evals" / skill / "evals.json").read_text(encoding="utf-8"))
    number = int(case.rsplit("-", 1)[1])
    return next(item for item in manifest["evals"] if item["id"] == number)


def item_id(run_dir: Path, skill: str, result: dict[str, Any], index: int) -> str:
    """Name one assertion of one stored run; the run directory keeps repeated experiments apart."""
    return f"{run_dir.name}/{skill}/{result['case']}/{result['arm']}-{result['attempt']}/{index + 1}"


def judge_evidence(run_dir: Path, skill: str, result: dict[str, Any], source: Path = ROOT) -> dict[str, Any]:
    """Everything the judge received for a stored run, so people and other judges see the same evidence."""
    definition = case_definition(skill, result["case"], source)
    skill_dir = source / "skills" / skill
    stored = run_dir / "runs" / result["case"] / f"{result['arm']}-{result['attempt']}"
    files = list(definition.get("files", []))
    lines = (stored / "events.jsonl").read_text(encoding="utf-8").splitlines()
    trace = runner.parse_trace(lines, skill)
    attached = [fixture_path(skill_dir, item)[1].as_posix() for item in files]
    return {
        "task": runner.task_prompt(definition["prompt"], attached),
        "expected": definition["expected_output"],
        "response": (stored / "final.md").read_text(encoding="utf-8"),
        "attachments": runner.attachment_evidence(skill_dir, files),
        "commands": trace.commands,
        "outputs": trace.outputs,
        "changes": (stored / "changes.diff").read_text(encoding="utf-8") if (stored / "changes.diff").is_file() else "",
    }


def export(run_dirs: list[Path], output: Path, source: Path = ROOT) -> int:
    items: list[dict[str, Any]] = []
    verdicts: dict[str, dict[str, str]] = {}
    for run_dir in run_dirs:
        document, graded = stored_runs(run_dir, source)
        skill = document["skill"]
        judged = verdicts.setdefault(document["judge_model"], {})
        for result in graded:
            evidence = judge_evidence(run_dir, skill, result, source)
            for index, assertion in enumerate(result["assertions"]):
                identifier = item_id(run_dir, skill, result, index)
                items.append({
                    "id": identifier,
                    "task": evidence["task"],
                    "assertion": assertion["text"],
                    "response": evidence["response"],
                    "attachments": [{"path": path, "text": text} for path, text in evidence["attachments"]],
                    "commands": evidence["commands"],
                    "outputs": evidence["outputs"],
                    "changes": evidence["changes"],
                    "label": None,
                    "note": "",
                })
                judged[identifier] = VERDICT_TEXT[assertion["passed"]]
    output.mkdir(parents=True, exist_ok=True)
    (output / "labels.json").write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    # Each judge model's verdicts go to their own file, so scoring never credits one model with another's.
    for judge, judged in verdicts.items():
        (output / f"verdicts-{judge}.json").write_text(json.dumps(judged, indent=2), encoding="utf-8")
    (output / "label.html").write_text(labeling_page(items), encoding="utf-8")
    print(f"Wrote {len(items)} items to {output}. Open label.html, label each one, then save labels.json.")
    return 0


def labeling_page(items: list[dict[str, Any]]) -> str:
    """A self-contained page: no network requests, progress kept in localStorage, labels downloaded as JSON."""
    # Inside a script element only a closing tag can end the data early, and JSON allows "<\/".
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Label judge calibration items</title>
<style>
body { font: 15px/1.5 -apple-system, system-ui, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; }
article { border-top: 1px solid #ddd; padding: 1.25rem 0; }
pre { white-space: pre-wrap; background: #f6f6f6; padding: .75rem; max-height: 22rem; overflow: auto; }
details pre { max-height: 12rem; }
.assertion { font-weight: 600; }
fieldset { border: 0; padding: 0; display: flex; gap: 1rem; align-items: center; }
input[type=text] { flex: 1; }
header { position: sticky; top: 0; background: white; padding: .5rem 0; display: flex; gap: 1rem; align-items: center; }
</style></head><body>
<header><strong id="progress"></strong><button id="save">Download labels.json</button></header>
<p>Judge each assertion against the response and the evidence under it, which is what the judge saw.
Pick unsure when you can't tell.</p>
<main id="items"></main>
<script id="data" type="application/json">""" + data + """</script>
<script>
const items = JSON.parse(document.getElementById("data").textContent);
const saved = JSON.parse(localStorage.getItem("judge-labels") || "{}");
const main = document.getElementById("items");
function progress() {
  const done = items.filter(item => saved[item.id] && saved[item.id].label).length;
  document.getElementById("progress").textContent = done + " of " + items.length + " labeled";
}
items.forEach((item, index) => {
  const article = document.createElement("article");
  const name = "label-" + index;
  article.innerHTML =
    "<div><small></small></div><details><summary>Task</summary><pre class=task></pre></details>" +
    "<p class=assertion></p><pre class=response></pre>" +
    "<details><summary>Commands, output and tool calls</summary><pre class=commands></pre></details>" +
    "<details><summary>Workspace changes</summary><pre class=changes></pre></details>" +
    "<details><summary>Attached files</summary><pre class=attachments></pre></details><fieldset>" +
    ["pass", "fail", "unsure"].map(value =>
      "<label><input type=radio name=" + name + " value=" + value + "> " + value + "</label>").join("") +
    "<input type=text placeholder='Note (optional)'></fieldset>";
  article.querySelector("small").textContent = item.id;
  article.querySelector(".task").textContent = item.task;
  article.querySelector(".assertion").textContent = item.assertion;
  article.querySelector(".response").textContent = item.response;
  const outputs = item.outputs || [];
  article.querySelector(".commands").textContent =
    (item.commands || []).map((command, index) => command + (outputs[index] || "")).join("\\n") || "(none)";
  article.querySelector(".changes").textContent = item.changes || "(none)";
  article.querySelector(".attachments").textContent =
    (item.attachments || []).map(file => "== " + file.path + "\\n" + file.text).join("\\n\\n") || "(none)";
  const current = saved[item.id] || {};
  article.querySelectorAll("input[type=radio]").forEach(radio => {
    radio.checked = radio.value === current.label;
    radio.addEventListener("change", () => {
      saved[item.id] = { ...(saved[item.id] || {}), label: radio.value };
      localStorage.setItem("judge-labels", JSON.stringify(saved));
      progress();
    });
  });
  const note = article.querySelector("input[type=text]");
  note.value = current.note || "";
  note.addEventListener("input", () => {
    saved[item.id] = { ...(saved[item.id] || {}), note: note.value };
    localStorage.setItem("judge-labels", JSON.stringify(saved));
  });
  main.appendChild(article);
});
document.getElementById("save").addEventListener("click", () => {
  const labeled = items.map(item => ({ ...item, label: (saved[item.id] || {}).label || null,
                                       note: (saved[item.id] || {}).note || "" }));
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([JSON.stringify(labeled, null, 2)], { type: "application/json" }));
  link.download = "labels.json";
  link.click();
});
progress();
</script></body></html>
"""


def regrade(
    run_dir: Path, judge_model: str, max_runs: int, output: Path, isolated: bool, source: Path = ROOT
) -> int:
    document, graded = stored_runs(run_dir, source)
    if len(graded) > max_runs:
        print(f"ERROR: regrading needs {len(graded)} judge calls, above --max-runs {max_runs}", file=sys.stderr)
        return 1
    skill = document["skill"]
    isolation = runner.find_isolation() if isolated else None
    verdicts: dict[str, str] = {}
    for result in graded:
        evidence = judge_evidence(run_dir, skill, result, source)
        assertions = [item["text"] for item in result["assertions"]]
        grading = runner.judge_prompt(
            evidence["task"],
            evidence["expected"],
            assertions,
            evidence["response"],
            evidence["attachments"],
            evidence["commands"],
            evidence["changes"],
            outputs=evidence["outputs"],
        )
        events = output.parent / "regrade-events" / result["case"] / f"{result['arm']}-{result['attempt']}.jsonl"
        grade, _, _, login_problem = runner.run_judge(grading, len(assertions), skill, judge_model, events, isolation)
        if login_problem or grade.error:
            print(f"ERROR: {result['case']} {result['arm']}-{result['attempt']}: {login_problem or grade.error}",
                  file=sys.stderr)
            return 2
        for index, passed in enumerate(grade.passed):
            verdicts[item_id(run_dir, skill, result, index)] = VERDICT_TEXT[passed]
    output.write_text(json.dumps(verdicts, indent=2), encoding="utf-8")
    print(f"Wrote {len(verdicts)} verdicts from {judge_model} to {output}")
    return 0


def kappa(pairs: list[tuple[str, str]]) -> float | None:
    """Cohen's kappa for two raters' pass/fail decisions."""
    if not pairs:
        return None
    observed = sum(left == right for left, right in pairs) / len(pairs)
    left_pass = sum(left == "pass" for left, _ in pairs) / len(pairs)
    right_pass = sum(right == "pass" for _, right in pairs) / len(pairs)
    expected = left_pass * right_pass + (1 - left_pass) * (1 - right_pass)
    # When both raters gave one answer throughout, chance agreement is total and kappa is undefined.
    return None if expected == 1 else round((observed - expected) / (1 - expected), 3)


def score(labels_path: Path, verdict_paths: list[Path]) -> dict[str, Any]:
    """Compare each judge's verdicts with the labels; files named for the same judge are combined first."""
    labels = {item["id"]: item["label"] for item in json.loads(labels_path.read_text(encoding="utf-8"))}
    decided = {key: value for key, value in labels.items() if value in ("pass", "fail")}
    report: dict[str, Any] = {"labeled": sum(value is not None for value in labels.values()), "decided": len(decided)}
    judges: dict[str, dict[str, str]] = {}
    for path in verdict_paths:
        combined = judges.setdefault(path.stem.removeprefix("verdicts-"), {})
        for key, verdict in json.loads(path.read_text(encoding="utf-8")).items():
            if combined.setdefault(key, verdict) != verdict:
                raise ValueError(f"{path} gives {key} a different verdict than another file for the same judge")
    for judge, verdicts in judges.items():
        pairs = [(label, verdicts[key]) for key, label in decided.items() if verdicts.get(key) in ("pass", "fail")]
        unknown = sum(verdicts.get(key) == "unknown" for key in decided)
        disagreements = sorted(
            key for key, label in decided.items() if verdicts.get(key) not in (label, "unknown", None)
        )
        report[judge] = {
            "compared": len(pairs),
            "agreement": round(sum(left == right for left, right in pairs) / len(pairs), 3) if pairs else None,
            "kappa": kappa(pairs),
            "unknown": unknown,
            "disagreements": disagreements,
        }
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    commands = parser.add_subparsers(dest="command", required=True)
    exporting = commands.add_parser("export")
    exporting.add_argument("runs", type=Path, nargs="+", help="run directories holding results.json")
    exporting.add_argument("--output", type=Path, required=True)
    exporting.add_argument("--source", type=Path, default=ROOT, help="checkout holding the eval files the runs used")
    regrading = commands.add_parser("regrade")
    regrading.add_argument("run", type=Path)
    regrading.add_argument("--judge-model", required=True)
    regrading.add_argument("--max-runs", type=int, required=True)
    regrading.add_argument("--output", type=Path, required=True, help="verdicts-<judge>.json to write")
    regrading.add_argument("--isolated", action="store_true")
    regrading.add_argument("--source", type=Path, default=ROOT, help="checkout holding the eval files the run used")
    scoring = commands.add_parser("score")
    scoring.add_argument("--labels", type=Path, required=True)
    scoring.add_argument("verdicts", type=Path, nargs="+")
    args = parser.parse_args(argv)
    try:
        if args.command == "export":
            return export(args.runs, args.output, args.source)
        if args.command == "regrade":
            return regrade(args.run, args.judge_model, args.max_runs, args.output, args.isolated, args.source)
        print(json.dumps(score(args.labels, args.verdicts), indent=2))
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
