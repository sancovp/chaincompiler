"""The mode section of an agent's text names the other personas the agent carries (DESIGN.md §6): a root its branch lords, a lord those
below it, a COG its three seats, each with the page that is read to become it."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from corcc import Move, PersonaSpec
from prompt_engineering.persona_syntax import MODE_INSTRUCTION

from chainaios import construct_into, make_cog, make_gba, rebuild_gba
from chainaios.gba import by_hand, load_gba

AC = ["[Symptom] ⇒ |Localize|"]


def lord(name: str) -> PersonaSpec:
    return PersonaSpec(name=name, blurb=f"{name} looks after its part", moves=[Move("look", ("Look at it.",)), Move("say", ("Say it.",))])


def carried(page: Path) -> list[str]:
    """The other personas a page names, each held to its page: the page is there, and is that persona's."""
    text = page.read_text(encoding="utf-8")
    assert MODE_INSTRUCTION in text
    told = re.search(re.escape(MODE_INSTRUCTION) + r" The other personas you carry: (.*)\.$", text, re.M)
    out = []
    for name, at in re.findall(r"([^,(]+) \(`([^`]+)`\)", told[1]) if told else []:
        assert f"# {name.strip()}\n" in (page.parent / at).read_text(encoding="utf-8")
        out.append(name.strip())
    return out


def test_a_root_names_its_lords_and_an_agent_without_any_names_nobody(tmp_path):
    g = make_gba("care", tmp_path / "care", atoms=AC)
    assert carried(g.claude_md) == []
    was = g.claude_md.read_text()
    construct_into(g, "plain", AC)
    assert g.claude_md.read_text() == was, "a part that took no persona of its own is the root's"
    construct_into(g, "roots", AC, persona=lord("RootKeeper"))
    construct_into(g, "leaves", AC, persona=lord("LeafKeeper"))
    assert sorted(carried(g.claude_md)) == ["LeafKeeper", "RootKeeper"]
    rebuild_gba(g.root)
    assert sorted(carried(g.claude_md)) == ["LeafKeeper", "RootKeeper"] and by_hand(load_gba(g.root)) == []


def test_a_role_given_as_plain_text_names_them_too_and_a_persons_words_stay(tmp_path):
    g = make_gba("care", tmp_path / "care", atoms=AC, role_block="You look after the garden.")
    construct_into(g, "roots", AC, persona=lord("RootKeeper"))
    assert carried(g.claude_md) == ["RootKeeper"] and "You look after the garden." in g.claude_md.read_text()


def test_a_role_rendered_by_a_syntax_names_them_in_its_own_mode_section(tmp_path):
    from chaincompiler.syntax import Text
    from chainaios.gba import SeatedRoleSyntax
    role = SeatedRoleSyntax(identity=Text(text="# Gardener\n\nYou look after the garden."), gauge=Text(text="look, then say")).render()
    g = make_gba("care", tmp_path / "care", atoms=AC, role_block=role)
    assert g.claude_md.read_text() == role
    construct_into(g, "roots", AC, persona=lord("RootKeeper"))
    assert carried(g.claude_md) == ["RootKeeper"]
    assert re.sub(r" The other personas you carry: .*\.$", "", g.claude_md.read_text(), flags=re.M) == role


def test_a_lord_names_the_lords_below_it_and_the_root_only_its_own(tmp_path):
    g = make_gba("care", tmp_path / "care", atoms=AC)
    construct_into(g, "roots", AC, persona=lord("RootKeeper"))
    held = json.loads(g.manifest.read_text())
    branch = next(c for c in _all(held) if "_lord" in c)
    branch["children"] = [*branch.get("children", []), {**json.loads(json.dumps(branch)), "name": "deeper", "children": [],
                                                        "_lord": {**branch["_lord"], "name": "HairKeeper"}}]
    g.manifest.write_text(json.dumps(held))
    rebuild_gba(g.root)
    assert carried(g.claude_md) == ["RootKeeper"]
    page = next(p for p in g.root.rglob("CLAUDE.md") if "# RootKeeper\n" in p.read_text())
    assert carried(page) == ["HairKeeper"]


def _all(node: dict):
    yield node
    for child in node.get("children", []):
        yield from _all(child)


def test_a_cog_names_its_three_seats(tmp_path):
    cog = make_cog("bake", tmp_path / "bake", atoms=AC, seats={"O"})
    assert len(carried(cog.root / "CLAUDE.md")) == 3


def test_an_agent_of_an_earlier_version_is_not_taken_for_changed_by_hand(tmp_path):
    """It left no sums, and its root's text named nobody."""
    g = make_gba("care", tmp_path / "care", atoms=AC)
    construct_into(g, "roots", AC, persona=lord("RootKeeper"))
    g.claude_md.write_text(re.sub(r" The other personas you carry: .*\.$", "", g.claude_md.read_text(), flags=re.M))
    from chainaios.gba import WROTE
    (g.root / WROTE).unlink()
    assert by_hand(load_gba(g.root)) == []
    rebuild_gba(g.root)
    assert carried(g.claude_md) == ["RootKeeper"]
    (g.root / WROTE).unlink()
    g.claude_md.write_text(g.claude_md.read_text() + "\nmy own words\n")
    assert by_hand(load_gba(g.root)) == ["CLAUDE.md"]


@pytest.mark.parametrize("name", ["Root\nKeeper", "Root`Keeper", "Root\u2028Keeper", "Root\x1bKeeper", " "])
def test_a_personas_name_is_one_plain_line_or_nothing_is_made(tmp_path, name):
    g = make_gba("care", tmp_path / "care", atoms=AC)
    was = {p: p.read_bytes() for p in g.root.rglob("*") if p.is_file()}
    with pytest.raises(ValueError, match="one line.*no backquote") as no:
        construct_into(g, "roots", AC, persona=lord(name))
    assert repr(name) in str(no.value) and {p: p.read_bytes() for p in g.root.rglob("*") if p.is_file()} == was
    for how in ({"persona": lord(name)}, {"seats": [lord(name)]}):
        with pytest.raises(ValueError, match="one line.*no backquote"):
            make_gba("care", tmp_path / "other", atoms=AC, **how)
        assert not (tmp_path / "other").exists()


def test_a_role_kept_by_hand_is_left_without_the_names(tmp_path):
    """What a person wrote and had kept is theirs whole: no name of another persona is written into it."""
    from chainaios.gba import keep_by_hand
    g = make_gba("care", tmp_path / "care", atoms=AC)
    g.claude_md.write_text(g.claude_md.read_text() + "\nMine.\n")
    assert keep_by_hand(g.root) == ["CLAUDE.md"]
    was = g.claude_md.read_text()
    construct_into(load_gba(g.root), "roots", AC, persona=lord("RootKeeper"))
    assert g.claude_md.read_text() == was


def test_a_name_an_earlier_version_let_in_stays_one_line_where_it_is_told(tmp_path):
    from chainaios.gba import _lords_named, _held_tree
    g = make_gba("care", tmp_path / "care", atoms=AC)
    construct_into(g, "roots", AC, persona=lord("RootKeeper"))
    tree = _held_tree(g)
    next(n for n in tree.root.children if n.extra.get("_lord")).extra["_lord"]["name"] = "Root\n# `Keeper`"
    (told,) = _lords_named(tree, tree.root)
    assert "\n" not in told and told.count("`") == 2
