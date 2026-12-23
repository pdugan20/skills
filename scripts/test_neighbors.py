#!/usr/bin/env python3
"""Tests for the neighbor skill snapshot and how both runners load it."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build_plugin_evals
import run_codex_evals as runner
import snapshot_neighbors
import validate_repository


def prompt_input(*entries: str) -> str:
    listing = (
        "<skills_instructions>\n### Skill roots\n- \x60r0\x60 = \x60/skills\x60\n### Available skills\n"
        + "\n".join(entries)
        + "\n</skills_instructions>"
    )
    return json.dumps([{"type": "message", "content": [{"type": "input_text", "text": listing}]}])


class CatalogTests(unittest.TestCase):
    def test_reads_names_shown_descriptions_and_paths(self) -> None:
        text = prompt_input(
            "- cloudflare:wrangler: Run or troubleshoot Wrangler (file: r0/wrangler/SKILL.md)",
            "- feature-spike: Build the smallest decision-producing slice that\u2026 (file: r0/feature-spike/SKILL.md)",
        )
        catalog = runner.skill_catalog(text)
        self.assertEqual(catalog["cloudflare:wrangler", Path("/skills/wrangler/SKILL.md")],
                         "Run or troubleshoot Wrangler")
        self.assertTrue(catalog["feature-spike", Path("/skills/feature-spike/SKILL.md")].endswith("\u2026"))

    def test_default_and_described_catalogs_keep_the_same_name_path_pairs(self) -> None:
        rows = ["- tools:demo: (file: r0/one/SKILL.md)", "- tools:demo: (file: r0/two words/SKILL.md)"]
        compact = runner.skill_catalog(prompt_input(*rows))
        described = runner.skill_catalog(prompt_input(*(row.replace(": (file:", ": Use it: test. (file:")
                                                        for row in rows)))
        self.assertEqual(compact, {("tools:demo", Path("/skills/one/SKILL.md")): "",
                                   ("tools:demo", Path("/skills/two words/SKILL.md")): ""})
        self.assertEqual(compact.keys(), described.keys())
        self.assertEqual(set(described.values()), {"Use it: test."})

    def test_invalid_and_partial_catalogs_fail_without_repeating_the_listing(self) -> None:
        good = "- demo: (file: r0/demo/SKILL.md)"
        for raw in ("private input", "{}", "[null]", "[]", prompt_input(), prompt_input(good, "private row"),
                    prompt_input(good, good), prompt_input(good.replace("r0/", "r7/private/")),
                    prompt_input(good.replace("r0/", "r0/../private/")), prompt_input(good.replace("SKILL.md", "x")),
                    prompt_input(good).replace("</skills_instructions>", "")):
            with self.subTest(raw=raw), self.assertRaisesRegex(runner.RunnerError, "prompt-input") as raised:
                runner.skill_catalog(raw)
            self.assertNotIn("private", str(raised.exception))

    def test_preflight_uses_the_catalog_instead_of_unrelated_text(self) -> None:
        with patch("run_codex_evals.subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = prompt_input("- other: Mentions demo/SKILL.md (file: r0/other/SKILL.md)")
            with self.assertRaises(runner.RunnerError):
                runner.preflight(Path("/work"), "demo", [], True)
            self.assertEqual(runner.preflight(Path("/work"), "demo", [], False), "")
            run.return_value.stdout = prompt_input("- demo: (file: r0/demo/SKILL.md)", "- private").replace(
                "/skills", "/work/.agents/skills", 1)
            with self.assertRaisesRegex(runner.RunnerError, "prompt-input"):
                runner.preflight(Path("/work"), "demo", [], True)
            run.return_value.stdout = prompt_input("- demo: (file: r0/demo/SKILL.md)").replace(
                "/skills", "/work/.agents/skills", 1)
            self.assertEqual(runner.preflight(Path("/work"), "demo", [], True), "")
            with self.assertRaises(runner.RunnerError):
                runner.preflight(Path("/different"), "demo", [], True)

    def test_stubs_keep_plugin_names_and_install_in_both_arms(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = root / "neighbors.json"
            snapshot.write_text(json.dumps({"skills": [
                {"name": "cloudflare:wrangler", "description": "Run Wrangler: deploy \"workers\".", "source": "p"}]}))
            stubs = runner.write_neighbor_stubs(root / "stubs", snapshot)
            text = (stubs[0] / "SKILL.md").read_text()
            skill = root / "demo"
            skill.mkdir()
            (skill / "SKILL.md").write_text("---\nname: demo\n---\n")
            runner.prepare_workspace(root / "without", skill, [], False, stubs)
            installed = sorted(path.name for path in (root / "without" / ".agents" / "skills").iterdir())
        self.assertEqual(stubs[0].name, "cloudflare--wrangler")
        self.assertIn('name: "cloudflare:wrangler"', text)
        self.assertIn('description: "Run Wrangler: deploy \\"workers\\"."', text)
        self.assertEqual(installed, ["cloudflare--wrangler"])


class SnapshotTests(unittest.TestCase):
    def test_snapshot_does_not_replace_described_neighbors_with_empty_or_ambiguous_stubs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lock = root / "lock.json"
            lock.write_text('{"skills": {}}')
            target = root / "neighbors.json"
            target.write_text("preserved")
            for rows in (["- demo: (file: r0/demo/SKILL.md)"],
                         ["- demo: One (file: r0/demo/SKILL.md)", "- demo: Two (file: r0/other/SKILL.md)"]):
                with (
                    patch.object(snapshot_neighbors, "NEIGHBORS", target),
                    patch.object(snapshot_neighbors, "source_of", return_value="public"),
                    patch("snapshot_neighbors.subprocess.run") as run,
                    patch("sys.stderr"),
                ):
                    run.return_value.stdout = prompt_input(*rows)
                    self.assertEqual(snapshot_neighbors.main(["--lock", str(lock)]), 1)
                    self.assertEqual(target.read_text(), "preserved")
                    self.assertIn("omit_skill_descriptions", run.call_args_list[1].args[0])

    def test_keeps_only_public_sources(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            original = (snapshot_neighbors.HOME, snapshot_neighbors.PLUGIN_CACHE)
            snapshot_neighbors.HOME = home
            snapshot_neighbors.PLUGIN_CACHE = home / ".codex" / "plugins" / "cache"
            try:
                tooling = home / "agent-tooling"
                paths = {
                    "system": home / ".codex" / "skills" / ".system" / "imagegen" / "SKILL.md",
                    "personal": home / ".codex" / "skills" / "outlook-local" / "SKILL.md",
                    "public plugin": snapshot_neighbors.PLUGIN_CACHE / "cloudflare" / "wrangler" / "SKILL.md",
                    "private plugin": snapshot_neighbors.PLUGIN_CACHE / "acme-internal" / "x" / "SKILL.md",
                    "locked": tooling / ".agents" / "skills" / "animate" / "SKILL.md",
                    "locked private": tooling / ".agents" / "skills" / "internal-runbook" / "SKILL.md",
                    "ours": tooling / ".agents" / "skills" / "feature-spike" / "SKILL.md",
                    "unlocked": tooling / ".agents" / "skills" / "rune-pr-batch" / "SKILL.md",
                }
                locks = {"animate": "emilkowalski/skills", "feature-spike": "pdugan20/skills",
                         "internal-runbook": "acme/private-runbooks"}

                def is_public(source: str) -> bool:
                    return source != "acme/private-runbooks"

                sources = {key: snapshot_neighbors.source_of(path, locks, tooling, is_public)
                           for key, path in paths.items()}
            finally:
                snapshot_neighbors.HOME, snapshot_neighbors.PLUGIN_CACHE = original
        self.assertEqual(sources, {
            "system": "codex-system", "personal": None, "public plugin": "plugin:cloudflare",
            "private plugin": None, "locked": "emilkowalski/skills", "locked private": None, "ours": None,
            "unlocked": None,
        })

    def test_validation_rejects_own_and_private_skills(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "neighbors.json"
            skills = [{"name": name, "description": "d"} for name in
                      ("animate", "patrick-skills:feature-spike", "feature-spike", "rune-workplace:rune-voice")]
            path.write_text(json.dumps({"skills": [*skills, {"name": "animate", "description": ""}]}))
            errors = validate_repository.validate_neighbors(path, ["feature-spike"])
        self.assertEqual(len(errors), 4, errors)


class ClaudePluginTests(unittest.TestCase):
    def test_neighbor_plugin_uses_claude_names_and_refuses_collisions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = root / "neighbors.json"
            snapshot.write_text(json.dumps({"skills": [{"name": "cloudflare:wrangler", "description": "d"}]}))
            plugin = build_plugin_evals.write_neighbor_plugin(root / "out", snapshot)
            names = [path.name for path in (plugin / "skills").iterdir()]
            snapshot.write_text(json.dumps({"skills": [{"name": "a:b", "description": "d"},
                                                       {"name": "a-b", "description": "d"}]}))
            with self.assertRaisesRegex(build_plugin_evals.ConversionError, "a-b"):
                build_plugin_evals.write_neighbor_plugin(root / "other", snapshot)
        self.assertEqual(names, ["cloudflare-wrangler"])
        references = build_plugin_evals.plugin_reference(root / "c" / "d", root, [root / "n"])
        self.assertEqual(references, ["../..", "../../n"])


if __name__ == "__main__":
    unittest.main()
