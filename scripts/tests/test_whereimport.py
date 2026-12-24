"""The import reporter (`scripts/whereimport.py`, DESIGN.md §19): one line for every package it is asked about, the missing
ones among them, and a session that fails when one is missing. Run from the repository root:
`python3 -m pytest scripts/tests`.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]


def session(tmp_path: Path, names: str) -> subprocess.CompletedProcess:
    (tmp_path / "test_one.py").write_text("def test_one():\n    pass\n")
    (tmp_path / "raises_at_import.py").write_text("raise RuntimeError('half an install')\n")
    (tmp_path / "exits_at_import.py").write_text("raise SystemExit(0)\n")
    env = dict(os.environ, WHEREIMPORT=names, PYTHONPATH=os.pathsep.join([str(SCRIPTS), str(tmp_path)]))
    return subprocess.run([sys.executable, "-m", "pytest", "-p", "whereimport", "-p", "no:cacheprovider", "-q", "test_one.py"],
                          cwd=tmp_path, env=env, capture_output=True, text=True)


def test_every_package_is_named_with_where_it_resolved(tmp_path):
    r = session(tmp_path, "json,email")
    assert r.returncode == 0 and "[whereimport] json -> " in r.stdout and "[whereimport] email -> " in r.stdout


def test_a_missing_package_is_reported_with_every_name_after_it_and_fails_the_session(tmp_path):
    r = session(tmp_path, "json, definitely_absent_pkg,raises_at_import,exits_at_import, email")
    assert "[whereimport] definitely_absent_pkg -> NOT IMPORTABLE: ModuleNotFoundError" in r.stdout
    assert "[whereimport] raises_at_import -> NOT IMPORTABLE: RuntimeError: half an install" in r.stdout
    assert "[whereimport] exits_at_import -> NOT IMPORTABLE: SystemExit" in r.stdout
    assert "[whereimport] email -> " in r.stdout and "email -> NOT" not in r.stdout and "1 passed" in r.stdout and "INTERNALERROR" not in r.stdout + r.stderr
    assert r.returncode == 1
