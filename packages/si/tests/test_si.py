"""SI tests: the dialect interpreter, the walk runtime, and tree→MCP."""
from __future__ import annotations

from pathlib import Path

from si import build_tree_server, interpret, reachable, read_skill, tree_to_mcp


def test_interpret_single_expression():
    assert interpret("2 + 3") == 5            # native Python op, not re-wrapped


def test_interpret_builds_and_walks_a_tree(tmp_path: Path):
    # a chain-dialect program: build a tree with injected primitives, walk it
    src = """
tree = SkillTree(TreeNode("root", "sc", children=[TreeNode("a", "ac"), TreeNode("b", "cor")]))
materialize(tree, OUT)
result = reachable(OUT, "root")
"""
    out = str(tmp_path / "tree")
    result = interpret(src, env={"OUT": out})
    assert result == ["root", "a", "b"]       # the execute arm followed the breadcrumbs


def test_interpret_constructs_a_language(tmp_path: Path):
    from corcc.notation import EINSTEIN
    src = """
result = construct_language("triage", ac_chain="[A] ⇒ [B] ⇒ |C|",
                            cor_persona=PERSONA, db=DB, skills_dir=SK, out_dir=OUT)
"""
    bundle = interpret(src, env={
        "PERSONA": EINSTEIN, "DB": str(tmp_path / "x.db"),
        "SK": str(tmp_path / "sk"), "OUT": str(tmp_path / "out"),
    })
    assert bundle.ac.exists() and bundle.cor.exists() and bundle.sc.exists()


def test_tree_to_mcp_writes_launcher(tmp_path: Path):
    src = 'materialize(SkillTree(TreeNode("root","sc",children=[TreeNode("a","ac")])), OUT)'
    out = str(tmp_path / "tree")
    interpret(src, env={"OUT": out})
    launcher = tree_to_mcp(out, "root", tmp_path / "serve_tree.py")
    assert launcher.is_file()
    text = launcher.read_text()
    assert "build_tree_server" in text and "root" in text


def test_build_tree_server_constructs(tmp_path: Path):
    src = 'materialize(SkillTree(TreeNode("root","sc",children=[TreeNode("a","ac")])), OUT)'
    out = str(tmp_path / "tree")
    interpret(src, env={"OUT": out})
    server = build_tree_server(out, "root")
    assert server is not None
    # the runtime the server wraps works
    assert reachable(out, "root") == ["root", "a"]
    assert read_skill(out, "a") is not None


def test_walk_reaches_grandchildren_of_a_portable_tree(tmp_path: Path, monkeypatch):
    # SkillTree ≥0.4.0 writes each breadcrumb relative to its node's folder; the walk must
    # resolve it there, not against the working directory. A one-level tree hides the
    # difference (a missing child still records its name), so this tree has two levels.
    from si import walk
    src = ('materialize(SkillTree(TreeNode("root","sc",children=['
           'TreeNode("a","cor",children=[TreeNode("a1","ac")])])), OUT)')
    out = tmp_path / "tree"
    interpret(src, env={"OUT": str(out)})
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



def test_the_navigator_and_the_build_tool_are_two_servers_with_no_tool_in_common():
    import asyncio
    from si import build_server, server
    names = lambda m: {t.name for t in asyncio.run(m.list_tools())}
    nav, build = names(server.mcp), names(build_server.mcp)
    assert nav == {"si_walk", "si_reachable", "si_read_skill", "si_search", "si_aioses"}
    assert build == {"si_interpret", "si_tree_to_mcp", "si_scaffold_repo"} and not nav & build
    assert build_server.si_interpret("1 + 1") == "2"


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
