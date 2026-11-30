"""A step resolves to its package, never to an organizing tree's copy of it (DESIGN.md §5)."""
from __future__ import annotations

import json
from pathlib import Path

from sccc import package, resolve_steps

_PKG = "---\nname: {name}\ndescription: the package itself\n---\n\nThe real body of {name}.\n"
_NODE = "---\nname: {name}\ndescription: attend (woom)\n---\n\nA tree's copy of {name}.\n"


def _folder_with_a_tree(tmp_path: Path) -> Path:
    """A skills folder as a roll-up leaves it: two packages, and beside them the organizing tree, whose nodes carry
    the packages' own names. The tree's folder sorts before both packages, so a walk of the whole folder meets the
    copies first."""
    skills = tmp_path / "skills"
    for name in ("woom-look", "woom-move"):
        (skills / name).mkdir(parents=True)
        (skills / name / "SKILL.md").write_text(_PKG.format(name=name))
    tree = skills / "aaa-woom-tree"
    for coord, name in (("0.1", "woom-look"), ("0.2", "woom-move")):
        node = tree / ".claude" / "skills" / f"{coord}-{name}"
        node.mkdir(parents=True)
        (node / "SKILL.md").write_text(_NODE.format(name=name))
    (tree / "skilltree.json").write_text(json.dumps({"skilltree": {"name": "woom"}}))
    return skills


def test_a_step_resolves_to_the_package_not_the_trees_copy(tmp_path):
    skills = _folder_with_a_tree(tmp_path)
    rows, missing = resolve_steps("[ac:woom-look] ⇒ [ac:woom-move] ⇒ |Done|", skills_dir=str(skills))
    assert missing == []
    assert [Path(r[4]) for r in rows] == [skills / "woom-look" / "SKILL.md", skills / "woom-move" / "SKILL.md"]


def test_a_rollup_minted_into_a_folder_holding_its_tree_describes_the_packages(tmp_path):
    skills = _folder_with_a_tree(tmp_path)
    out = package("woom", "[ac:woom-look] ⇒ [ac:woom-move] ⇒ |Done|", out_dir=str(tmp_path / "out"),
                  skills_dir=str(skills))
    body = out.read_text()
    assert "the package itself" in body or "The real body of woom-look." in body
    assert "attend (woom)" not in body and "A tree's copy" not in body


def test_a_folder_that_is_itself_a_trees_root_still_gives_its_nodes(tmp_path):
    root = tmp_path / "tree"
    node = root / ".claude" / "skills" / "0-solo"
    node.mkdir(parents=True)
    (node / "SKILL.md").write_text(_PKG.format(name="solo"))
    (root / "skilltree.json").write_text(json.dumps({"skilltree": {"name": "solo"}}))
    rows, missing = resolve_steps("[skill:solo] ⇒ |Done|", skills_dir=str(root))
    assert missing == [] and Path(rows[0][4]) == node / "SKILL.md"
