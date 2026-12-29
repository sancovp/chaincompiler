#!/usr/bin/env python3
"""The README of the repository, made from its two homes (DESIGN.md §17): `REFERENCE.md`, whole, its `## Changelog` section filled with
every entry of `CHANGELOG.md`.

    python3 scripts/build_readme.py            # writes README.md
    python3 scripts/build_readme.py --check    # exits 1 where README.md is not what they make
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POINTS = "## Changelog\n\nWhat each release changed: [CHANGELOG.md](CHANGELOG.md).\n"
HEAD = "# Changelog\n"


def readme(root: Path = ROOT) -> str:
    reference, changelog = ((root / name).read_text(encoding="utf-8") for name in ("REFERENCE.md", "CHANGELOG.md"))
    if reference.count(POINTS) != 1 or not changelog.startswith(HEAD):
        raise SystemExit("REFERENCE.md has to hold, once, the section `## Changelog` with its one line, and CHANGELOG.md has to begin with "
                         "`# Changelog`")
    return reference.replace(POINTS, "## Changelog\n" + changelog[len(HEAD):])


def main(argv: list[str]) -> int:
    unknown = [arg for arg in argv if arg != "--check"]
    if unknown:
        print(f"build_readme.py takes --check and nothing else, not {' '.join(unknown)}; nothing was written", file=sys.stderr)
        return 2
    made, file = readme(), ROOT / "README.md"
    if "--check" in argv:
        if not file.is_file() or file.read_text(encoding="utf-8") != made:
            print("✗ README.md is not what REFERENCE.md and CHANGELOG.md make: change those two, then run `python3 scripts/build_readme.py`")
            return 1
        print("✓ README.md is what REFERENCE.md and CHANGELOG.md make")
        return 0
    file.write_text(made, encoding="utf-8")
    print("✓ wrote README.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
