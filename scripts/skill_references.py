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
CALL = re.compile(r"(?i:\b(load|invoke|use|run)\s+(?:the\s+)?)`([a-z][a-z0-9-]*)(?: ([^`\n]*))?`")


def skill_mentions(text: str) -> set[str]:
    """Check named handoffs too, without treating ordinary commands like 'run make' as skills."""
    names = set()
    for verb, name, args in CALL.findall(text):
        if verb.lower() in {"load", "invoke"}:
            names.add(name)
        elif "-" in name and (args in {"review", "performance"} or (verb.lower() == "use" and not args)):
            # Bare handoffs and the motion skill's named modes. Other commands may name executables.
            names.add(name)
    return names | set(re.findall(r"\b([a-z]+(?:-[a-z]+)+) skill\b", text))


def check_paths(
    root: Path, repo_dirs: set[str] | None = None, *, available: set[str] | None = None
) -> list[str]:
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
            text = page.read_text(encoding="utf-8")
            if available is not None:
                for missing in sorted(skill_mentions(text) - available):
                    errors.append(f"{page.relative_to(root)}: unknown skill {missing}")
            for number, line in enumerate(text.splitlines(), 1):
                # Markdown destinations are page-relative. Commands in guides still run from the skill root.
                targets = [(page.parent, unquote(link)) for link in LINK.findall(line)]
                for match in PATH.finditer(LINK.sub("", line)):
                    path = match["path"].rstrip(".")
                    # ./scripts/tool and scripts/tool are the same command, even in a nested guide.
                    first = str(Path(path)).split("/")[0]
                    if match["owner"]:
                        targets.append((root / "skills" / match["owner"], path))
                    elif match["base"] or first in BUNDLED:
                        targets.append((skill, path))
                    elif repo_dirs and first in repo_dirs and Path(path).suffix:
                        targets.append((root, path))
                    elif path.startswith(("./", "../")):
                        targets.append((page.parent, path))
                for base, name in targets:
                    target = (base / name).resolve()
                    if not target.is_relative_to(root) or not target.exists():
                        errors.append(f"{page.relative_to(root)}:{number}: missing path {name}")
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
