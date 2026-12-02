"""The doors the repository's scripts call (DESIGN.md §7 · §17): a tree built from source folders, and a GBA written
again from its own manifest."""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from skilltree import Skill

from chainaios import build_tree, check_gba, make_gba, rebuild_gba


def test_build_tree_roots_the_source_folders_and_keeps_them_relative(tmp_path: Path, monkeypatch):
    for n in ("one", "two"):
        Skill.new(n, f"the {n} skill: plainly", f"{n} body").write(tmp_path / "src" / n)
    monkeypatch.chdir(tmp_path)
    r = build_tree("root", "two skills", [("one", "src/one"), ("two", "src/two")], tmp_path / "out")
    assert r["children"] == ["one", "two"]
    tree = json.loads((tmp_path / "out" / "skilltree.json").read_text())["skilltree"]
    assert [(c["name"], c["coord"], c["skill_src"]) for c in tree["children"]] == [("one", "0.1", "src/one"),
                                                                                ("two", "0.2", "src/two")]
    assert Skill.read(tmp_path / "out" / "one" / ".claude" / "skills" / "0.1-one").description == "[0.1] the one skill: plainly"
    (tmp_path / "src" / "bad").mkdir()
    with pytest.raises(ValueError, match="holds no SKILL.md"):
        build_tree("root", "x", [("bad", "src/bad")], tmp_path / "out2")


def test_rebuild_gba_writes_the_agent_again_from_its_own_manifest(tmp_path: Path):
    g = make_gba("triage", tmp_path / "agents" / "triage", atoms=["[Symptom] ⇒ [Repro] ⇒ |Localize|"])
    before = {p: p.read_bytes() for p in g.root.rglob("*") if p.is_file() and p.name != ".index.db"}
    viol, n, _ = rebuild_gba(g.root)
    assert viol == 0 and n > 0
    after = {p: p.read_bytes() for p in g.root.rglob("*") if p.is_file() and p.name != ".index.db"}
    assert after == before and check_gba(g.root)["closed"]
