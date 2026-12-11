#!/usr/bin/env python3
"""Tests for the neighbor skill snapshot and how both runners load it."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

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
        wrangler = ("Run or troubleshoot Wrangler", Path("/skills/wrangler/SKILL.md"))
        self.assertEqual(catalog["cloudflare:wrangler"], wrangler)
        self.assertTrue(catalog["feature-spike"][0].endswith("\u2026"))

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
