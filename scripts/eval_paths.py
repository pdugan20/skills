"""Map installed skill directories to their repository-only test data."""

from pathlib import Path


def eval_dir(skill_dir: Path) -> Path:
    """Resolve a sibling suite in this checkout, including temporary test repositories."""
    return skill_dir.parent.parent / "evals" / skill_dir.name


def eval_input(skill_dir: Path, path: Path) -> Path:
    """Keep existing manifest paths and recorded run digests stable after the move."""
    if path.parts[:1] == ("evals",):
        return eval_dir(skill_dir).joinpath(*path.parts[1:])
    return skill_dir / path
