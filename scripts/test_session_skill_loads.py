#!/usr/bin/env python3
"""Tests for counting skill loads in local session logs."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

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

    def test_events_before_the_window_are_ignored(self) -> None:
        events = [
            {"timestamp": "2020-01-01T00:00:00Z", "type": "response_item", "payload": {"type": "function_call",
             "arguments": json.dumps({"cmd": "cat ~/.agents/skills/feature-spike/SKILL.md"})}},
            {"timestamp": "2026-12-10T00:00:00Z", "type": "response_item", "payload": {"type": "function_call",
             "arguments": json.dumps({"cmd": "cat ~/.agents/skills/feature-delivery/SKILL.md"})}},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rollout.jsonl"
            path.write_text("\n".join(json.dumps(event) for event in events) + "\n", encoding="utf-8")
            session = loads.codex_session(path, NAMES, datetime(2026, 12, 1, tzinfo=UTC))
        self.assertEqual(session.loaded, {"feature-delivery"})

    def test_authoring_means_a_checkout_of_this_collection(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            checkout = Path(directory) / "skills"
            (checkout / "scripts").mkdir(parents=True)
            (checkout / "plugin.json").write_text('{\n  "name": "patrick-skills"\n}\n', encoding="utf-8")
            self.assertTrue(loads.is_authoring(str(checkout / "scripts")))
            self.assertFalse(loads.is_authoring(directory))
            self.assertFalse(loads.is_authoring(""))


if __name__ == "__main__":
    unittest.main()
