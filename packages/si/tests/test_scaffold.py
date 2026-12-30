"""P5.1 tests: scaffold a federated node repo and validate it."""
from __future__ import annotations

import json
from pathlib import Path

from si import scaffold_repo, validate_node
from skilltree import SkillTree, TreeNode


def _tree() -> SkillTree:
    return SkillTree(TreeNode("cc-skill-tree", "sc", children=[
        TreeNode("reason", "cor", children=[TreeNode("simplify", "ac")]),
    ]))


def test_scaffold_stamps_a_chaincompiler_shaped_node(tmp_path: Path):
    repo = scaffold_repo("debug-node", _tree(), tmp_path, parent="chaincompiler")
    # the load-bearing shape: tree + registry + MCP launcher + README
    assert (repo / ".claude" / "skills" / "cc-skill-tree" / "SKILL.md").is_file()
    assert (repo / "skilltree.json").is_file()
    assert (repo / "registry.json").is_file()
    assert (repo / "serve_mcp.py").is_file()
    assert (repo / "README.md").is_file()
    assert validate_node(repo) == []


def test_registry_federates_under_parent(tmp_path: Path):
    repo = scaffold_repo("node-x", _tree(), tmp_path, parent="chaincompiler")
    reg = json.loads((repo / "registry.json").read_text())
    assert reg["parent"] == "chaincompiler"                    # joins under ours, by the name our registry states
    assert reg["entries"][0]["name"] == "cc-skill-tree"
    assert reg["entries"][0]["trust"] == "unverified"          # untrusted by default


def test_validate_node_catches_a_broken_node(tmp_path: Path):
    repo = scaffold_repo("node-y", _tree(), tmp_path)
    (repo / "serve_mcp.py").unlink()                            # remove the MCP launcher
    issues = [v for v in validate_node(repo) if v.severity == "error"]
    assert any("serve_mcp.py" in v.message for v in issues)


def test_a_stamped_instance_carries_chaincompiler_and_serves_its_tree_from_wherever_it_sits(tmp_path: Path):
    import shutil
    import subprocess
    import sys
    import si
    repo = scaffold_repo("inst", _tree(), tmp_path / "a")
    assert (repo / "requirements.txt").read_text() == f"chaincompiler-si=={si.__version__}\n"
    servers = json.loads((repo / ".mcp.json").read_text())["mcpServers"]
    assert list(servers) == ["self-interpreter"] and servers["self-interpreter"]["args"][-1] == "si-server"      # the navigator, by the release
    assert str(tmp_path) not in (repo / "serve_mcp.py").read_text()                # no place written into it
    moved = tmp_path / "elsewhere" / "inst"
    shutil.move(str(repo), str(moved))
    probe = ("import runpy, sys; from si import mcp_tree; real = mcp_tree.build_tree_server\n"
             "def seen(root_dir, root, **kw):\n"
             "    s = real(root_dir, root, **kw); print('SERVES', root_dir); raise SystemExit(0)\n"
             "mcp_tree.build_tree_server = seen\n"
             "runpy.run_path(sys.argv[1], run_name='__main__')\n")
    r = subprocess.run([sys.executable, "-c", probe, str(moved / "serve_mcp.py")], capture_output=True, text=True)
    assert r.returncode == 0 and f"SERVES {moved}" in r.stdout                     # it found its tree where it now is
    shutil.rmtree(moved / ".claude")
    r = subprocess.run([sys.executable, str(moved / "serve_mcp.py")], capture_output=True, text=True)
    assert r.returncode != 0 and "no skill tree here" in r.stderr                  # and fails with an error without it


def test_an_instance_is_registered_with_a_parent_registry_on_disk(tmp_path: Path):
    from ccmarket import flatten_federation, local_resolver, new_registry, validate_federation
    parent = tmp_path / "parent" / "registry.json"
    parent.parent.mkdir()
    parent.write_text(json.dumps(new_registry("home")))
    repo = scaffold_repo("child", _tree(), tmp_path, parent=str(parent))
    scaffold_repo("child", _tree(), tmp_path, parent=str(parent))                  # stamped again: registered once
    held = json.loads(parent.read_text())
    assert [(e["name"], e["kind"]) for e in held["entries"]] == [("child", "registry")]
    child = json.loads((repo / "registry.json").read_text())
    assert child["parent"] == "home"
    resolve = local_resolver({"child": child})
    assert validate_federation(held, resolve) == []
    assert [e["name"] for e in flatten_federation(held, resolve)] == ["cc-skill-tree"]


def test_the_command_stamps_from_an_agents_folder_and_writes_over_nothing(tmp_path: Path, capsys):
    from chainaios import make_gba
    from si.scaffold import main
    make_gba("house", tmp_path / "agent", atoms=["[Said] ⇒ |Begun|"], record=False)
    assert main(["mine", str(tmp_path / "agent"), "--out", str(tmp_path / "out")]) == 0
    assert validate_node(tmp_path / "out/mine") == []
    before = {p: p.read_bytes() for p in (tmp_path / "out").rglob("*") if p.is_file()}
    assert main(["mine", str(tmp_path / "agent"), "--out", str(tmp_path / "out")]) == 1 and "there already" in capsys.readouterr().err
    assert {p: p.read_bytes() for p in (tmp_path / "out").rglob("*") if p.is_file()} == before
    assert main(["other", str(tmp_path / "nowhere.json"), "--out", str(tmp_path / "out")]) == 1
    assert not (tmp_path / "out/other").exists()
