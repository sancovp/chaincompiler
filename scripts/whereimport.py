"""whereimport.py — a pytest plugin that prints, at the end of a session, where each named package resolved from inside
it (DESIGN.md §18 · §19: every check run against an install must import that install, never a clone's source).

    WHEREIMPORT=rulecatcher,honeyc PYTHONPATH=scripts python3 -m pytest -p whereimport packages/rulecatcher/tests

prints one `[whereimport] <name> -> <file>` line per name, `NOT IMPORTABLE` and why for one the environment cannot import,
which also fails the session: an install that lacks a package is what this is run to find.
"""
from __future__ import annotations

import importlib
import os
import sys


def pytest_sessionfinish(session, exitstatus):
    for name in filter(None, map(str.strip, os.environ.get("WHEREIMPORT", "").split(","))):
        try:
            module = sys.modules.get(name) or importlib.import_module(name)
        except (Exception, SystemExit) as e:    # whatever its import does, every name after it is still reported
            print(f"\n[whereimport] {name} -> NOT IMPORTABLE: {type(e).__name__}: {e}", flush=True)
            session.exitstatus = session.exitstatus or 1
            continue
        print(f"\n[whereimport] {name} -> {getattr(module, '__file__', None)}", flush=True)
