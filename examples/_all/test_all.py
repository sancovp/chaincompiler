"""The dogfood test: one domain goes through every package of the repository, end to end (DESIGN.md §19).

If any package's public face drifts, this goes red before a user meets it. The second test watches the run and holds the
example to its word: code of every package folder is executed by it, so a package no stage uses is refused by name.
"""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import run_all

REPO = Path(__file__).resolve().parents[2]


def packages() -> dict[str, set[str]]:
    """Every package folder, with the modules its build file ships."""
    out = {}
    for build in (REPO / "packages").glob("*/pyproject.toml"):
        listed = tomllib.loads(build.read_text(encoding="utf-8"))["tool"]["setuptools"].get("py-modules", [])
        out[build.parent.name] = {p.parent.name for p in (build.parent / "src").glob("*/__init__.py")} | set(listed)
    return out


def ran_in(call) -> set[str]:
    """The top-level modules a function was executed in while `call` ran; a module only imported is not among them."""
    seen: set[str] = set()

    def watch(frame, event, _arg):
        if event == "call" and frame.f_code.co_name != "<module>":
            seen.add(str(frame.f_globals.get("__name__", "")).split(".")[0])

    before = sys.getprofile()
    sys.setprofile(watch)
    try:
        call()
    finally:
        sys.setprofile(before)
    return seen


def test_all_runs_green():
    assert run_all.main() == 0


def test_the_run_executes_code_of_every_package_of_the_repository():
    run_all.main()                                  # what a first run imports is imported before the watched one
    seen = ran_in(run_all.main)
    folders = packages()
    assert len(folders) == len(run_all.PACKAGES) == 15
    assert [name for name, modules in folders.items() if not modules & seen] == []
    assert set(run_all.PACKAGES) <= seen            # and the list the example prints is what ran


def test_a_package_that_is_only_imported_is_not_taken_as_run():
    assert "tomllib" not in ran_in(lambda: __import__("tomllib")) and "tomllib" in ran_in(lambda: tomllib.loads("a = 1"))
