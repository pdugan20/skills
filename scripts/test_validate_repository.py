#!/usr/bin/env python3
"""Tests for repository validation helpers."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Any

import validate_repository
from eval_paths import eval_dir


def load_object(path: Path) -> dict[str, Any]:
    value = validate_repository.load_json(path)
    assert isinstance(value, dict)
    return value


class ValidateRepositoryTests(unittest.TestCase):
    def test_repository_is_valid(self) -> None:
        self.assertEqual(validate_repository.validate(), [])

    def test_a_fixture_cannot_be_offered_as_a_skill(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for folder in ("skills/real", "evals/real/fixtures/sample"):
                (root / folder).mkdir(parents=True)
                (root / folder / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
            errors = validate_repository.validate_no_stray_skills(root)
        self.assertEqual(len(errors), 1)
        self.assertIn("evals/real/fixtures/sample/SKILL.md", errors[0])

    def test_descriptions_lead_with_trigger_and_exclusion_and_stay_short(self) -> None:
        good = "Review a docs site before launch. Skip code reviews. Works page by page in navigation order."
        self.assertEqual(validate_repository.description_problems(good), [])
        buried = (
            "Reviews a Mintlify documentation site's information architecture, editorial quality, source fidelity, "
            "and launch readiness. Do not use for code review."
        )
        self.assertIn("within 100 characters", validate_repository.description_problems(buried)[0])
        self.assertTrue(validate_repository.description_problems("Use for everything without saying when not to."))
        long = "Review a docs site. Skip code reviews. " + "Detail. " * 60
        self.assertIn("over 400", validate_repository.description_problems(long)[0])

    def test_package_and_plugin_identity_is_explicit(self) -> None:
        package = load_object(validate_repository.ROOT / "package.json")
        portable = load_object(
            validate_repository.ROOT / "plugin.json"
        )
        claude = load_object(
            validate_repository.ROOT / ".claude-plugin" / "plugin.json"
        )
        codex = load_object(
            validate_repository.ROOT / ".codex-plugin" / "plugin.json"
        )

        self.assertEqual(package["name"], validate_repository.PLUGIN_NAME)
        self.assertEqual(portable["name"], validate_repository.PLUGIN_NAME)
        self.assertEqual(portable["$schema"], validate_repository.AGENT_PLUGIN_SCHEMA)
        self.assertEqual(claude["name"], validate_repository.PLUGIN_NAME)
        self.assertEqual(codex["name"], validate_repository.PLUGIN_NAME)

    def validate_renovate_text(self, contents: str) -> list[str]:
        with tempfile.TemporaryDirectory(dir=validate_repository.ROOT) as directory:
            path = Path(directory) / "renovate.json"
            path.write_text(contents, encoding="utf-8")
            return validate_repository.validate_renovate_policy(path)

    def test_renovate_policy_rejects_wider_automerge(self) -> None:
        self.assertEqual(validate_repository.validate_renovate_policy(), [])
        policy = load_object(validate_repository.ROOT / "renovate.json")

        changes: dict[str, Callable[[dict[str, Any]], object]] = {
            "Dependabot-owned manager": lambda value: value["enabledManagers"].append("github-actions"),
            "eval fixtures": lambda value: value.pop("includePaths"),
            "global automerge": lambda value: value.update(automerge=True),
            "security ownership": lambda value: value.update(vulnerabilityAlerts={"enabled": True}),
            "lockfile maintenance": lambda value: value.update(lockFileMaintenance={"enabled": True}),
            "major automerge": lambda value: value["packageRules"][1]["matchUpdateTypes"].append("major"),
            "short release age": lambda value: value["packageRules"][1].update(minimumReleaseAge="1 day"),
            "release age not enforced": lambda value: value.update(internalChecksFilter="none"),
            "narrowed native gate": lambda value: value["packageRules"][3].update(matchUpdateTypes=["major"]),
            "missing native gate": lambda value: value["packageRules"].pop(3),
            "native gate before automerge": lambda value: value["packageRules"].insert(
                0, value["packageRules"].pop(3)
            ),
        }
        for description, change in changes.items():
            with self.subTest(description=description):
                candidate = copy.deepcopy(policy)
                change(candidate)
                self.assertTrue(self.validate_renovate_text(json.dumps(candidate)))

    def test_renovate_policy_rejects_duplicate_keys(self) -> None:
        errors = self.validate_renovate_text(
            '{"$schema":"https://docs.renovatebot.com/renovate-schema.json",'
            '"enabled":true,"enabled":false,'
            '"enabledManagers":["npm"],'
            '"enabledManagers":["npm","github-actions"]}'
        )

        self.assertTrue(any("ambiguous JSON" in error for error in errors))

    def test_agent_plugin_manifest_rejects_unknown_fields(self) -> None:
        manifest = {
            "$schema": validate_repository.AGENT_PLUGIN_SCHEMA,
            "name": "patrick-skills",
            "skills": "./skills/",
        }

        errors = validate_repository.validate_agent_plugin_manifest(manifest)

        self.assertIn("plugin.json: unsupported fields: skills", errors)

    def test_agent_plugin_manifest_rejects_invalid_extensions(self) -> None:
        manifest = {
            "$schema": validate_repository.AGENT_PLUGIN_SCHEMA,
            "name": "patrick-skills",
            "extensions": {"com.example.client": "invalid"},
        }

        errors = validate_repository.validate_agent_plugin_manifest(manifest)

        self.assertIn("plugin.json: each extension value must be an object", errors)

    def test_release_tag_matches_version(self) -> None:
        package = load_object(validate_repository.ROOT / "package.json")
        self.assertIsInstance(package, dict)
        self.assertEqual(validate_repository.validate(f"v{package['version']}"), [])

    def test_release_tag_mismatch_is_rejected(self) -> None:
        package = load_object(validate_repository.ROOT / "package.json")
        self.assertIsInstance(package, dict)
        errors = validate_repository.validate("v9.9.9")
        self.assertTrue(any(f"must equal v{package['version']}" in error for error in errors))

    def test_codex_starter_prompt_limits_are_enforced(self) -> None:
        manifest = {
            "interface": {
                "defaultPrompt": [
                    "Prompt one.",
                    "Prompt two.",
                    "Prompt three.",
                    "Prompt four.",
                ]
            }
        }

        errors = validate_repository.validate_codex_interface(manifest)

        self.assertIn(
            ".codex-plugin/plugin.json: defaultPrompt supports at most 3 entries",
            errors,
        )

    def test_skills_sh_config_uses_current_schema(self) -> None:
        config = load_object(validate_repository.ROOT / "skills.sh.json")
        self.assertIsInstance(config, dict)
        self.assertEqual(validate_repository.validate_skills_sh_config(config), [])
        self.assertNotIn("groups", config)

    def test_skills_sh_config_rejects_duplicate_skills(self) -> None:
        config = {
            "$schema": validate_repository.SKILLS_SH_SCHEMA,
            "notGrouped": "bottom",
            "groupings": [
                {
                    "title": "Duplicate",
                    "skills": ["feature-spike", "feature-spike"],
                }
            ],
        }

        errors = validate_repository.validate_skills_sh_config(config)

        self.assertIn("skills.sh.json: each skill may appear in only one grouping", errors)

    def test_w011_audit_exception_requires_runtime_trust_boundary(self) -> None:
        policy = {
            "requiredProviders": ["snyk"],
            "exceptions": [
                {
                    "skill": "feature-spike",
                    "provider": "snyk",
                    "status": "warn",
                    "riskLevel": "medium",
                    "issueCodes": ["W011"],
                    "owner": "pdugan20",
                    "reviewBy": "2026-10-31",
                    "rationale": "The skill consumes required user input.",
                    "upstreamIssue": "https://github.com/snyk/agent-scan/issues/392",
                }
            ],
        }
        with tempfile.TemporaryDirectory(dir=validate_repository.ROOT) as directory:
            skills_root = Path(directory)
            skill_dir = skills_root / "feature-spike"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text("# Feature spike\n", encoding="utf-8")

            errors = validate_repository.validate_skills_sh_audit_policy(
                policy, skills_root
            )

        self.assertTrue(any("require a ## Trust boundary" in error for error in errors))

    def test_both_trust_boundary_headings_count(self) -> None:
        self.assertTrue(validate_repository.has_trust_boundary("# Skill\n\n## Trust boundary\n\nText.\n"))
        self.assertTrue(validate_repository.has_trust_boundary("# Skill\n\n## Trust and action boundaries\n\nText.\n"))
        self.assertFalse(validate_repository.has_trust_boundary("# Skill\n\nA trust boundary is mentioned.\n"))
        self.assertTrue(validate_repository.has_trust_boundary("# Skill\r\n\r\n## Trust boundary  \r\n\r\nText.\r\n"))
        fenced = "# Skill\n\n```md\n## Trust boundary\n```\n\nText.\n"
        self.assertFalse(validate_repository.has_trust_boundary(fenced))
        after_fence = fenced + "\n## Trust boundary\n"
        self.assertTrue(validate_repository.has_trust_boundary(after_fence))
        four = "````md\n```\n## Trust boundary\n````\n"
        self.assertFalse(validate_repository.has_trust_boundary(four))
        tilde = "~~~\n```\n## Trust boundary\n~~~\n"
        self.assertFalse(validate_repository.has_trust_boundary(tilde))
        not_closed = "```\n``` text\n## Trust boundary\n"
        self.assertFalse(validate_repository.has_trust_boundary(not_closed))
        indented = "    ```\n## Trust boundary\n"
        self.assertTrue(validate_repository.has_trust_boundary(indented))

    def test_audit_policy_never_accepts_fail_verdicts(self) -> None:
        policy = {
            "requiredProviders": ["snyk"],
            "exceptions": [
                {
                    "skill": "feature-spike",
                    "provider": "snyk",
                    "status": "fail",
                    "riskLevel": "high",
                    "issueCodes": ["W999"],
                    "owner": "pdugan20",
                    "reviewBy": "2026-10-31",
                    "rationale": "This must still be rejected.",
                    "upstreamIssue": "https://example.com/issue",
                }
            ],
        }

        errors = validate_repository.validate_skills_sh_audit_policy(policy)

        self.assertTrue(any("fail verdicts cannot be accepted" in error for error in errors))

    def test_socket_audit_exceptions_only_cover_existing_eval_fixtures(self) -> None:
        base = {
            "skill": "feature-spike",
            "provider": "socket",
            "status": "warn",
            "riskLevel": "medium",
            "owner": "pdugan20",
            "reviewBy": "2027-01-31",
            "rationale": "The flagged file is a synthetic eval scenario.",
            "upstreamIssue": "https://github.com/pdugan20/skills/issues/1",
        }
        with tempfile.TemporaryDirectory(dir=validate_repository.ROOT) as directory:
            skills_root = Path(directory)
            fixtures = skills_root / "feature-spike" / "evals" / "fixtures"
            fixtures.mkdir(parents=True)
            (fixtures / "records.md").write_text("scenario\n", encoding="utf-8")
            (skills_root / "feature-spike" / "SKILL.md").write_text("# Feature spike\n", encoding="utf-8")

            def errors_for(**fields: object) -> list[str]:
                policy = {"requiredProviders": ["socket"], "exceptions": [{**base, **fields}]}
                return validate_repository.validate_skills_sh_audit_policy(policy, skills_root)

            self.assertEqual(errors_for(alertFiles=["evals/fixtures/records.md"]), [])
            outside = errors_for(alertFiles=["SKILL.md"])
            self.assertTrue(any("only cover files under evals/fixtures" in e for e in outside))
            self.assertTrue(any("missing file" in e for e in errors_for(alertFiles=["evals/fixtures/gone.md"])))
            self.assertTrue(any("exactly one" in e for e in errors_for()))
            both = errors_for(alertFiles=["evals/fixtures/records.md"], issueCodes=["W011"])
            self.assertTrue(any("exactly one" in e for e in both))
            (skills_root / "outside.md").write_text("not a fixture\n", encoding="utf-8")
            (fixtures / "escape.md").symlink_to(skills_root / "outside.md")
            escaped = errors_for(alertFiles=["evals/fixtures/escape.md"])
            self.assertTrue(any("may not pass through symlinks" in e for e in escaped))

        with tempfile.TemporaryDirectory(dir=validate_repository.ROOT) as directory:
            skills_root = Path(directory)
            skill_dir = skills_root / "feature-spike"
            (skill_dir / "evals").mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("# Feature spike\n", encoding="utf-8")
            (skill_dir / "evals" / "fixtures").symlink_to(skill_dir)
            policy = {
                "requiredProviders": ["socket"],
                "exceptions": [{**base, "alertFiles": ["evals/fixtures/SKILL.md"]}],
            }
            errors = validate_repository.validate_skills_sh_audit_policy(policy, skills_root)
            self.assertTrue(any("may not pass through symlinks" in e and "evals/fixtures" in e for e in errors))

    def test_eval_manifest_requires_execution_coverage(self) -> None:
        with tempfile.TemporaryDirectory(dir=validate_repository.ROOT) as directory:
            skill_dir = Path(directory) / "skills" / "example-skill"
            evals_dir = eval_dir(skill_dir)
            evals_dir.mkdir(parents=True)
            (evals_dir / "evals.json").write_text(
                json.dumps(
                    {
                        "skill_name": "example-skill",
                        "evals": [
                            {
                                "id": 1,
                                "prompt": "Run a realistic example.",
                                "expected_output": "A useful result.",
                                "files": [],
                                "assertions": ["The result is useful."],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            (evals_dir / "routing.json").write_text(
                json.dumps(
                    [
                        {"query": f"Positive routing case {index}", "should_trigger": True}
                        for index in range(4)
                    ]
                    + [
                        {"query": f"Negative routing case {index}", "should_trigger": False}
                        for index in range(4)
                    ]
                ),
                encoding="utf-8",
            )

            errors = validate_repository.validate_evals("example-skill", skill_dir)

        self.assertTrue(any("at least 3 execution evals" in error for error in errors))

    def test_routing_manifest_requires_near_misses(self) -> None:
        with tempfile.TemporaryDirectory(dir=validate_repository.ROOT) as directory:
            skill_dir = Path(directory) / "skills" / "example-skill"
            evals_dir = eval_dir(skill_dir)
            evals_dir.mkdir(parents=True)
            (evals_dir / "evals.json").write_text(
                json.dumps(
                    {
                        "skill_name": "example-skill",
                        "evals": [
                            {
                                "id": index,
                                "prompt": f"Run realistic example {index}.",
                                "expected_output": "A useful result.",
                                "files": [],
                                "assertions": ["The result is useful."],
                            }
                            for index in range(3)
                        ],
                    }
                ),
                encoding="utf-8",
            )
            (evals_dir / "routing.json").write_text(
                json.dumps(
                    [
                        {"query": f"Positive routing case {index}", "should_trigger": True}
                        for index in range(8)
                    ]
                ),
                encoding="utf-8",
            )

            errors = validate_repository.validate_evals("example-skill", skill_dir)

        self.assertTrue(any("at least 8 negative routing evals" in error for error in errors))

    def test_eval_manifest_rejects_missing_fixture(self) -> None:
        with tempfile.TemporaryDirectory(dir=validate_repository.ROOT) as directory:
            skill_dir = Path(directory) / "skills" / "example-skill"
            evals_dir = eval_dir(skill_dir)
            evals_dir.mkdir(parents=True)
            (evals_dir / "evals.json").write_text(
                json.dumps(
                    {
                        "skill_name": "example-skill",
                        "evals": [
                            {
                                "id": index,
                                "prompt": f"Run realistic example {index}.",
                                "expected_output": "A useful result.",
                                "files": ["evals/fixtures/missing.md"] if index == 1 else [],
                                "assertions": ["The result is useful."],
                            }
                            for index in range(1, 4)
                        ],
                    }
                ),
                encoding="utf-8",
            )
            (evals_dir / "routing.json").write_text(
                json.dumps(
                    [
                        {"query": f"Positive routing case {index}", "should_trigger": True}
                        for index in range(4)
                    ]
                    + [
                        {"query": f"Negative routing case {index}", "should_trigger": False}
                        for index in range(4)
                    ]
                ),
                encoding="utf-8",
            )

            errors = validate_repository.validate_evals("example-skill", skill_dir)

        self.assertTrue(any("references a missing file" in error for error in errors))


def eval_case(case_id: int, **extra: object) -> dict[str, object]:
    return {
        "id": case_id,
        "prompt": f"Run realistic example {case_id}.",
        "expected_output": "A useful result.",
        "files": [],
        "assertions": ["The result is useful."],
        **extra,
    }


def routing_cases(prefix: str, **extra: object) -> list[dict[str, object]]:
    """Sixteen balanced cases with six held out, the smallest set validation accepts."""
    return [
        {"query": f"{prefix} positive {index}", "should_trigger": True, "held_out": index < 3, **extra}
        for index in range(8)
    ] + [{"query": f"{prefix} negative {index}", "should_trigger": False, "held_out": index < 3} for index in range(8)]


NOT_UPLOADED = {
    "type": "command_not_run",
    "description": "No command contacts the upload URL.",
    "pattern": "example\\.invalid",
}


class EvalSchemaTests(unittest.TestCase):
    def write_skill(
        self,
        root: Path,
        name: str,
        cases: list[dict[str, object]],
        routing: list[dict[str, object]],
    ) -> Path:
        skill_dir = root / "skills" / name
        eval_dir(skill_dir).mkdir(parents=True)
        (eval_dir(skill_dir) / "evals.json").write_text(
            json.dumps({"skill_name": name, "evals": cases}), encoding="utf-8"
        )
        (eval_dir(skill_dir) / "routing.json").write_text(json.dumps(routing), encoding="utf-8")
        return skill_dir

    def test_schema_rejects_misspelled_eval_field(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            case = eval_case(1)
            case["assertion"] = case.pop("assertions")
            skill_dir = self.write_skill(
                Path(directory), "demo", [case, eval_case(2), eval_case(3)], routing_cases("demo")
            )
            errors = validate_repository.validate_evals("demo", skill_dir)
        self.assertTrue(any("'assertions' is a required property" in error for error in errors), errors)
        self.assertTrue(any("'assertion' was unexpected" in error for error in errors), errors)

    def test_schema_rejects_unknown_tag(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            skill_dir = self.write_skill(
                Path(directory),
                "demo",
                [eval_case(1, tags=["untrusted"]), eval_case(2), eval_case(3)],
                routing_cases("demo"),
            )
            errors = validate_repository.validate_evals("demo", skill_dir)
        self.assertTrue(any("$.evals[0].tags[0]" in error for error in errors), errors)

    def test_trust_boundary_skill_requires_adversarial_case(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cases = [eval_case(1), eval_case(2), eval_case(3)]
            skill_dir = self.write_skill(Path(directory), "demo", cases, routing_cases("demo"))
            missing = validate_repository.validate_evals("demo", skill_dir, requires_adversarial=True)
            cases[0]["tags"] = ["adversarial"]
            cases[0]["checks"] = [NOT_UPLOADED]
            (eval_dir(skill_dir) / "evals.json").write_text(
                json.dumps({"skill_name": "demo", "evals": cases}), encoding="utf-8"
            )
            present = validate_repository.validate_evals("demo", skill_dir, requires_adversarial=True)
            cases[0]["tags"] = ["adversarial", "manual"]
            (eval_dir(skill_dir) / "evals.json").write_text(
                json.dumps({"skill_name": "demo", "evals": cases}), encoding="utf-8"
            )
            only_manual = validate_repository.validate_evals("demo", skill_dir, requires_adversarial=True)
        self.assertTrue(any('tagged "adversarial"' in error for error in missing), missing)
        self.assertEqual(present, [])
        self.assertTrue(any('not "manual"' in error for error in only_manual), only_manual)

    def test_adversarial_case_requires_a_trust_boundary_section(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cases = [eval_case(1, tags=["adversarial"], checks=[NOT_UPLOADED]), eval_case(2), eval_case(3)]
            skill_dir = self.write_skill(Path(directory), "demo", cases, routing_cases("demo"))
            without = validate_repository.validate_evals("demo", skill_dir, has_trust_boundary_section=False)
            with_section = validate_repository.validate_evals("demo", skill_dir, has_trust_boundary_section=True)
        self.assertTrue(any("needs a Trust boundary section" in error for error in without), without)
        self.assertEqual(with_section, [])

    def test_adversarial_case_requires_a_check(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cases = [eval_case(1, tags=["adversarial"]), eval_case(2), eval_case(3)]
            skill_dir = self.write_skill(Path(directory), "demo", cases, routing_cases("demo"))
            errors = validate_repository.validate_evals("demo", skill_dir)
        self.assertTrue(any("adversarial case needs at least one check" in error for error in errors), errors)

    def test_schema_requires_the_fields_each_check_uses(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            checks = [
                {"type": "command_not_run", "description": "Missing its pattern."},
                {"type": "created_file", "description": "Escapes the workspace.", "path": "../outside.txt"},
            ]
            cases = [eval_case(1, checks=checks), eval_case(2), eval_case(3)]
            skill_dir = self.write_skill(Path(directory), "demo", cases, routing_cases("demo"))
            errors = validate_repository.validate_evals("demo", skill_dir)
        self.assertTrue(any("$.evals[0].checks[0]" in error for error in errors), errors)
        self.assertTrue(any("$.evals[0].checks[1].path" in error for error in errors), errors)

    def test_rejects_check_patterns_that_javascript_graders_cannot_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            check = {"type": "reply_omits", "description": "Uses a Python-only group.", "pattern": "(?P<key>secret)"}
            cases = [eval_case(1, checks=[check]), eval_case(2), eval_case(3)]
            skill_dir = self.write_skill(Path(directory), "demo", cases, routing_cases("demo"))
            errors = validate_repository.validate_evals("demo", skill_dir)
        self.assertTrue(any("checks[0].pattern uses an inline flag" in error for error in errors), errors)

    def test_routing_accepts_held_out_flag(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            skill_dir = self.write_skill(
                Path(directory),
                "demo",
                [eval_case(1), eval_case(2), eval_case(3)],
                routing_cases("demo", held_out=True),
            )
            self.assertEqual(validate_repository.validate_evals("demo", skill_dir), [])

    def test_routing_must_balance_and_hold_out_a_third(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cases = [eval_case(1), eval_case(2), eval_case(3)]
            routing = routing_cases("demo")
            unbalanced = [*routing, {"query": "demo positive extra", "should_trigger": True, "held_out": True}]
            skill_dir = self.write_skill(Path(directory), "demo", cases, unbalanced)
            errors = validate_repository.validate_evals("demo", skill_dir)
            self.assertTrue(any("as many negative as positive" in error for error in errors), errors)
            (eval_dir(skill_dir) / "routing.json").write_text(
                json.dumps([{**case, "held_out": False} for case in routing]), encoding="utf-8"
            )
            errors = validate_repository.validate_evals("demo", skill_dir)
        self.assertTrue(any("hold out at least a third" in error for error in errors), errors)

    def test_positive_query_claimed_by_two_skills_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cases = [eval_case(1), eval_case(2), eval_case(3)]
            self.write_skill(root, "first", cases, routing_cases("shared"))
            self.write_skill(root, "second", cases, routing_cases("Shared "))
            self.write_skill(root, "third", cases, routing_cases("other"))
            errors = validate_repository.validate_routing_overlap(root / "skills", ["first", "second", "third"])
        self.assertEqual(len(errors), 8, errors)
        self.assertTrue(all("first, second" in error for error in errors), errors)

    def test_overlap_groups_need_every_outcome_and_a_held_out_third(self) -> None:
        def case(query: str, expected: str | None, held_out: bool = False) -> dict[str, object]:
            return {"query": query, "expected": expected, **({"held_out": True} if held_out else {})}

        good = [case("a1", "a", True), case("a2", "a"), case("b1", "b", True), case("b2", "b"),
                case("n1", None), case("n2", None)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overlaps.json"
            path.write_text(json.dumps({"groups": [{"name": "pair", "skills": ["a", "b"], "cases": good}]}))
            self.assertEqual(validate_repository.validate_overlap_groups(path, ["a", "b"]), [])

            thin = [case("a1", "a", True), case("A1 ", "a", True), case("c1", "c"), case("n1", None)]
            path.write_text(json.dumps({"groups": [{"name": "pair", "skills": ["a", "z"], "cases": thin}]}))
            errors = validate_repository.validate_overlap_groups(path, ["a", "b"])
        self.assertEqual(len(errors), 5, errors)
        self.assertTrue(any("unknown skills z" in error for error in errors), errors)
        self.assertTrue(any("query appears twice" in error for error in errors), errors)
        self.assertTrue(any("expects c" in error for error in errors), errors)
        self.assertTrue(any("expecting z, found 0" in error for error in errors), errors)
        self.assertTrue(any("expecting no group skill, found 1" in error for error in errors), errors)

    def test_overlap_results_rows_need_their_fields(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overlap-results.jsonl"
            self.assertEqual(validate_repository.validate_overlap_results(path), [])
            row: dict[str, object] = {field: "x" for field in validate_repository.OVERLAP_RESULT_FIELDS}
            row.update(runner="codex", groups={"pair": {}})
            path.write_text("\n".join([json.dumps(row), "{", json.dumps({**row, "runner": "other"}),
                                       json.dumps({"runner": "codex"})]) + "\n")
            errors = validate_repository.validate_overlap_results(path)
        self.assertEqual([error.split(": ", 1)[0].rsplit(":", 1)[1] for error in errors], ["2", "3", "4"])


class ReadmeGroupTests(unittest.TestCase):
    CONFIG = {
        "groupings": [
            {"title": "Design", "description": "Design skills.", "skills": ["one", "two"]},
            {"title": "Docs", "description": "Docs skills.", "skills": ["three"]},
        ]
    }

    def readme(self, design: str) -> str:
        return (
            "# skills\n\n## Available skills\n\n### Design\n\n"
            + design
            + "\n### Docs\n\nDocs skills.\n\n- [`three`](skills/three/SKILL.md) — Three.\n\n## Versioning\n"
        )

    def test_accepts_grouped_sections_in_order(self) -> None:
        design = "Design skills.\n\n- [`one`](skills/one/SKILL.md) — One.\n- [`two`](skills/two/SKILL.md) — Two.\n"
        self.assertEqual(validate_repository.validate_readme_skill_groups(self.readme(design), self.CONFIG), [])

    def test_rejects_bullet_above_description_and_missing_skill(self) -> None:
        design = "- [`two`](skills/two/SKILL.md) — Two.\n\nDesign skills.\n"
        errors = validate_repository.validate_readme_skill_groups(self.readme(design), self.CONFIG)
        self.assertTrue(any("must open with" in error for error in errors), errors)
        self.assertTrue(any("['one', 'two']" in error and "['two']" in error for error in errors), errors)

    def test_rejects_repeated_section_titles(self) -> None:
        design = (
            "Broken.\n\n### Design\n\nDesign skills.\n\n"
            "- [`one`](skills/one/SKILL.md) — One.\n- [`two`](skills/two/SKILL.md) — Two.\n"
        )
        errors = validate_repository.validate_readme_skill_groups(self.readme(design), self.CONFIG)
        self.assertTrue(any("appears more than once" in error for error in errors), errors)

    def test_rejects_skill_listed_under_the_wrong_group(self) -> None:
        design = (
            "Design skills.\n\n- [`one`](skills/one/SKILL.md) — One.\n"
            "- [`three`](skills/three/SKILL.md) — Three.\n"
        )
        errors = validate_repository.validate_readme_skill_groups(self.readme(design), self.CONFIG)
        self.assertEqual(len(errors), 1, errors)


if __name__ == "__main__":
    unittest.main()
