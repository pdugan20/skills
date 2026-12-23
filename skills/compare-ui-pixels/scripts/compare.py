"""Compare static browser PNG files by decoded RGBA bytes. Requires Pillow."""

import argparse
import json
import sys
import warnings
from pathlib import Path

from PIL import Image, ImageChops

warnings.simplefilter("error", Image.DecompressionBombWarning)


def load(path):
    with Image.open(path, formats=["PNG"]) as img:
        if getattr(img, "n_frames", 1) != 1:
            raise ValueError(f"Animated image: {path}")
        with path.open("rb") as stream:
            if stream.read(25)[24] != 8:
                raise ValueError(f"Expected an 8-bit PNG: {path}")
        color = tuple(img.info.get(k) for k in ("icc_profile", "gamma", "srgb", "chromaticity"))
        return img.convert("RGBA"), color


def compare(old, new, label, out):
    left, lc = load(old)
    right, rc = load(new)
    if left.size != right.size:
        raise ValueError(f"Size mismatch {left.size} vs {right.size}")
    if lc != rc:
        raise ValueError("Different color metadata. Recapture with the same browser settings.")
    delta = ImageChops.difference(left, right)
    mask, *rest = delta.split()
    for channel in rest:
        mask = ImageChops.lighter(mask, channel)
    count = left.width * left.height - mask.histogram()[0]
    result = dict(
        name=label, size=left.size, changed=count, bounds=mask.getbbox(), status="changed" if count else "identical"
    )
    if count and out:
        path = out / label
        path.parent.mkdir(parents=True, exist_ok=True)
        mask.point([0] + [255] * 255).save(path, format="PNG")
        result["mask"] = str(path)
    return result


def names(root):
    base = root.resolve(strict=True)
    pending = [base]
    files = set()
    while pending:
        for path in pending.pop().iterdir():
            if path.is_symlink():
                raise ValueError("Supply screenshot directories without symbolic links")
            name = path.resolve(strict=True).relative_to(base)
            if path.is_dir():
                pending.append(path)
            elif path.suffix.lower() == ".png":
                if not path.is_file():
                    raise ValueError(f"Expected a regular PNG file: {name}")
                files.add(name)
    return files


def pairs(before, after):
    if before.is_symlink() or after.is_symlink():
        raise ValueError("Supply original files or directories without symbolic links")
    if before.is_file() and after.is_file():
        yield before.name, before, after
    elif before.is_dir() and after.is_dir():
        left, right = names(before), names(after)
        keys = left | right
        if not keys:
            raise ValueError("No PNG files found")
        for name in sorted(keys):
            yield str(name), before / name if name in left else None, after / name if name in right else None
    else:
        raise ValueError("Supply two PNG files or two screenshot directories")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--masks", type=Path, help="New directory outside both inputs")
    args = parser.parse_args()
    results = []
    try:
        if args.masks:
            if any(root.resolve() in args.masks.resolve().parents for root in (args.before, args.after)):
                raise ValueError("Keep mask output outside screenshot directories")
            args.masks.mkdir(parents=True, exist_ok=False)
        for name, old, new in pairs(args.before, args.after):
            try:
                if old is None or new is None:
                    raise ValueError("Missing before image" if old is None else "Missing after image")
                if old.samefile(new):
                    raise ValueError("Same input on both sides")
                results.append(compare(old, new, name, args.masks))
            except Exception as exc:
                results.append(dict(name=name, status="invalid", error=str(exc)))
    except Exception as exc:
        results.append(dict(status="invalid", error=str(exc)))
    code = max({"identical": 0, "changed": 1, "invalid": 2}[r["status"]] for r in results)
    print(json.dumps({"status": ["identical", "changed", "invalid"][code], "pairs": results}, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
