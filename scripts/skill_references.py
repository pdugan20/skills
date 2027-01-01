"""Check literal paths in skill instructions without interpreting shell commands."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

BUNDLED = {"references", "scripts", "assets", "templates", "examples"}
LINK = re.compile(r"\]\((?![a-zA-Z]+:|/|#)([^)#\s]+)(?:#[^)]*)?\)")
# A path has to start a token. Don't match fragments of URLs, variables, globs or placeholders.
PATH = re.compile(
    r"""(?<![\w./~$@:>-])(?:(?:/[\w./-]+/)?skills/(?P<owner>[\w-]+)/|"""
    r"""(?P<base>\$SKILL_DIR/|\$\{(?:CLAUDE_SKILL_DIR|SKILL_DIR)\}/|<skill-directory>/)?)"""
    r"""(?P<path>(?:\.\.?/)*[\w.-]+(?:/[\w.-]+)+|(?:\.\.?/)+[\w.-]+|[\w-]+\.[\w-]+)"""
    r"""(?=$|[\s`'"),;:!?#\]])"""
)
CALL = re.compile(r"(?i:\b(load|invoke|use|run)\s+(?:the\s+)?)`([a-z][a-z0-9-]*)(?: [^`\n]*)?`")


def skill_mentions(text: str) -> set[str]:
    """Check named handoffs too, without treating ordinary commands like 'run make' as skills."""
    names = {name for verb, name in CALL.findall(text) if "-" in name or verb.lower() in {"load", "invoke"}}
    return names | set(re.findall(r"\b([a-z]+(?:-[a-z]+)+) skill\b", text))


def check_paths(root: Path, repo_dirs: set[str] | None = None) -> list[str]:
    errors = []
    root = root.resolve()
    for entry in sorted((root / "skills").glob("*/SKILL.md")):
        skill = entry.parent
        for page in sorted(skill.rglob("*.md")):
            if "evals" in page.relative_to(skill).parts:
                continue
            if not page.resolve().is_relative_to(root):
                errors.append(f"{page.relative_to(root)}: external instruction file")
                continue
            for number, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
                # Markdown destinations are page-relative. Commands in guides still run from the skill root.
                targets = [(page.parent, unquote(link)) for link in LINK.findall(line)]
                for match in PATH.finditer(LINK.sub("", line)):
                    path = match["path"].rstrip(".")
                    first = path.split("/")[0]
                    if match["owner"]:
                        targets.append((root / "skills" / match["owner"], path))
                    elif match["base"] or first in BUNDLED:
                        targets.append((skill, path))
                    elif first in (".", ".."):
                        targets.append((page.parent, path))
                    elif repo_dirs and first in repo_dirs and Path(path).suffix:
                        targets.append((root, path))
                for base, name in targets:
                    target = (base / name).resolve()
                    if not target.is_relative_to(root) or not target.is_file():
                        errors.append(f"{page.relative_to(root)}:{number}: missing file {name}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("repo_dirs", nargs="*")
    args = parser.parse_args()
    if not any((args.root / "skills").glob("*/SKILL.md")):
        parser.error("no skills found")
    errors = check_paths(args.root, set(args.repo_dirs))
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
