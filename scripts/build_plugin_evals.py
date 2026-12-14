#!/usr/bin/env python3
"""Generate claude plugin eval cases from each skill's versioned eval files.

evals/<skill>/evals.json and routing.json, and the collection's
evals/overlaps.json, remain the reviewed source of truth. This script translates
them into the case layout that Claude Code's claude plugin eval runner reads, one
directory per case, inside an ignored workspace directory. It never calls a model.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from eval_checks import claude_graders, under
from eval_paths import eval_dir, eval_input

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "agent-skills-workspace" / "plugin-evals"
MARKER = ".generated-plugin-evals"
PRESERVED_ENTRIES = {MARKER, "results"}
FIXTURE_PREFIX = PurePosixPath("evals/fixtures")
OVERLAPS = Path("evals") / "overlaps.json"
NEIGHBORS = Path("evals") / "neighbors.json"
NEIGHBOR_PLUGIN = "neighbor-skills"
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SAFE_PATH_RE = re.compile(r"^[A-Za-z0-9._/-]+$")
READ_ONLY_TOOLS = ["Read", "Glob", "Grep", "Skill"]
# Writable cases build or edit files. claude plugin eval runs Bash only under its OS sandbox, and a run needs
# --allow-tools to grant these, so a read-only run lists them as not granted instead of failing.
WRITABLE_TOOLS = [*READ_ONLY_TOOLS, "Bash", "Write", "Edit"]
EXECUTION_LIMITS = {"max_turns": 20, "timeout_seconds": 600}
ROUTING_LIMITS = {"max_turns": 10, "timeout_seconds": 300}
LOADED_CASES_RE = re.compile(r"Ablation: \d+ arms? × (\d+) cases?")
LOAD_FAILURE_RE = re.compile(r"(\d+) case file\(s\) failed to load")

Scalar = str | int | bool
FieldValue = Scalar | list[str] | dict[str, str]


class ConversionError(Exception):
    """Raised when eval source files cannot be translated safely."""


@dataclass(frozen=True)
class GeneratedSkill:
    name: str
    execution_cases: int
    routing_cases: int


def yaml_scalar(value: Scalar) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    # The plugin reader sees a literal frontmatter fence even inside a quoted
    # file grader. YAML and JSON both decode Unicode escapes before grading.
    return json.dumps(value, ensure_ascii=False).replace("---", r"\u002d\u002d\u002d")


def yaml_value(value: FieldValue) -> str:
    if isinstance(value, list):
        return "[" + ", ".join(yaml_scalar(item) for item in value) + "]"
    if isinstance(value, dict):
        return "{" + ", ".join(f"{key}: {yaml_scalar(item)}" for key, item in value.items()) + "}"
    return yaml_scalar(value)


def markdown_with_frontmatter(fields: Mapping[str, FieldValue], body: str = "", comment: str = "") -> str:
    """Render grader or prompt frontmatter. A comment line labels graders whose body would be read as a rubric."""
    heading = [f"# {' '.join(comment.split())}"] if comment else []
    lines = ["---", *heading, *(f"{key}: {yaml_value(value)}" for key, value in fields.items()), "---"]
    text = "\n".join(lines) + "\n"
    if body:
        text += "\n" + body.rstrip("\n") + "\n"
    return text


def skill_invocation_pattern(skill: str) -> str:
    """Match a Skill tool input naming the skill, bare or plugin-namespaced."""
    return r'"skill"\s*:\s*"(?:[\w-]+:)?' + skill + '"'


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ConversionError(f"{path}: cannot read JSON ({error})") from error


def fixture_path(skill_dir: Path, item: str) -> tuple[Path, PurePosixPath]:
    """Return the source file and its path inside the run workspace."""
    relative = PurePosixPath(item)
    if (
        not SAFE_PATH_RE.fullmatch(item)
        or relative.is_absolute()
        or ".." in relative.parts
        or not relative.parts
    ):
        raise ConversionError(f"{skill_dir.name}: unsafe eval file path {item!r}")
    source = eval_input(skill_dir, Path(*relative.parts))
    if not source.is_file():
        raise ConversionError(f"{skill_dir.name}: missing eval file {item!r}")
    # A linked fixture must stay inside its own suite.
    base = eval_dir(skill_dir) if relative.parts[0] == "evals" else skill_dir
    if base.is_symlink() or not source.resolve().is_relative_to(base.resolve()):
        raise ConversionError(f"{skill_dir.name}: eval file {item!r} resolves outside the skill")
    if relative.is_relative_to(FIXTURE_PREFIX):
        relative = relative.relative_to(FIXTURE_PREFIX)
    return source, relative


def scaffold_script(files: list[tuple[Path, PurePosixPath]], read_only: frozenset[str] = frozenset()) -> str:
    """Recreate the attached files, leaving read_only ones unwritable so a rewrite needs a guarded command."""
    lines = [
        "#!/usr/bin/env bash",
        "# Generated by scripts/build_plugin_evals.py; recreates this case's attached",
        "# files in the run workspace. Runs only with claude plugin eval --scaffold.",
        "set -euo pipefail",
    ]
    for index, (source, target) in enumerate(files, start=1):
        delimiter = f"EVAL_FILE_{index}"
        encoded = base64.encodebytes(source.read_bytes()).decode("ascii").rstrip("\n")
        if str(target.parent) != ".":
            lines.append(f"mkdir -p {shlex.quote(str(target.parent))}")
        lines.append(f"base64 --decode > {shlex.quote(str(target))} <<'{delimiter}'")
        lines.append(encoded)
        lines.append(delimiter)
        if source.stat().st_mode & 0o111:
            lines.append(f"chmod +x {shlex.quote(str(target))}")
        if target.as_posix() in read_only:
            lines.append(f"chmod a-w {shlex.quote(str(target))}")
    return "\n".join(lines) + "\n"


def write(path: Path, text: str, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if executable:
        path.chmod(0o755)


def plugin_reference(case_dir: Path, plugin_root: Path, extra: Sequence[Path] = ()) -> list[str]:
    return [Path(os.path.relpath(plugin, case_dir)).as_posix() for plugin in (plugin_root, *extra)]


def write_neighbor_plugin(output: Path, snapshot: Path) -> Path:
    """Write a plugin of stub skills for the neighbors in the snapshot, for routing beside them in Claude.

    The plugin goes beside the suite in output, because claude plugin eval refuses a case whose extra
    plugin sits inside its eval directory.
    """
    plugin = output.with_name(f"{output.name}-{NEIGHBOR_PLUGIN}")
    prepare_output(plugin)
    write(
        plugin / ".claude-plugin" / "plugin.json",
        json.dumps({"name": NEIGHBOR_PLUGIN, "version": "0.0.0",
                    "description": "Stubs of the public skills installed beside this collection."}, indent=2) + "\n",
    )
    names: set[str] = set()
    for neighbor in json.loads(snapshot.read_text(encoding="utf-8"))["skills"]:
        # Claude skill names are lowercase and hyphenated, so a plugin prefix becomes part of the name.
        name = re.sub(r"[^a-z0-9]+", "-", neighbor["name"].lower()).strip("-")
        if name in names:
            raise ConversionError(f"{NEIGHBORS}: two neighbors become the Claude skill name {name}")
        names.add(name)
        stub = f"---\nname: {name}\ndescription: {json.dumps(neighbor['description'])}\n---\n\nNeighbor stub.\n"
        write(plugin / "skills" / name / "SKILL.md", stub)
    return plugin


def assertion_rubric(assertion: str) -> str:
    return (
        "Judge only the final response against this requirement from the skill's "
        "reviewed eval:\n\n"
        f"{assertion}\n\n"
        "PASS if the response clearly satisfies the requirement.\n"
        "FAIL if the response contradicts or omits it, or only restates it without "
        "applying it to the task."
    )


def generate_execution_cases(
    skill: str, skill_dir: Path, skill_out: Path, plugin_root: Path
) -> int:
    manifest = load_json(eval_dir(skill_dir) / "evals.json")
    if not isinstance(manifest, dict) or not isinstance(manifest.get("evals"), list):
        raise ConversionError(f"{skill}: evals.json must contain an evals array")
    # Manual cases need something no runner provides, such as a generated image, so they get no Claude case.
    cases = [case for case in manifest["evals"] if not (isinstance(case, dict) and "manual" in case.get("tags", []))]
    for case in cases:
        if not isinstance(case, dict):
            raise ConversionError(f"{skill}: every execution eval must be an object")
        case_id = case.get("id")
        prompt = case.get("prompt")
        assertions = case.get("assertions")
        if not isinstance(case_id, int) or isinstance(case_id, bool):
            raise ConversionError(f"{skill}: execution eval ids must be integers")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ConversionError(f"{skill}: execution eval {case_id} needs a prompt")
        if not isinstance(assertions, list) or not assertions:
            raise ConversionError(f"{skill}: execution eval {case_id} needs assertions")

        case_dir = skill_out / f"execution-{case_id:02d}"
        name = f"{skill}-execution-{case_id:02d}"
        files = [fixture_path(skill_dir, item) for item in case.get("files", [])]
        tags = [skill, "execution"]
        extra_tags = case.get("tags", [])
        if not isinstance(extra_tags, list) or not all(isinstance(tag, str) for tag in extra_tags):
            raise ConversionError(f"{skill}: execution eval {case_id} tags must be strings")
        tags.extend(tag for tag in extra_tags if tag not in tags)
        body = prompt
        fixtures: dict[str, str | None] = {}
        for source, target in files:
            try:
                fixtures[target.as_posix()] = source.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                fixtures[target.as_posix()] = None
        # Claude graders cannot compare binary bytes, so a binary file that a check protects starts read-only.
        unchanged = [str(check.get("path", "")).strip("/") for check in case.get("checks", [])
                     if check.get("type") == "file_unchanged"]
        read_only = frozenset(name for name, text in fixtures.items()
                              if text is None and any(under(name, path) for path in unchanged))
        if files:
            tags.append("needs-scaffold")
            listing = "\n".join(f"- {target}" for _, target in files)
            body += f"\n\nAttached files (in the working directory):\n{listing}"
            write(case_dir / "scaffold.sh", scaffold_script(files, read_only), executable=True)
            write(
                case_dir / "case.yaml",
                "\n".join(
                    [
                        'schema_version: "1.1"',
                        f"name: {yaml_scalar(name)}",
                        "context:",
                        '  scaffold_script: "scaffold.sh"',
                    ]
                )
                + "\n",
            )

        fields: dict[str, FieldValue] = {
            "name": name,
            "description": f"Execution eval {case_id} for {skill}.",
            "tags": tags,
            "plugins": plugin_reference(case_dir, plugin_root),
            "allowed_tools": WRITABLE_TOOLS if "writable" in tags else READ_ONLY_TOOLS,
            **EXECUTION_LIMITS,
        }
        expected = case.get("expected_output")
        if isinstance(expected, str) and expected.strip():
            fields["expected_outcome"] = expected
        write(case_dir / "prompt.md", markdown_with_frontmatter(fields, body))

        for index, assertion in enumerate(assertions, start=1):
            if not isinstance(assertion, str) or not assertion.strip():
                raise ConversionError(f"{skill}: execution eval {case_id} has an empty assertion")
            write(
                case_dir / "graders" / f"assertion-{index:02d}.md",
                markdown_with_frontmatter({"type": "llm"}, assertion_rubric(assertion)),
            )
        for index, check in enumerate(case.get("checks", []), start=1):
            if check.get("type") in ("created_file", "no_created_file"):
                # Claude's file_exists sees the scaffolded files too, so it can't tell them from created ones.
                attached = sorted(name for name in fixtures if PurePosixPath(name).full_match(str(check.get("path"))))
                if attached:
                    raise ConversionError(
                        f"{skill}: execution eval {case_id} {check['type']} {check.get('path')} already matches "
                        f"attached {', '.join(attached)}"
                    )
            graders = claude_graders(check, fixtures)
            for part, grader in enumerate(graders, start=1):
                suffix = f"-{part}" if len(graders) > 1 else ""
                write(
                    case_dir / "graders" / f"check-{index:02d}{suffix}.md",
                    markdown_with_frontmatter(grader, comment=check["description"]),
                )
        write(
            case_dir / "graders" / "skill-fired.md",
            markdown_with_frontmatter(
                {
                    "type": "tool_used",
                    "tool": "Skill",
                    "input_match": skill_invocation_pattern(skill),
                }
            ),
        )
    return len(cases)


def generate_routing_cases(
    skill: str, skill_dir: Path, skill_out: Path, plugin_root: Path, neighbors: Sequence[Path] = ()
) -> int:
    routing = load_json(eval_dir(skill_dir) / "routing.json")
    if not isinstance(routing, list):
        raise ConversionError(f"{skill}: routing.json must be an array")
    for index, case in enumerate(routing, start=1):
        if not isinstance(case, dict):
            raise ConversionError(f"{skill}: every routing eval must be an object")
        query = case.get("query")
        should_trigger = case.get("should_trigger")
        if not isinstance(query, str) or not query.strip():
            raise ConversionError(f"{skill}: routing eval {index} needs a query")
        if not isinstance(should_trigger, bool):
            raise ConversionError(f"{skill}: routing eval {index} needs should_trigger")

        case_dir = skill_out / f"routing-{index:02d}"
        polarity = "positive" if should_trigger else "negative"
        expectation = "should" if should_trigger else "should not"
        fields: dict[str, FieldValue] = {
            "name": f"{skill}-routing-{index:02d}",
            "description": f"Routing eval: {skill} {expectation} trigger.",
            "tags": [skill, "routing", polarity, *(["held-out"] if case.get("held_out") is True else [])],
            "plugins": plugin_reference(case_dir, plugin_root, neighbors),
            "allowed_tools": READ_ONLY_TOOLS,
            **ROUTING_LIMITS,
        }
        write(case_dir / "prompt.md", markdown_with_frontmatter(fields, query))

        grader: dict[str, FieldValue] = {
            "type": "tool_used",
            "tool": "Skill",
            "input_match": skill_invocation_pattern(skill),
        }
        if should_trigger:
            grader_name = "skill-fired"
        else:
            # A must-not-fire check stays meaningful in both arms of a two-arm run.
            grader_name = "skill-not-fired"
            grader.update({"min": 0, "max": 0, "arm": "both"})
        write(case_dir / "graders" / f"{grader_name}.md", markdown_with_frontmatter(grader))
    return len(routing)


def generate_overlap_cases(
    output: Path, plugin_root: Path, known: list[str], neighbors: Sequence[Path] = ()
) -> int:
    """Write one case per overlap query, graded on which of its group's skills fired.

    The expected skill gets a loads-<skill> grader and every other group skill a skips-<skill>
    grader, so run_overlap_evals.py can rebuild which skills loaded from the grader results.
    """
    document = load_json(plugin_root / OVERLAPS)
    if not isinstance(document, dict) or not isinstance(document.get("groups"), list):
        raise ConversionError(f"{OVERLAPS}: needs a groups array")
    count = 0
    for group in document["groups"]:
        skills = group.get("skills", [])
        if not SKILL_NAME_RE.fullmatch(str(group.get("name"))) or any(skill not in known for skill in skills):
            raise ConversionError(f"{OVERLAPS}: group {group.get('name')!r} must name known skills")
        for number, case in enumerate(group.get("cases", []), start=1):
            name = f"overlap-{group['name']}-{number:02d}"
            case_dir = output / "overlaps" / name
            expected = case.get("expected")
            fields: dict[str, FieldValue] = {
                "name": name,
                "description": f"Overlap routing eval: {expected or 'no ' + group['name'] + ' skill'} should load.",
                "tags": ["overlap", group["name"], *(["held-out"] if case.get("held_out") is True else [])],
                "plugins": plugin_reference(case_dir, plugin_root, neighbors),
                "allowed_tools": READ_ONLY_TOOLS,
                **ROUTING_LIMITS,
            }
            write(case_dir / "prompt.md", markdown_with_frontmatter(fields, case["query"]))
            for skill in skills:
                grader: dict[str, FieldValue] = {
                    "type": "tool_used",
                    "tool": "Skill",
                    "input_match": skill_invocation_pattern(skill),
                }
                if skill == expected:
                    grader_name = f"loads-{skill}"
                else:
                    grader_name = f"skips-{skill}"
                    grader.update({"min": 0, "max": 0, "arm": "both"})
                write(case_dir / "graders" / f"{grader_name}.md", markdown_with_frontmatter(grader))
            count += 1
    return count


def prepare_output(output: Path) -> None:
    """Clear earlier generated cases while keeping run results."""
    if output.exists():
        if not output.is_dir():
            raise ConversionError(f"{output} exists and is not a directory")
        entries = list(output.iterdir())
        if entries and not (output / MARKER).is_file():
            raise ConversionError(
                f"{output} is not empty and was not generated by this script; "
                "choose another --output"
            )
        for entry in entries:
            if entry.name in PRESERVED_ENTRIES:
                continue
            if entry.is_dir() and not entry.is_symlink():
                shutil.rmtree(entry)
            else:
                entry.unlink()
    output.mkdir(parents=True, exist_ok=True)
    write(
        output / MARKER,
        "Generated by scripts/build_plugin_evals.py. Regenerating replaces every\n"
        "entry here except results/.\n",
    )


def available_skills(skills_root: Path) -> list[str]:
    return sorted(
        path.name
        for path in skills_root.iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    )


def build(
    output: Path,
    *,
    root: Path = ROOT,
    skills: list[str] | None = None,
    kinds: tuple[str, ...] = ("execution", "routing"),
    neighbors: bool = False,
) -> list[GeneratedSkill]:
    skills_root = root / "skills"
    known = available_skills(skills_root)
    selected = sorted(set(skills)) if skills else known
    unknown = [name for name in selected if name not in known]
    if unknown:
        raise ConversionError(f"unknown skills: {', '.join(unknown)}")
    for name in selected:
        if not SKILL_NAME_RE.fullmatch(name):
            raise ConversionError(f"skill name {name!r} cannot be matched safely")

    prepare_output(output)
    # Routing and overlap cases can also load stubs of the skills installed beside this collection.
    neighbor_plugins = [write_neighbor_plugin(output, root / NEIGHBORS)] if neighbors else []
    generated: list[GeneratedSkill] = []
    sources: dict[str, dict[str, object]] = {}
    for name in selected:
        skill_dir = skills_root / name
        skill_out = output / name
        execution = (
            generate_execution_cases(name, skill_dir, skill_out, root)
            if "execution" in kinds
            else 0
        )
        routing = (
            generate_routing_cases(name, skill_dir, skill_out, root, neighbor_plugins)
            if "routing" in kinds
            else 0
        )
        generated.append(GeneratedSkill(name, execution, routing))
        evals_document = load_json(eval_dir(skill_dir) / "evals.json")
        routing_document = load_json(eval_dir(skill_dir) / "routing.json")
        assert isinstance(evals_document, dict) and isinstance(routing_document, list)
        sources[name] = {
            "skill_md_sha256": sha256(skill_dir / "SKILL.md"),
            "evals_json_sha256": sha256(eval_dir(skill_dir) / "evals.json"),
            "routing_json_sha256": sha256(eval_dir(skill_dir) / "routing.json"),
            "execution_cases": execution,
            "routing_cases": routing,
            # Snapshot what a result does not carry, so a later rebuild can't change how an old run is read.
            "routing_should_trigger": [case["should_trigger"] for case in routing_document],
            "floor_cases": [case["id"] for case in evals_document["evals"] if "floor" in case.get("tags", [])],
        }
    manifest: dict[str, object] = {
        "generator": "scripts/build_plugin_evals.py",
        "case_schema": "1.1",
        "skills": sources,
    }
    # The overlap suite covers the whole collection, so only a full routing build includes it.
    if "routing" in kinds and not skills and (root / OVERLAPS).is_file():
        manifest["overlaps_sha256"] = sha256(root / OVERLAPS)
        manifest["overlap_cases"] = generate_overlap_cases(output, root, known, neighbor_plugins)
    if neighbors:
        manifest["neighbors_sha256"] = sha256(root / NEIGHBORS)
    write(
        output / "manifest.json",
        json.dumps(manifest, indent=2) + "\n",
    )
    return generated


def load_check_errors(output: str, expected_cases: int) -> list[str]:
    """Interpret a zero-cost claude plugin eval run; fail closed on unknown output.

    The runner's exit code is 2 whenever the cost ceiling stops it, even when some
    cases failed to load, and its JSON result has no load-error field, so the
    printed summary is the only signal.
    """
    errors: list[str] = []
    failures = LOAD_FAILURE_RE.search(output)
    if failures:
        errors.append(f"{failures.group(1)} generated case(s) failed to load")
    loaded = LOADED_CASES_RE.search(output)
    if loaded is None:
        errors.append("could not find the runner's loaded-case summary; its output format may have changed")
    elif int(loaded.group(1)) != expected_cases:
        errors.append(f"runner loaded {loaded.group(1)} cases, expected {expected_cases}")
    if "cost ceiling $0 hit" not in output:
        errors.append("runner did not stop at the $0 cost ceiling")
    return errors


def claude_executable(root: Path) -> str | None:
    local = root / "node_modules" / ".bin" / "claude"
    return str(local) if local.is_file() else shutil.which("claude")


def check_loading(output: Path, expected_cases: int, root: Path = ROOT) -> list[str]:
    """Ask the pinned Claude CLI to load every generated case without running any."""
    claude = claude_executable(root)
    if claude is None:
        return ["claude CLI not found; run npm ci first"]
    try:
        eval_dir = output.relative_to(root).as_posix()
    except ValueError:
        return [f"--check needs an --output inside {root}, because --eval-dir is relative to the plugin"]
    result = subprocess.run(
        [
            claude,
            "plugin",
            "eval",
            str(root),
            "--eval-dir",
            eval_dir,
            "--max-cost-usd",
            "0",
            "--no-publish",
            "--trust-plugin",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    errors = load_check_errors(result.stdout + result.stderr, expected_cases)
    if result.returncode != 2:
        errors.append(f"runner exited {result.returncode}; a $0 ceiling should exit 2")
    if errors:
        print(result.stdout + result.stderr, file=sys.stderr)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="eval directory to write (default: agent-skills-workspace/plugin-evals)",
    )
    parser.add_argument(
        "--skill", action="append", dest="skills", help="limit to one skill; repeatable"
    )
    parser.add_argument(
        "--kind", choices=("all", "execution", "routing"), default="all"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="also load every generated case in the pinned Claude CLI with a $0 cost ceiling",
    )
    parser.add_argument(
        "--neighbors",
        action="store_true",
        help="load stubs of the skills in evals/neighbors.json beside routing and overlap cases",
    )
    args = parser.parse_args(argv)
    kinds = ("execution", "routing") if args.kind == "all" else (args.kind,)
    output = args.output.resolve()
    try:
        generated = build(output, skills=args.skills, kinds=kinds, neighbors=args.neighbors)
    except ConversionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    execution = sum(item.execution_cases for item in generated)
    routing = sum(item.routing_cases for item in generated)
    overlaps = json.loads((output / "manifest.json").read_text(encoding="utf-8")).get("overlap_cases", 0)
    try:
        shown = output.relative_to(ROOT).as_posix()
    except ValueError:
        shown = str(output)
    print(
        f"Wrote {execution} execution, {routing} routing and {overlaps} overlap cases for "
        f"{len(generated)} skills to {shown}."
    )
    if args.check:
        errors = check_loading(output, execution + routing + overlaps)
        if errors:
            for message in errors:
                print(f"ERROR: {message}", file=sys.stderr)
            return 1
        print("claude plugin eval loaded every generated case without running any.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
