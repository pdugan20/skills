#!/usr/bin/env python3
"""Tests for the skills.sh freshness check."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from email.message import Message
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.request import Request

import check_skills_sh


def headers(**values: str) -> Message:
    message = Message()
    for key, value in values.items():
        message[key.replace("_", "-")] = value
    return message


def collection_html(
    skills: list[str], groupings: list[tuple[str, str]] | None = None
) -> str:
    if groupings is None:
        groupings = check_skills_sh.configured_groupings()
    parts = [
        {
            "@type": "SoftwareApplication",
            "name": name,
            "url": f"https://www.skills.sh/pdugan20/skills/{name}",
        }
        for name in skills
    ]
    return f"""
        <html><head>
        <script type="application/ld+json">
        {{
          "@context": "https://schema.org",
          "@type": "CollectionPage",
          "name": "pdugan20/skills — Agent skills",
          "url": "https://www.skills.sh/pdugan20/skills",
          "hasPart": {__import__('json').dumps(parts)}
        }}
        </script>
        </head><body>
        {''.join(
            f'<section aria-labelledby="skill-group-{index}">'
            f'<h2 id="skill-group-{index}">{title}</h2>'
            f'<p>{description}</p></section>'
            for index, (title, description) in enumerate(groupings)
        )}
        </body></html>
    """


class CheckSkillsShTests(unittest.TestCase):
    @staticmethod
    def make_skills_root(root: Path, names: list[str]) -> Path:
        skills_root = root / "skills"
        for name in names:
            skill_dir = skills_root / name
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(f"# {name}\n", encoding="utf-8")
        return skills_root

    def test_retries_rate_limited_requests_after_server_delay(self) -> None:
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=None)
        response.read.return_value = b"current"
        error = HTTPError(
            "https://skills.sh/example",
            429,
            "Too Many Requests",
            headers(Retry_After="0"),
            None,
        )
        self.addCleanup(error.close)

        with (
            patch.object(check_skills_sh, "urlopen", side_effect=[error, response]) as opener,
            patch("check_skills_sh.time.sleep") as sleep,
        ):
            body = check_skills_sh.read_request(Request("https://skills.sh/example"))

        self.assertEqual(body, b"current")
        self.assertEqual(opener.call_count, 2)
        sleep.assert_called_once_with(0.0)

    def test_does_not_retry_non_transient_http_errors(self) -> None:
        error = HTTPError(
            "https://skills.sh/missing",
            404,
            "Not Found",
            headers(),
            None,
        )
        self.addCleanup(error.close)

        with (
            patch.object(check_skills_sh, "urlopen", side_effect=error) as opener,
            patch("check_skills_sh.time.sleep") as sleep,
            self.assertRaises(HTTPError),
        ):
            check_skills_sh.read_request(Request("https://skills.sh/missing"))

        self.assertEqual(opener.call_count, 1)
        sleep.assert_not_called()

    def test_caps_server_retry_delay(self) -> None:
        error = HTTPError(
            "https://skills.sh/example",
            429,
            "Too Many Requests",
            headers(Retry_After="600"),
            None,
        )
        self.addCleanup(error.close)

        self.assertEqual(check_skills_sh.retry_delay_seconds(error, 0), 60.0)

    def test_main_stops_after_persistent_rate_limit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skills_root = self.make_skills_root(Path(temporary_directory), ["one", "two"])
            error = HTTPError(
                "https://skills.sh/example",
                429,
                "Too Many Requests",
                headers(Retry_After="60"),
                None,
            )
            self.addCleanup(error.close)
            output = io.StringIO()
            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "check_skills_sh.py",
                        "--skills-root",
                        str(skills_root),
                        "--request-delay-seconds",
                        "0",
                        "--no-refresh-guidance",
                    ],
                ),
                patch.object(
                    check_skills_sh,
                    "fetch_catalog",
                    return_value=collection_html(["one", "two"]),
                ),
                patch.object(check_skills_sh, "fetch_snapshot", side_effect=error) as fetch,
                redirect_stdout(output),
            ):
                result = check_skills_sh.main()

        self.assertEqual(result, 1)
        self.assertEqual(fetch.call_count, 1)
        self.assertEqual(output.getvalue().count("rate limit persisted"), 1)

    def test_main_paces_separate_network_reads(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skills_root = self.make_skills_root(Path(temporary_directory), ["one", "two"])
            output = io.StringIO()
            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "check_skills_sh.py",
                        "--skills-root",
                        str(skills_root),
                        "--request-delay-seconds",
                        "3.25",
                    ],
                ),
                patch.object(
                    check_skills_sh,
                    "fetch_catalog",
                    return_value=collection_html(["one", "two"]),
                ),
                patch.object(
                    check_skills_sh,
                    "fetch_snapshot",
                    side_effect=lambda name: {"SKILL.md": f"# {name}\n"},
                ),
                patch("check_skills_sh.time.sleep") as sleep,
                redirect_stdout(output),
            ):
                result = check_skills_sh.main()

        self.assertEqual(result, 0)
        self.assertEqual(sleep.call_count, 2)
        sleep.assert_called_with(3.25)

    def test_extracts_collection_skill_names(self) -> None:
        html = collection_html(["feature-spike", "feature-delivery"])

        self.assertEqual(
            check_skills_sh.catalog_skills(html),
            {"feature-spike", "feature-delivery"},
        )

    def test_reports_missing_and_unexpected_skills(self) -> None:
        messages = check_skills_sh.compare(
            {"feature-spike", "feature-delivery"},
            {"feature-spike", "obsolete-skill"},
        )

        self.assertEqual(
            messages,
            [
                "missing from skills.sh: feature-delivery",
                "not present in this repository: obsolete-skill",
            ],
        )

    def test_binary_fixtures_are_left_out_of_snapshot_comparison(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            skills_root = Path(directory)
            skill = skills_root / "demo"
            (skill / "evals" / "fixtures").mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: demo\n---\n", encoding="utf-8")
            (skill / "evals" / "fixtures" / "clip.mp4").write_bytes(bytes([0, 159, 146, 150]))
            files = check_skills_sh.local_skill_files(skills_root)
            binary = check_skills_sh.binary_skill_files(skills_root)
        self.assertEqual(set(files["demo"]), {"SKILL.md"})
        self.assertEqual(binary["demo"], {"evals/fixtures/clip.mp4"})

    def test_tolerates_retired_listings_but_not_revived_skills(self) -> None:
        retired = {"old-skill": "removed in v1.0.0"}
        self.assertEqual(
            check_skills_sh.compare({"feature-spike"}, {"feature-spike", "old-skill"}, retired), []
        )
        self.assertEqual(
            check_skills_sh.retired_notices({"feature-spike", "old-skill"}, retired),
            ["old-skill (removed in v1.0.0)"],
        )
        self.assertEqual(
            check_skills_sh.compare({"feature-spike", "old-skill"}, {"feature-spike", "old-skill"}, retired),
            ["retired skills are back in this repository: old-skill"],
        )
        self.assertNotIn("production-hardening", check_skills_sh.local_skill_files(check_skills_sh.ROOT / "skills"))

    def test_extracts_visible_group_titles_and_descriptions(self) -> None:
        expected = [
            ("Interface Design", "Explore interface directions."),
            ("Documentation", "Maintain reference material."),
        ]
        html = collection_html(["feature-spike"], expected)

        self.assertEqual(check_skills_sh.catalog_groupings(html), expected)

    def test_reports_missing_visible_groupings(self) -> None:
        expected = [("Interface Design", "Explore interface directions.")]

        self.assertEqual(
            check_skills_sh.compare_groupings(expected, []),
            [
                "repository page groupings differ; expected "
                "Interface Design: Explore interface directions.; found none"
            ],
        )

    def test_reports_stale_snapshot_files(self) -> None:
        messages = check_skills_sh.compare_snapshot(
            "feature-spike",
            {"SKILL.md": "current", "agents/openai.yaml": "same"},
            {"SKILL.md": "old", "agents/openai.yaml": "same", "old.txt": "obsolete"},
        )

        self.assertEqual(
            messages,
            [
                "feature-spike snapshot is stale; outdated: SKILL.md; "
                "no longer published but still served: old.txt"
            ],
        )

    def run_snapshot_check(self, snapshot: dict[str, str]) -> tuple[int, str]:
        """Run the command against one published skill and a stored snapshot of it."""
        with tempfile.TemporaryDirectory() as directory:
            skills_root = self.make_skills_root(Path(directory), ["demo"])
            references = skills_root / "demo" / "references"
            references.mkdir()
            (references / "guide.md").write_text("current\n", encoding="utf-8")
            arguments = ["check_skills_sh.py", "--skills-root", str(skills_root), "--snapshots-only"]
            output = io.StringIO()
            with (
                patch.object(sys, "argv", arguments),
                patch.object(check_skills_sh, "fetch_snapshot", return_value=snapshot),
                redirect_stdout(output),
            ):
                return check_skills_sh.main(), output.getvalue()

    def test_command_fails_for_each_kind_of_stale_snapshot(self) -> None:
        current = {"SKILL.md": "# demo\n", "references/guide.md": "current\n"}
        self.assertEqual(self.run_snapshot_check(current)[0], 0)
        cases = {
            "outdated: SKILL.md": {**current, "SKILL.md": "# old\n"},
            "outdated: references/guide.md": {**current, "references/guide.md": "old\n"},
            "missing from skills.sh: references/guide.md": {"SKILL.md": "# demo\n"},
            "no longer published but still served: evals/evals.json": {**current, "evals/evals.json": "{}"},
        }
        for problem, snapshot in cases.items():
            with self.subTest(problem=problem):
                status, output = self.run_snapshot_check(snapshot)
                self.assertEqual(status, 1)
                self.assertIn(f"demo snapshot is stale; {problem}\n", output)

    def test_unstored_file_may_be_absent_but_not_outdated(self) -> None:
        unstored = {("demo", "assets/icon.svg"): "not stored"}
        expected = {"SKILL.md": "current", "assets/icon.svg": "<svg/>", "assets/logo.svg": "<svg/>"}
        without_icon = {"SKILL.md": "current", "assets/logo.svg": "<svg/>"}

        self.assertEqual(
            check_skills_sh.compare_snapshot("demo", expected, without_icon, unstored), []
        )
        self.assertEqual(
            check_skills_sh.unstored_notices("demo", expected, without_icon, unstored),
            ["demo/assets/icon.svg (not stored)"],
        )
        for snapshot, problem in (
            ({**expected, "assets/icon.svg": "<old/>"}, "outdated: assets/icon.svg"),
            ({"SKILL.md": "current"}, "missing from skills.sh: assets/logo.svg"),
            ({**without_icon, "SKILL.md": "old"}, "outdated: SKILL.md"),
        ):
            with self.subTest(problem=problem):
                self.assertEqual(
                    check_skills_sh.compare_snapshot("demo", expected, snapshot, unstored),
                    [f"demo snapshot is stale; {problem}"],
                )
        self.assertEqual(
            check_skills_sh.compare_snapshot("other", expected, without_icon, unstored),
            ["other snapshot is stale; missing from skills.sh: assets/icon.svg"],
        )

    def test_rejects_listed_files_without_text(self) -> None:
        for entry in ({"path": "assets/icon.svg", "contents": None}, {"contents": "text"}, "icon.svg"):
            payload = json.dumps({"files": [{"path": "SKILL.md", "contents": "current"}, entry]})
            with (
                self.subTest(entry=entry),
                patch.object(check_skills_sh, "read_request", return_value=payload.encode()),
                self.assertRaisesRegex(ValueError, "without a path or text"),
            ):
                check_skills_sh.fetch_snapshot("demo")

    def test_unstored_files_are_published(self) -> None:
        for skill_name, path in check_skills_sh.UNSTORED_FILES:
            with self.subTest(skill=skill_name, path=path):
                self.assertTrue((check_skills_sh.ROOT / "skills" / skill_name / path).is_file())

    def test_rejects_pages_without_collection_json_ld(self) -> None:
        with self.assertRaisesRegex(ValueError, "CollectionPage JSON-LD was not found"):
            check_skills_sh.catalog_skills("<html></html>")


if __name__ == "__main__":
    unittest.main()
