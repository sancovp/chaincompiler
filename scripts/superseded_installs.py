#!/usr/bin/env python3
"""superseded_installs.py — the editable installs a ChainCompiler checkout no longer builds (DESIGN.md §18).

A package renamed for PyPI (`accc` → `chaincompiler-accc`) leaves the old distribution installed beside the new one,
its path file still naming where it was installed from, so Python can import the old name's copy first. This names
every distribution installed in the running environment that is editable, whose source folder is a `packages/<folder>`
of a ChainCompiler checkout (a folder holding `install.sh` and `packages/chainaios/`) — this one or any other on the
machine — and whose name that checkout's packages no longer carry, each package's name read from its build file's
`[project] name`: the folder gone, or its build file naming it otherwise. A checkout one of whose package folders has
no name that can be read names nothing, and an install of anything that is no ChainCompiler checkout's package is never
named. `install.sh` removes what it prints.

    python3 superseded_installs.py          one distribution name a line
"""
from __future__ import annotations

import json
import re
import sys
import tomllib
from importlib.metadata import distributions
from pathlib import Path
from urllib.parse import unquote, urlparse

def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _checkout(source: Path) -> Path | None:
    """The ChainCompiler checkout a `packages/<folder>` source belongs to, or None."""
    if source.parent.name != "packages":
        return None
    root = source.parent.parent
    return root if (root / "install.sh").is_file() and (root / "packages" / "chainaios").is_dir() else None


def built_names(checkout: Path) -> set[str] | None:
    """The distribution names a checkout's packages carry now, each its build file's `[project] name`, parsed as TOML;
    None when a package folder's name cannot be read that way (no `pyproject.toml`, one that does not parse, or one
    with no `[project] name`), since a checkout read in part says nothing of what it no longer builds."""
    out = set()
    for folder in (checkout / "packages").iterdir():
        if not folder.is_dir() or folder.name.startswith("."):   # a cache or a tool's own folder, no package
            continue
        build = folder / "pyproject.toml"
        try:
            name = tomllib.loads(build.read_text(encoding="utf-8"))["project"]["name"]
        except (OSError, tomllib.TOMLDecodeError, KeyError, TypeError):
            return None
        out.add(_norm(name))
    return out


def superseded(dists=None) -> list[str]:
    found, built = set(), {}
    for d in dists if dists is not None else distributions():
        raw = d.read_text("direct_url.json")
        if not raw:
            continue
        try:
            info = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(info, dict):                       # pip and uv write an object; anything else names nothing
            continue
        if not (info.get("dir_info") or {}).get("editable") or not str(info.get("url", "")).startswith("file:"):
            continue
        source = Path(unquote(urlparse(info["url"]).path))
        checkout = _checkout(source)
        if checkout is None:
            continue
        key = str(checkout.resolve())
        if key not in built:
            built[key] = built_names(checkout)
        if built[key] is None:                                # a checkout whose names cannot all be read: name nothing
            continue
        name = d.metadata["Name"]
        if name and _norm(name) not in built[key]:
            found.add(name)
    return sorted(found)


if __name__ == "__main__":
    for n in superseded():
        print(n)
    sys.exit(0)
