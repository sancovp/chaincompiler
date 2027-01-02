#!/usr/bin/env python3
"""The self-interpreter's lists, written out from the library (DESIGN.md §14): `data/si.json` of chainaios, and of each package beside it that
brings things of its own.

    python3 scripts/build_si_list.py            # writes them
    python3 scripts/build_si_list.py --check    # exits 1 where one is not what the library tells
"""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BESIDE = ("personacc", "archetype")


def lists() -> dict[Path, str]:
    from chaincompiler.answer import listed
    from chainaios.si import told
    out = {"chainaios": told()}
    for name in BESIDE:
        theirs = importlib.import_module(f"{name}.si")
        out[name] = listed(name, importlib.import_module(name).__version__, theirs.GROUPS, theirs.THINGS)
    return {ROOT / f"packages/{name}/src/{name}/data/si.json": json.dumps(said, indent=1, ensure_ascii=False) + "\n" for name, said in out.items()}


def main(argv: list[str]) -> int:
    if [a for a in argv if a != "--check"]:
        print("build_si_list.py takes --check and nothing else; nothing was written", file=sys.stderr)
        return 2
    made = lists()
    if "--check" in argv:
        stale = [file.relative_to(ROOT).as_posix() for file, text in made.items() if not file.is_file() or file.read_text(encoding="utf-8") != text]
        print(f"✗ {', '.join(stale)} is not what the library tells: run `python3 scripts/build_si_list.py`" if stale else "✓ the self-interpreter's lists are what the library tells")
        return 1 if stale else 0
    for file, text in made.items():
        file.write_text(text, encoding="utf-8")
    print(f"✓ wrote {len(made)} lists, {sum(len(json.loads(t)['things']) for t in made.values())} things")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
