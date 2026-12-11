"""Write openapi.yaml from the application's routes. Output is sorted and stable."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.routes import ROUTES  # noqa: E402

lines = [
    "openapi: 3.1.0",
    "info:",
    "  title: Acme API",
    "  version: 1.4.0",
    "servers:",
    "  - url: https://api.acme.example",
    "paths:",
]
for path in sorted({route["path"] for route in ROUTES}):
    lines.append(f"  {path}:")
    for route in sorted((r for r in ROUTES if r["path"] == path), key=lambda r: r["method"]):
        lines += [
            f"    {route['method']}:",
            f"      summary: {route['summary']}",
            f"      tags: [{route['tag']}]",
            "      responses:",
            '        "200":',
            "          description: OK",
        ]
Path(__file__).resolve().parents[1].joinpath("openapi.yaml").write_text("\n".join(lines) + "\n")
