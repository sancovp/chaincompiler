"""A GBA's folder stays in place across a rebuild, `gba check` compares every body with its source, and the record
names an agent by its domain (DESIGN.md §7 · §8)."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from chainaios.gba import check_gba, construct_into, make_gba
from chainaios.record import list_aioses

ATOMS = ["[Symptom] ⇒ [Scope] ⇒ |Severity|"]


def test_the_root_folder_is_the_same_folder_after_a_rebuild(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    before = os.stat(g.root).st_ino
    (g.kb / "note.md").write_text("🏆 kept")
    construct_into(g, "rollback", ["[Assess] ⇒ [Revert] ⇒ |Stable|"])
    assert os.stat(g.root).st_ino == before, "a rebuild made a new folder in place of the agent's"
    assert (g.kb / "note.md").read_text() == "🏆 kept"
    assert not (g.root.parent / f".{g.root.name}.build").exists()
    assert check_gba(g.root)["closed"] is True


def test_a_shell_standing_in_the_folder_keeps_its_working_directory_across_a_construct(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    # one process, standing in the agent's folder, constructs into it and then lists it — the second step is the one
    # that failed when the folder was deleted and made again
    code = ("import os\n"
            "from chainaios.gba import load_gba, construct_into\n"
            "construct_into(load_gba('.'), 'rollback', ['[Assess] ⇒ [Revert] ⇒ |Stable|'])\n"
            "print(sorted(os.listdir(os.getcwd()))[0:1] and 'here', os.path.isfile('gba.json'))\n")
    out = subprocess.run([sys.executable, "-c", code], cwd=g.root, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert out.stdout.split() == ["here", "True"]


def test_a_branch_folder_is_the_same_folder_after_a_rebuild(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    branches = {s.parent: os.stat(s.parent).st_ino for s in g.root.rglob("SKILL.md")      # the tree's own nodes
                if s.parent != g.root and s.parent.name != "bandit-chain-system"}
    assert branches, "the agent has no branch folder to stand in"
    construct_into(g, "rollback", ["[Assess] ⇒ [Revert] ⇒ |Stable|"])
    moved = [str(p.relative_to(g.root)) for p, inode in branches.items() if p.is_dir() and os.stat(p).st_ino != inode]
    assert moved == [], f"a rebuild replaced folders the new tree still has: {moved}"
    assert check_gba(g.root)["closed"] is True


def test_a_branch_taken_out_takes_what_was_written_for_it_and_leaves_what_a_person_wrote(tmp_path):
    from chainaios.gba import _apply_tree, _held_tree, seat_persona
    from corcc.notation import FEYNMAN
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS, rule_blocks={"01-mine.md": "one", "02-other.md": "two"})
    seat_persona(g, FEYNMAN)
    (lord,) = [p for p in g.root.rglob("CLAUDE.md") if p.parent != g.root]
    (g.rules_dir / "a-persons-own.md").write_text("mine")
    (g.root / "a-persons-note.md").write_text("mine")
    tree = _held_tree(g)
    assert tree.root.children.pop().extra["_lord"]["name"] == FEYNMAN.name
    tree.root.extra["_profile"]["rules"] = {"01-mine.md": "one, again"}
    _apply_tree(g, tree)
    assert not lord.parent.exists() and check_gba(g.root)["closed"] is True
    assert {p.name: p.read_text() for p in g.rules_dir.iterdir()} == {"01-mine.md": "one, again", "a-persons-own.md": "mine"}
    assert (g.root / "a-persons-note.md").read_text() == "mine"


def test_a_seat_that_cannot_be_seated_is_refused_before_anything_is_written(tmp_path):
    import pytest
    from corcc.notation import Move, PersonaSpec
    one_move = PersonaSpec(name="Lonely", blurb="one move", moves=[Move("Only", ["only"])])
    with pytest.raises(ValueError, match="two moves"):
        make_gba("triage", tmp_path / "triage", atoms=ATOMS, seats=[one_move])
    assert not (tmp_path / "triage").exists() and not (tmp_path / ".triage.src").exists()


def test_a_persona_with_no_steps_has_nothing_to_walk():
    from chainaios.persona import Workflow
    walk = Workflow([])
    assert walk.done and walk.current is None and walk.advance() is None


def test_check_refuses_a_body_edited_by_hand_inside_the_tree(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    clean = check_gba(g.root)
    assert clean["closed"] is True and clean["edited_bodies"] == []
    node = g.skills_root / "0-triage" / "SKILL.md"
    node.write_text(node.read_text() + "\nA line nobody's source holds.\n")
    after = check_gba(g.root)
    assert after["edited_bodies"] == [".claude/skills/0-triage/SKILL.md"]
    assert after["closed"] is False
    # every other reading of the gate still passes: the edit is what closes it, nothing else
    assert after["unlisted_skills"] == [] and after["unparsed_frontmatter"] == [] and after["tree_matches_manifest"]


def test_the_record_names_an_agent_by_its_domain_not_its_folder(tmp_path, monkeypatch):
    record = tmp_path / "record.json"
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(record))
    g = make_gba("wordtally", tmp_path / "project" / "agent", atoms=ATOMS)
    assert g.report["recorded"] is True
    rows = list_aioses(path=record)
    assert [(r["name"], r["domain"], Path(r["root"]).name) for r in rows] == [("wordtally", "wordtally", "agent")]
