"""The navigator's tests: the walk, a skill read by its name, a tree as a tool server, and what the server offers."""
from __future__ import annotations

from pathlib import Path

from skilltree import SkillTree, TreeNode, materialize

import si
from si import build_tree_server, reachable, read_skill, tree_to_mcp


def _tree(tmp_path: Path, below=None) -> Path:
    out = tmp_path / "tree"
    materialize(SkillTree(TreeNode("root", "sc", children=below or [TreeNode("a", "ac")])), str(out))
    return out


def test_tree_to_mcp_writes_a_launcher(tmp_path: Path):
    launcher = tree_to_mcp(str(_tree(tmp_path)), "root", tmp_path / "serve_tree.py")
    text = launcher.read_text()
    assert launcher.is_file() and "build_tree_server" in text and "root" in text


def test_build_tree_server_serves_what_the_walk_finds(tmp_path: Path):
    out = _tree(tmp_path)
    assert build_tree_server(str(out), "root") is not None
    assert reachable(out, "root") == ["root", "a"] and read_skill(out, "a") is not None


def test_walk_reaches_grandchildren_of_a_portable_tree(tmp_path: Path, monkeypatch):
    # SkillTree ≥0.4.0 writes each breadcrumb relative to its node's folder; the walk must
    # resolve it there, not against the working directory. A one-level tree hides the
    # difference (a missing child still records its name), so this tree has two levels.
    from si import walk
    out = _tree(tmp_path, [TreeNode("a", "cor", children=[TreeNode("a1", "ac")])])
    monkeypatch.chdir(tmp_path)               # any working directory but the tree's own
    assert reachable(out, "root") == ["root", "a", "a1"]

    def errors(node):
        own = [node["name"]] if "error" in node else []
        return own + [e for child in node["children"] for e in errors(child)]

    assert errors(walk(out, "root")) == []


def test_read_skill_finds_a_skill_in_a_coordinate_tree(tmp_path: Path):
    # materialize(coords=True) names each folder `<coord>-<name>`; read_skill finds it by its name
    from skilltree import SkillTree, TreeNode, materialize
    out = tmp_path / "tree"
    materialize(SkillTree(TreeNode("root", "sc", children=[TreeNode("a", "ac")])), out, coords=True)
    assert read_skill(out, "a") is not None
    assert read_skill(out, "missing") is None



def test_its_server_moves_and_builds_nothing_and_no_part_of_it_runs_a_program():
    import asyncio
    from importlib.util import find_spec
    from si import server
    assert {t.name for t in asyncio.run(server.mcp.list_tools())} == {"si_walk", "si_reachable", "si_read_skill", "si_search", "si_aioses"}
    assert not hasattr(si, "interpret") and find_spec("si.build_server") is None and find_spec("si.interp") is None
    for file in Path(si.__file__).parent.glob("*.py"):
        said = file.read_text(encoding="utf-8")
        assert "exec(" not in said and "eval(" not in said, file.name


def test_the_navigator_lists_every_agent_made_here_from_the_record(tmp_path, monkeypatch):
    from chainaios import make_gba
    from si.server import si_aioses, si_reachable
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(tmp_path / "record.json"))
    assert si_aioses() == []
    g = make_gba("triage", tmp_path / "triage", atoms=["[Symptom] ⇒ [Repro] ⇒ |Localize|"])
    make_gba("writing", tmp_path / "writing", atoms=["[Draft] ⇒ [Cut] ⇒ |Said|"])
    rows = si_aioses()
    assert [r["name"] for r in rows] == ["triage", "writing"] and rows[0]["root"] == str(g.root)
    assert [r["name"] for r in si_aioses("writ")] == ["writing"]
    import shutil
    shutil.rmtree(tmp_path / "writing")
    assert [r["name"] for r in si_aioses()] == ["triage"]            # an agent whose folder is gone is not listed
    root = next((g.root / ".claude" / "skills").glob("0-*")).name
    assert len(si_reachable(rows[0]["root"], root)) > 1              # and the record's folder is enough to walk it
