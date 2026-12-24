"""The self-interpreter's search door never crashes on what a query holds: one with no word in it finds nothing, and
an operator word (`NOT`, `AND`) is read as a word. And the server's version is the release, never its `fastmcp`'s.

A query with no word crashes glyphsteer's index (the public repository's bug sweeps, pull requests #1 and #2), and both
crash SkillTree's search behind this door; the door sends SkillTree the query's words alone.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from si import __version__
from si.server import mcp, si_search


def test_the_server_states_the_release_as_its_version():
    # with none of its own, the server answered `initialize` with fastmcp's version, so every fastmcp release changed
    # the answer the plugin stores for it (v0.3.5's install from PyPI, under fastmcp 4.1.8)
    assert mcp.version == __version__


def _tree(root: Path) -> Path:
    skill = root / "triage" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nname: triage\ndescription: triage some text\n---\nbody text\n", encoding="utf-8")
    return root


def test_si_search_answers_a_query_with_no_word_with_nothing(tmp_path):
    root = _tree(tmp_path)
    for query in ('"', '?"!', '""', "   "):
        assert si_search(str(root), query) == []
    assert [h["name"] for h in si_search(str(root), "triage")] == ["triage"]


def test_si_search_reads_operator_words_as_words(tmp_path):
    root = _tree(tmp_path)
    assert si_search(str(root), "NOT") == []                   # FTS5's NOT, unquoted, was a syntax error
    for query in ("triage AND", "Triage OR NOT", "NEAR triage", "triage*"):
        assert [h["name"] for h in si_search(str(root), query)] == ["triage"], query


def _skill(root, folder: str, body: str):
    at = root / ".claude" / "skills" / folder
    at.mkdir(parents=True)
    (at / "SKILL.md").write_text(f"---\nname: {folder}\ndescription: d\n---\n\n{body}\n")


def test_only_a_trees_coordinate_is_left_off_a_skills_name(tmp_path):
    from si import read_skill
    _skill(tmp_path, "2024-review", "the year's")
    assert read_skill(tmp_path, "review") is None and read_skill(tmp_path, "2024-review") == "the year's"
    _skill(tmp_path, "0.1-review", "the tree's")
    assert read_skill(tmp_path, "review") == "the tree's"
    _skill(tmp_path / "zz", "review", "its own")               # a folder of exactly that name is found first
    assert read_skill(tmp_path, "review") == "its own"


def test_a_coordinate_tree_is_walked_from_its_roots_name(tmp_path):
    from skilltree import SkillTree, TreeNode, materialize
    from si import reachable, walk
    materialize(SkillTree(TreeNode("root", "sc", children=[TreeNode("leaf", "ac")])), tmp_path, coords=True)
    for name in ("root", "0-root"):
        assert "error" not in walk(tmp_path, name) and reachable(tmp_path, name) == ["0-root", "0.1-leaf"]
    assert walk(tmp_path, "absent")["error"] == "missing"


@pytest.mark.parametrize("parent", ["github:sancovp/x", "https://github.com/sancovp/x", "../gone/registry.json", "registry.json"])
def test_an_instance_is_never_stamped_with_a_parent_no_marketplace_would_admit_it_under(tmp_path, parent, monkeypatch):
    monkeypatch.chdir(tmp_path)                                # a file is looked for from where the caller stands
    from skilltree import SkillTree, TreeNode
    from si import scaffold_repo
    with pytest.raises(ValueError, match="neither a registry's file nor a registry's name"):
        scaffold_repo("inst", SkillTree(TreeNode("root", "sc")), tmp_path, parent=parent)
    assert not (tmp_path / "inst").exists()
