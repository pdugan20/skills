"""Exercise the same reference check on synthetic skills as on the collection."""

import tempfile
import unittest
from pathlib import Path

from skill_references import check_paths, skill_mentions


class ReferenceTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.skill = self.root / "skills/draw"
        self.skill.mkdir(parents=True)
        self.page = self.skill / "SKILL.md"
        self.page.write_text("Draw.")

    def test_commands_plain_text_and_links(self) -> None:
        self.page.write_text(
            'Run `python3 scripts/gone.py`.\n'
            'Read references/lost.md, then assets/sub/banner.svg.\n'
            '~~~sh\n"$PYTHON" "$SKILL_DIR/scripts/render.py"\n~~~\n'
            'See [more](../removed/SKILL.md#details).\n'
            'bash <skill-directory>/scripts/check\n'
            'Use ${CLAUDE_SKILL_DIR}/support/icon.png\n'
            'cat ./templates/card.txt\n'
        )
        errors = check_paths(self.root)
        self.assertEqual(len(errors), 8, errors)
        self.assertIn("skills/draw/SKILL.md:2", errors[1])
        self.assertIn("scripts/gone.py", errors[0])

    def test_resolve_from_skill_or_referring_page(self) -> None:
        (self.skill / "references").mkdir()
        (self.skill / "scripts").mkdir()
        (self.skill / "scripts/check.py").touch()
        (self.skill / "references/guide.md").write_text(
            "python scripts/check.py\npython ./scripts/check.py\nSee [check](../scripts/check.py) or [here](guide.md)."
        )
        self.assertEqual(check_paths(self.root), [])
        (self.skill / "scripts/check.py").unlink()
        self.assertEqual(len(check_paths(self.root)), 3)

    def test_skip_external_dynamic_and_example_inputs(self) -> None:
        self.page.write_text(
            "https://host/scripts/example.py /tmp/assets/output.png user/scripts/sample.sh "
            "scripts/<name>.py scripts/$tool.py references/*.md scripts/src/{file}.py "
            "$OUTPUT/results.json .github/workflows/generated.yml"
        )
        self.assertEqual(check_paths(self.root), [])

    def test_repository_paths_are_opt_in_and_never_executed(self) -> None:
        self.page.write_text("python tools/observer/main.py && touch marker\nRead ../../config/map.json")
        self.assertEqual(len(check_paths(self.root)), 1)
        self.assertEqual(len(check_paths(self.root, {'tools'})), 2)

    def test_checkout_prefix_and_broken_symlink(self) -> None:
        (self.skill / "scripts").mkdir()
        (self.skill / "scripts/tool.py").symlink_to("gone")
        self.page.write_text(
            "/checkout/skills/draw/scripts/tool.py skills/old/SKILL.md "
            "https://host/skills/other/SKILL.md"
        )
        self.assertEqual(len(check_paths(self.root)), 2)

    def test_calls_are_distinct_from_shell_commands(self) -> None:
        calls = skill_mentions(
            "Use `draw-card`. Load `paint`. Run `color-test review`. Run `python3 script.py`. "
            "Run `some-tool --help`. Use `build-tool deploy`. Run `my-cli`."
        )
        self.assertEqual(calls, {"draw-card", "paint", "color-test"})

    def test_directory_references(self) -> None:
        directory = self.skill / "assets/icons"
        directory.mkdir(parents=True)
        self.page.write_text("See [icons](assets/icons/). Run `ls assets/icons`.")
        self.assertEqual(check_paths(self.root), [])
        directory.rmdir()
        self.assertEqual(len(check_paths(self.root)), 2)

    def test_markdown_links_in_a_guide_are_not_shell_paths(self) -> None:
        examples = self.skill / "references/examples"
        examples.mkdir(parents=True)
        target = examples / "sample.md"
        target.touch()
        (examples.parent / "guide.md").write_text(
            '[example](examples/sample.md "Example")\n'
            '[examples/sample.md][guide]\n\n[guide]: examples/sample.md\n'
        )
        self.assertEqual(check_paths(self.root), [])
        target.unlink()
        self.assertEqual(len(check_paths(self.root)), 2)
