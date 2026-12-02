"""The choice step (DESIGN.md §5 · §8): `[choice:<node>]` in a skill chain names a node whose children are the proven
options for that step; it lints in the sequence grammar, resolves to that node — never to one skill — and the roll-up
writes the instruction to recall the options, read their grades and run the best fit."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import sccc
from sccc.notation import SEED_SEQUENCES


def skills(tmp: Path) -> Path:
    d = tmp / "skills"
    for name in ("read-it", "summarize"):
        (d / name).mkdir(parents=True)
        (d / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {name}\n---\nbody\n")
    for opt in ("fast", "careful"):
        (d / "approach" / opt).mkdir(parents=True)
        (d / "approach" / opt / "SKILL.md").write_text(f"---\nname: {opt}\ndescription: {opt}\n---\nbody\n")
    return d


def test_a_choice_step_lints_in_the_sequence_grammar(tmp_path: Path):
    lang = sccc.forge("with-choice", SEED_SEQUENCES, db=str(tmp_path / "cc.db"))
    violations, _ = sccc.lint(lang, "[skill:read-it] ⇒ [choice:approach] ⇒ [skill:summarize] ⇒ |Answer|")
    assert violations == []
    steps, held = sccc.parse_sequence("[skill:read-it] ⇒ [choice:approach] ⇒ |Answer|")
    assert [(s.kind, s.ref) for s in steps] == [("skill", "read-it"), ("choice", "approach")] and held == "Answer"


def test_a_choice_step_resolves_to_its_node_and_rolls_up_as_the_instruction_to_choose(tmp_path: Path):
    d = skills(tmp_path)
    seq = "[skill:read-it] ⇒ [choice:approach] ⇒ [skill:summarize] ⇒ |Answer|"
    rows, missing = sccc.resolve_steps(seq, skills_dir=str(d))
    assert missing == [] and rows[1][:4] == (2, "choice", "approach", "ok") and rows[1][4] == str(d / "approach")
    md = sccc.package("flow", seq, out_dir=str(tmp_path / "out"), skills_dir=str(d))
    body = md.read_text()
    assert "## Step 2 — choose among the proven options under `approach`" in body
    assert "chaincompiler aios choose <this AIOS> approach" in body and "aios gap" in body
    assert "Its options when this chain was compiled: `careful`, `fast`." in body
    chain = json.loads((md.parent / "chain.json").read_text())
    assert chain["steps"][1] == {"choice": "approach", "coord": None, "options": ["careful", "fast"]}


def test_a_choice_step_takes_a_tree_nodes_children_with_its_coordinate(tmp_path: Path):
    d = skills(tmp_path)
    tree = d / "flow-tree"
    tree.mkdir()
    (tree / "skilltree.json").write_text(json.dumps({"skilltree": {"name": "flow", "coord": "0", "children": [
        {"name": "approach", "coord": "0.1", "children": [{"name": "fast", "coord": "0.1.1"},
                                                          {"name": "careful", "coord": "0.1.2"}]}]}}))
    md = sccc.package("flow", "[choice:approach] ⇒ |Answer|", out_dir=str(tmp_path / "out"), skills_dir=str(d))
    assert "--scope 0.1" in md.read_text()
    assert json.loads((md.parent / "chain.json").read_text())["steps"][0]["options"] == ["fast", "careful"]


def test_a_choice_step_whose_node_holds_no_option_is_refused(tmp_path: Path):
    d = skills(tmp_path)
    rows, missing = sccc.resolve_steps("[choice:nowhere] ⇒ |Answer|", skills_dir=str(d))
    assert missing == ["choice:nowhere"]
    with pytest.raises(ValueError, match="no node holding options"):
        sccc.package("flow", "[choice:nowhere] ⇒ |Answer|", out_dir=str(tmp_path / "out"), skills_dir=str(d))
    import skillchain
    ok, _, why = skillchain.validate({"name": "x", "steps": [{"choice": "approach", "options": []}]}, {})
    assert not ok and why == ["choice approach (no options)"]
