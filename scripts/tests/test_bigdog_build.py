"""bigdog's exported rule scope is the same bytes on every build of the same inputs (DESIGN.md §16)."""
from __future__ import annotations

import importlib.util
import json
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _build_module(tmp_path):
    """bigdog's build script, loaded from a copy of its folder, so a test build writes nothing into the tree."""
    folder = tmp_path / "skills" / "bigdog"
    folder.parent.mkdir(parents=True)
    shutil.copytree(REPO / "skills" / "bigdog", folder, ignore=shutil.ignore_patterns("*.db", "*.db-*"))
    (tmp_path / "scripts").mkdir()
    shutil.copy(REPO / "scripts" / "uvline.py", tmp_path / "scripts" / "uvline.py")   # the build reads the uv line's wording
    spec = importlib.util.spec_from_file_location("bigdog_build_under_test", folder / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, folder


def test_two_builds_export_the_same_bytes(tmp_path):
    mod, folder = _build_module(tmp_path)
    first = mod.seed_rulecatcher().read_bytes()
    second = mod.seed_rulecatcher().read_bytes()          # the first build's store is still on disk
    assert first == second
    assert first == (REPO / "skills" / "bigdog" / "bigdog.rulecatcher.json").read_bytes()


def test_the_export_carries_no_time(tmp_path):
    mod, _ = _build_module(tmp_path)
    data = json.loads(mod.seed_rulecatcher().read_text())
    assert data["decisions"] and all("created_at" not in d for d in data["decisions"])
    assert all(r["stats"].get("last_hit_at") is None for r in data["rules"] if isinstance(r.get("stats"), dict))
