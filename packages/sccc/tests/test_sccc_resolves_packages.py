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


def test_the_users_own_skills_are_read_only_when_the_folder_leaves_a_step_unresolved(tmp_path, monkeypatch):
    skills = _folder_with_a_tree(tmp_path)
    own = tmp_path / "home-skills"
    for name in ("mine", "woom-look"):
        (own / name).mkdir(parents=True)
        (own / name / "SKILL.md").write_text(_PKG.format(name=name))
    read = []

    class Watched:
        def exists(self):
            return True

        def rglob(self, pattern):
            read.append(pattern)
            return own.rglob(pattern)

    import skillchain
    monkeypatch.setattr(skillchain, "SKILL_ROOTS", [Watched()])
    both = "[skill:woom-look] ⇒ [skill:woom-move] ⇒ |Done|"
    rows, missing = resolve_steps(both, skills_dir=str(skills))
    package("both", both, out_dir=str(tmp_path / "out"), skills_dir=str(skills))
    assert not missing and not read                                  # every step is the folder's: nothing else is read
    rows, missing = resolve_steps("[skill:woom-look] ⇒ [skill:mine] ⇒ |Done|", skills_dir=str(skills))
    assert not missing and read and Path(rows[1][4]).parent == own / "mine"
    assert Path(rows[0][4]).parent == skills / "woom-look"           # and the folder's own still comes first


def test_a_skill_the_folder_holds_only_in_a_tree_wins_over_the_users_own(tmp_path, monkeypatch):
    skills = _folder_with_a_tree(tmp_path)
    node = skills / "aaa-woom-tree" / ".claude" / "skills" / "0.3-summarize"
    node.mkdir()
    (node / "SKILL.md").write_text(_NODE.format(name="summarize"))
    own = tmp_path / "home-skills" / "summarize"
    own.mkdir(parents=True)
    (own / "SKILL.md").write_text(_PKG.format(name="summarize"))
    import skillchain
    monkeypatch.setattr(skillchain, "SKILL_ROOTS", [own.parent])
    rows, missing = resolve_steps("[skill:summarize] ⇒ [skill:woom-look] ⇒ |Done|", skills_dir=str(skills))
    assert not missing and Path(rows[0][4]).parent == node and Path(rows[1][4]).parent == skills / "woom-look"
