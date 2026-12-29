"""Exchange tests: many trees + a master, built and validated."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from skilltree import SkillTree, TreeNode
from ccmarket import build_exchange, exchange_is_valid, load_exchange
from skilltree.materialize import node_skill_md


def _two_tree_exchange(tmp_path: Path) -> Path:
    # two member tree manifests
    cog = SkillTree(TreeNode("cognition", "sc", children=[TreeNode("reason", "cor")]))
    wri = SkillTree(TreeNode("writing", "sc", children=[TreeNode("draft", "cor")]))
    cog.save(tmp_path / "cognition.skilltree.json")
    wri.save(tmp_path / "writing.skilltree.json")
    manifest = {
        "name": "my-exchange", "master": "cc-master",
        "trees": [
            {"name": "cognition", "manifest": "cognition.skilltree.json"},
            {"name": "writing", "manifest": "writing.skilltree.json"},
        ],
    }
    mpath = tmp_path / "exchange.json"
    mpath.write_text(json.dumps(manifest))
    return mpath


def test_build_exchange_master_and_members(tmp_path: Path):
    mpath = _two_tree_exchange(tmp_path)
    ex = load_exchange(mpath)
    repo = tmp_path / "repo"
    master = build_exchange(ex, repo)
    assert master.is_file()
    assert exchange_is_valid(repo, ex)
    # master breadcrumbs into each member tree's root
    body = master.read_text()
    # portable by default: relative to the master's folder (the repo), no machine path
    assert "trees/cognition/.claude/skills/cognition/SKILL.md" in body
    assert "trees/writing/.claude/skills/writing/SKILL.md" in body
    assert str(tmp_path) not in body
    # each member tree is materialized + valid on its own
    assert node_skill_md(repo / "trees" / "cognition" / "reason", "reason").is_file()


@pytest.mark.parametrize("mark", ["!`id`", "@secret.txt", "```!"])
@pytest.mark.parametrize("name", ["p {} x", "{} x"])
@pytest.mark.parametrize("where", ["name", "master", "tree"])
def test_an_exchanges_file_carries_nothing_claude_code_would_act_on(tmp_path: Path, mark, name, where):
    """The file may be anybody's, and its names go into the master's page and head."""
    from ccmarket.cli import main
    mpath = _two_tree_exchange(tmp_path)
    told = json.loads(mpath.read_text())
    (told["trees"][0] if where == "tree" else told)["master" if where == "master" else "name"] = name.format(mark)
    mpath.write_text(json.dumps(told))
    said = CliRunner().invoke(main, ["exchange", "build", str(mpath), str(tmp_path / "repo")])
    assert said.exit_code == 1 and "nothing was written" in said.output and not (tmp_path / "repo").exists(), said.output


def test_dead_master_breadcrumb_caught(tmp_path: Path):
    from ccmarket import validate_exchange
    mpath = _two_tree_exchange(tmp_path)
    ex = load_exchange(mpath)
    repo = tmp_path / "repo"
    build_exchange(ex, repo)
    # nuke a member tree → master breadcrumb to it now dies
    import shutil
    shutil.rmtree(repo / "trees" / "writing")
    issues = [v for v in validate_exchange(repo, ex) if v.severity == "error"]
    assert issues


def test_the_command_exits_1_on_an_invalid_exchange_and_reads_a_yaml_manifest(tmp_path: Path):
    from click.testing import CliRunner
    from skilltree import SkillTree, TreeNode
    from ccmarket.cli import main
    tree = tmp_path / "t.skilltree.json"
    SkillTree(TreeNode("alpha", "sc", description="a", children=[TreeNode("leaf", "skill", description="l")])).save(tree)
    manifest = tmp_path / "ex.yaml"
    manifest.write_text("name: ex\nmaster: m\ntrees:\n  - name: alpha\n    manifest: t.skilltree.json\n")
    repo = tmp_path / "repo"
    run = CliRunner().invoke
    assert run(main, ["exchange", "build", str(manifest), str(repo)]).exit_code == 0
    assert run(main, ["exchange", "validate", str(manifest), str(repo)]).exit_code == 0
    master = next(repo.glob(".claude/skills/*/SKILL.md"))
    master.write_text(master.read_text().replace("alpha (tree)", "alpha (tree) gone").replace("trees/alpha", "trees/nope"))
    bad = run(main, ["exchange", "validate", str(manifest), str(repo)])
    assert bad.exit_code == 1 and "error" in bad.output


def test_an_exchange_of_trees_that_carry_coordinates_is_valid(tmp_path: Path):
    # every tree ChainCompiler makes is saved with its coordinates, and its root's folder is named with one
    mpath = _two_tree_exchange(tmp_path)
    from skilltree import materialize
    materialize(SkillTree.load(tmp_path / "cognition.skilltree.json"), tmp_path / "made", coords=True)
    (tmp_path / "cognition.skilltree.json").write_text((tmp_path / "made" / "skilltree.json").read_text())
    ex, repo = load_exchange(mpath), tmp_path / "repo"
    assert "trees/cognition/.claude/skills/0-cognition/SKILL.md" in build_exchange(ex, repo).read_text()
    assert exchange_is_valid(repo, ex)
