#!/usr/bin/env python3
"""Tests for counting skill loads in local session logs."""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from collections import Counter
from contextlib import redirect_stdout
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import session_skill_loads as loads

NAMES = ["feature-spike", "feature-delivery"]


class DetectionTests(unittest.TestCase):
    def test_loads_come_from_skill_paths_or_skill_tool_input(self) -> None:
        read = "sed -n 1,80p ~/.agents/skills/feature-spike/SKILL.md"
        self.assertEqual(loads.shell_reads(read, NAMES), {"feature-spike"})
        self.assertEqual(loads.shell_reads("cat docs/feature-spike-notes.md", NAMES), set())
        note = 'echo "See ~/.agents/skills/feature-spike/SKILL.md" >> NOTES.md'
        self.assertEqual(loads.shell_reads(note, NAMES), set())
        skill = {"type": "tool_use", "name": "Skill", "input": {"skill": "patrick-skills:feature-delivery"}}
        self.assertEqual(loads.claude_loads(skill, NAMES), {"feature-delivery"})
        path = "/u/.agents/skills/feature-spike/SKILL.md"
        read_tool = {"type": "tool_use", "name": "Read", "input": {"file_path": path}}
        self.assertEqual(loads.claude_loads(read_tool, NAMES), {"feature-spike"})
        write_tool = {"type": "tool_use", "name": "Write",
                      "input": {"file_path": "NOTES.md", "content": "See ~/.agents/skills/feature-spike/SKILL.md"}}
        self.assertEqual(loads.claude_loads(write_tool, NAMES), set())

    def test_explicit_mentions(self) -> None:
        self.assertTrue(loads.explicit("feature-spike", ["use $feature-spike for this"]))
        self.assertTrue(loads.explicit("feature-spike", ["/feature-spike the importer"]))
        self.assertFalse(loads.explicit("feature-spike", ["can you spike the importer"]))

    def test_codex_session_skips_the_skill_list_and_injected_messages(self) -> None:
        events = [
            {"type": "session_meta", "payload": {"cwd": "/tmp/elsewhere"}},
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": "<skills_instructions> feature-spike/SKILL.md </skills_instructions>"}
            ]}},
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": "# AGENTS.md instructions for /tmp"}]}},
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": "can we test whether the API can do this?"}]}},
            {"type": "response_item", "payload": {"type": "function_call", "arguments": json.dumps(
                {"cmd": "sed -n 1,40p /Users/me/.agents/skills/feature-spike/SKILL.md"})}},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rollout.jsonl"
            path.write_text("\n".join(json.dumps(event) for event in events) + "\n", encoding="utf-8")
            session = loads.codex_session(path, NAMES)
        self.assertEqual(session.cwd, "/tmp/elsewhere")
        self.assertEqual(session.requests, ["can we test whether the API can do this?"])
        self.assertEqual(session.loaded, {"feature-spike"})

    def test_claude_list_content_keeps_typed_text_and_skips_tool_results(self) -> None:
        events = [
            {"type": "user", "cwd": "/tmp/app", "message": {"content": [
                {"type": "tool_result", "content": "feature-spike/SKILL.md was read"},
                {"type": "text", "text": "Use /feature-spike for this proof of concept"},
            ]}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Skill", "input": {"skill": "patrick-skills:feature-spike"}},
            ]}},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "session.jsonl"
            path.write_text("\n".join(json.dumps(event) for event in events) + "\n", encoding="utf-8")
            session = loads.claude_session(path, NAMES)
        self.assertEqual(session.requests, ["Use /feature-spike for this proof of concept"])
        self.assertTrue(loads.explicit("feature-spike", session.requests))
        self.assertEqual(session.loaded, {"feature-spike"})

    def test_markdown_attachments_stay_and_runtime_tags_go(self) -> None:
        self.assertIsNone(loads.INJECTED.match("[Screen recording](clip.mp4) Please analyze this screen recording"))
        self.assertIsNotNone(loads.INJECTED.match("<hook_prompt hook_run_id=\"stop:3\">Rewrite it"))
        self.assertIsNotNone(loads.INJECTED.match("<system-reminder> The user named this session"))
        self.assertIsNotNone(loads.INJECTED.match("# AGENTS.md instructions for /tmp"))

    def write_log(self, events: list[dict[str, object]], name: str = "rollout.jsonl") -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / name
        path.write_text("\n".join(json.dumps(event) for event in events) + "\n", encoding="utf-8")
        return path

    @staticmethod
    def message(text: str, role: str = "user") -> dict[str, object]:
        content = [{"type": "input_text", "text": text}]
        return {"type": "response_item", "payload": {"type": "message", "role": role, "content": content}}

    def test_events_outside_the_window_are_ignored(self) -> None:
        def read(day: str, skill: str) -> dict[str, object]:
            command = json.dumps({"cmd": f"cat ~/.agents/skills/{skill}/SKILL.md"})
            return {"timestamp": f"{day}T00:00:00Z", "type": "response_item",
                    "payload": {"type": "function_call", "arguments": command}}

        window = (datetime(2026, 12, 1, tzinfo=UTC), datetime(2026, 12, 8, tzinfo=UTC))
        path = self.write_log([read("2026-11-30", "feature-spike"), read("2026-12-07", "feature-delivery"),
                               read("2026-12-08", "feature-spike")])
        session = loads.codex_session(path, NAMES, window)
        self.assertEqual((session.loaded, session.active), ({"feature-delivery"}, True))
        later = (datetime(2027, 1, 1, tzinfo=UTC), datetime(2027, 1, 8, tzinfo=UTC))
        self.assertFalse(loads.codex_session(path, NAMES, later).active)

    def test_the_list_count_covers_chats_that_started_in_the_window(self) -> None:
        window = (datetime(2026, 12, 1, tzinfo=UTC), datetime(2026, 12, 8, tzinfo=UTC))

        def chat(started: str, description: str) -> loads.Session:
            listing = f"<skills_instructions>\n- feature-spike: {description}(file: /x/SKILL.md)"
            start: dict[str, object] = {"type": "session_meta", "payload": {"id": started, "timestamp": started}}
            later = self.message("Hello") | {"timestamp": "2026-12-05T00:00:00Z"}
            path = self.write_log([start, self.message(listing, "developer"), later])
            return loads.codex_session(path, NAMES, window)

        found = [chat("2026-11-20T00:00:00Z", ""), chat("2026-12-02T00:00:00Z", "Build a spike. " * 10),
                 chat("2026-12-03T00:00:00Z", "Build a spi ")]
        installed = patch.multiple(loads, installed_skills=lambda: [], installed_plugins=lambda: [])
        with installed, patch.object(loads, "sessions", return_value=found):
            result = loads.report(window)
        self.assertEqual((result["listed"], result["described"], result["shortened"]), (2, 2, 1))

    def test_odd_lines_are_skipped(self) -> None:
        path = self.write_log([self.message("Prove the importer can work")])
        odd = ['[1, "message"]', '{"payload": "message"}', '{"message": "text", "type": "user"}', "{", ""]
        path.write_text("\n".join([*odd, path.read_text(encoding="utf-8")]), encoding="utf-8")
        self.assertEqual(len(loads.codex_session(path, NAMES).requests), 1)
        self.assertEqual(loads.claude_session(path, NAMES).requests, [])
        window = (datetime(2026, 12, 1, tzinfo=UTC), datetime(2026, 12, 8, tzinfo=UTC))
        for stamp in ("2026-12-02T00:00:00", "soon", 5):
            self.assertFalse(loads.recent({"timestamp": stamp}, window))

    def test_a_week_starts_at_local_midnight_across_a_clock_change(self) -> None:
        zone = os.environ.get("TZ")
        self.addCleanup(time.tzset)
        self.addCleanup(lambda: os.environ.pop("TZ") if zone is None else os.environ.update(TZ=zone))
        os.environ["TZ"] = "America/Los_Angeles"
        time.tzset()
        empty = {"sessions": Counter(), "described": 0, "listed": 0, "shortened": 0, "skills": [], "plugins": [],
                 "details": []}
        installed = patch.object(shutil, "which", return_value="/usr/bin/zstd")
        with installed, patch.object(loads, "report", return_value=empty) as report, redirect_stdout(io.StringIO()):
            loads.main(["--days", "7", "--until", "2026-11-02"])
        start = datetime(2026, 10, 26, 7, tzinfo=UTC)
        self.assertEqual(report.call_args.args[0], (start, datetime(2026, 11, 2, 8, tzinfo=UTC)))

    @unittest.skipUnless(shutil.which("zstd"), "needs zstd")
    def test_compressed_logs_are_read(self) -> None:
        path = self.write_log([self.message("Prove the importer can work")])
        subprocess.run(["zstd", "-q", str(path)], check=True)
        session = loads.codex_session(path.with_suffix(".jsonl.zst"), NAMES)
        self.assertEqual(session.requests, ["Prove the importer can work"])

    def test_a_skill_the_runtime_inserts_counts_as_named(self) -> None:
        inserted = "<skill>\n<name>patrick-skills:feature-spike</name>\n<path>/x/SKILL.md</path>\n</skill>"
        session = loads.codex_session(self.write_log([self.message(inserted)]), NAMES)
        self.assertEqual((session.loaded, session.named, session.requests), ({"feature-spike"}, {"feature-spike"}, []))

    def test_a_shell_loop_counts_the_skills_it_prints(self) -> None:
        call = {"cmd": 'for s in feature-spike other; do sed -n 1,40p "$HOME/.agents/skills/$s/SKILL.md"; done'}
        printed = "---\nname: feature-spike\ndescription: Build a spike.\n---"
        path = self.write_log([
            {"payload": {"type": "function_call", "call_id": "1", "arguments": json.dumps(call)}},
            {"payload": {"type": "function_call_output", "call_id": "1", "output": printed}},
            {"payload": {"type": "function_call", "call_id": "2", "arguments": '{"cmd": "rg name docs"}'}},
            {"payload": {"type": "function_call_output", "call_id": "2",
                         "output": "---\nname: feature-delivery\ndescription: Ship it.\n---"}},
        ])
        self.assertEqual(loads.codex_session(path, NAMES).loaded, {"feature-spike"})

    def test_attachment_lists_are_not_part_of_the_request(self) -> None:
        text = "# Files mentioned by the user:\n\n## a.png: /tmp/a.png\n\n## My request:\nMake it calmer"
        self.assertEqual(loads.typed_request(text), "Make it calmer")

    def test_authoring_means_a_checkout_that_supplies_skills(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            checkout = Path(directory) / "skills"
            (checkout / "scripts").mkdir(parents=True)
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            remote = "git@github.com:someone/collection.git"
            subprocess.run(["git", "-C", str(checkout), "remote", "add", "origin", remote], check=True)

            def authoring(cwd: str, repository: str = "") -> bool:
                session = loads.Session("codex", Path("x"), cwd=cwd, repository=repository)
                return loads.is_authoring(session, {"collection"})

            self.assertTrue(authoring(str(checkout / "scripts")))
            self.assertFalse(authoring(""))
            subprocess.run(["git", "-C", str(checkout), "remote", "remove", "origin"], check=True)
            local = loads.Session("codex", Path("x"), cwd=str(checkout / "scripts"))
            self.assertTrue(loads.is_authoring(local, {"skills"}))
            # The log's own record still answers after a worktree is gone.
            self.assertTrue(authoring("/gone", "collection"))
            self.assertFalse(authoring(str(checkout), "app"))


class InstalledSkillTests(unittest.TestCase):
    def test_links_are_followed_to_the_repository_they_come_from(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for repository, skill, header in (
                ("collection", "spike", "description: >-\n  Build a spike.\n  Skip shipping.\n"),
                ("team", "release", 'description: "Cut a release"\ndisable-model-invocation: true\n'),
            ):
                source = root / repository / "skills" / skill
                source.mkdir(parents=True)
                (source / "SKILL.md").write_text(f"---\nname: {skill}\n{header}---\nBody\n", encoding="utf-8")
                subprocess.run(["git", "init", "-q", str(root / repository)], check=True)
                remote = f"https://github.com/someone/{repository}.git"
                subprocess.run(["git", "-C", str(root / repository), "remote", "add", "origin", remote], check=True)
                (root / "installed").mkdir(exist_ok=True)
                (root / "installed" / skill).symlink_to(source)
            (root / "installed" / "broken").symlink_to(root / "missing")
            self.assertEqual(
                loads.installed_skills([root / "installed", root / "absent"]),
                [
                    loads.Skill("spike", "collection", "Build a spike. Skip shipping."),
                    loads.Skill("release", "team", "Cut a release", automatic=False),
                ],
            )


class PluginTests(unittest.TestCase):
    CACHE = "/u/.codex/plugins/cache"

    def session(self, *calls: dict[str, str], listing: str = "") -> loads.Session:
        content = [{"type": "input_text", "text": f"<skills_instructions>\n{listing}\n</skills_instructions>"}]
        events = [{"payload": {"type": "message", "role": "developer", "content": content}},
                  *({"payload": {"type": "custom_tool_call", "name": "exec", **call}} for call in calls)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rollout.jsonl"
            path.write_text("\n".join(json.dumps(event) for event in events) + "\n", encoding="utf-8")
            return loads.codex_session(path, NAMES)

    def test_reading_a_skill_or_calling_a_tool_is_use(self) -> None:
        read = f"cat {self.CACHE}/market/design/1.0.0/skills/draw/SKILL.md"
        self.assertEqual(self.session({"input": read}).plugin_skills, {("design@market", "draw")})
        script = 'await tools.mcp__codex_apps__tracker_save({}); await tools["mcp__design__open"]({})'
        self.assertEqual(self.session({"input": script}).tools, {"codex_apps__tracker_save", "design__open"})
        direct = {"namespace": "mcp__design", "name": "open", "input": ""}
        self.assertEqual(self.session(direct).tools, {"design__open"})

    def test_a_listing_or_a_mention_is_not_use(self) -> None:
        listing = (f"- `r0` = `{self.CACHE}/market`\n- `r1` = `{self.CACHE}/market/tracker/2.0/skills`\n"
                   "- design:draw: Draw (file: r0/design/1.0.0/skills/draw/SKILL.md)\n"
                   "- tracker:file: File (file: r1/file/SKILL.md)")
        search = {"input": "text(typeof tools.mcp__design__open, ALL_TOOLS.filter(t => t.name == 'mcp__design__open'))"}
        found = {"input": f"cat README.md; ls {self.CACHE}/market/design/1.0.0/skills/draw/SKILL.md"}
        session = self.session(search, found, listing=listing)
        self.assertEqual(session.plugins, {"design@market", "tracker@market"})
        self.assertEqual((session.plugin_skills, session.tools), (set(), set()))

    def test_counts_are_by_chat_and_leave_out_surveys(self) -> None:
        plugins = [loads.Plugin("design@market", "Design", 2, ("codex_apps__design_", "design__"), "2026-12-01"),
                   loads.Plugin("search@market", "Search", 0, ("design_search__",), "2026-12-01")]
        chat, child, survey, quiet = (loads.Session("codex", Path(name), identifier=name, active=True)
                                      for name in ("1", "2", "3", "4"))
        chat.plugin_skills = child.plugin_skills = {("design@market", "draw")}
        child.parent, child.tools = "1", {"codex_apps__design_open"}
        survey.plugin_skills = {("design@market", str(number)) for number in range(loads.SURVEY_SIZE)}
        chat.plugins = survey.plugins = {"design@market"}
        quiet.active, quiet.tools = False, {"design__open"}
        survey.tools = {"design_search__query"}
        design, search = loads.plugin_counts([chat, child, survey, quiet], plugins)
        self.assertEqual({key: design[key] for key in loads.PLUGIN_COLUMNS},
                         {"listed": 2, "used": 1, "by skill": 1, "by tool": 1})
        self.assertEqual(search["used"], 1)

    def test_installed_plugins_come_from_the_account_or_the_settings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cache, config = Path(directory) / "cache", Path(directory) / "config.toml"
            config.write_text('[plugins."design@market"]\nenabled = false\n', encoding="utf-8")
            manifest = {"interface": {"displayName": "Meetings (Beta)"}, "mcpServers": "./.mcp.json"}
            plugins: dict[str, dict[str, object]] = {
                "market/design": {".claude-plugin/plugin.json": {"mcpServers": {"Design Search": {}}}},
                "market/removed": {".codex-plugin/plugin.json": {}},
                "openai-bundled/browser": {".codex-plugin/plugin.json": {}},
                "openai-curated-remote/calls": {".codex-plugin/plugin.json": manifest, ".mcp.json": {"calls": {}},
                                                ".app.json": {"apps": {"call-log": {}}}},
            }
            for name, files in plugins.items():
                for file, data in files.items():
                    path = cache / name / "1.0.0" / file
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(json.dumps(data), encoding="utf-8")
            skill = cache / "market/design/1.0.0/skills/draw/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("---\nname: draw\n---\n", encoding="utf-8")
            found = [(plugin.identifier, plugin.name, plugin.skills, plugin.tools)
                     for plugin in loads.installed_plugins(cache, config)]
        self.assertEqual(found, [
            ("design@market", "Design", 1, ("design_search__",)),
            ("calls@openai-curated-remote", "Meetings (Beta)", 0,
             ("calls__", "codex_apps__call_log_", "codex_apps__meetings_")),
        ])


class PossibleMissTests(unittest.TestCase):
    SKILLS = [
        loads.Skill("preview-server", "a", "Start a dev server with a private preview link. Skip public deploys."),
        loads.Skill("release-notes", "a", "Write release notes for a tagged version."),
        loads.Skill("theme-colors", "b", "Change theme colors and dark mode tokens.", automatic=False),
    ]
    REQUEST = "can you start the dev server and send me a preview link"

    def misses(self, session: loads.Session) -> set[str]:
        return set(loads.possible_misses(session, self.SKILLS, loads.Matcher(self.SKILLS, session.requests)))

    def session(self, request: str = REQUEST) -> loads.Session:
        return loads.Session("codex", Path("x"), requests=[request])

    def test_a_request_close_to_a_description_is_a_candidate(self) -> None:
        self.assertEqual(self.misses(self.session()), {"preview-server"})
        self.assertEqual(self.misses(self.session("yes, do that next")), set())
        # Exclusions and skills that never load by themselves don't match.
        self.assertNotIn("public", loads.terms(loads.purpose(self.SKILLS[0])))
        self.assertEqual(self.misses(self.session("change the theme colors and dark mode tokens")), set())
        self.assertEqual(self.misses(self.session("use $theme-colors here")), {"theme-colors"})

    def test_sessions_that_had_no_reason_to_load_it_are_left_out(self) -> None:
        loaded, unavailable, automated = self.session(), self.session(), self.session()
        loaded.loaded = {"preview-server"}
        unavailable.offered = {"release-notes"}
        automated.typed = False
        for session in (loaded, unavailable, automated):
            self.assertEqual(self.misses(session), set())

    def test_a_subagent_load_counts_for_the_chat_that_started_it(self) -> None:
        chat, child, grandchild = self.session(), self.session(), self.session()
        chat.identifier, child.identifier, grandchild.identifier = "1", "2", "3"
        child.parent, grandchild.parent = "1", "2"
        grandchild.loaded = {"preview-server"}
        loads.share_loads([chat, child, grandchild])
        self.assertEqual(self.misses(chat), set())


if __name__ == "__main__":
    unittest.main()
