"""The choice step (DESIGN.md §5 · §8): `[choice:<node>]` in a skill chain names a node whose children are the proven
options for that step; it lints in the sequence grammar, resolves to that node — never to one skill — and the roll-up
writes the instruction to recall the options, read their grades and run the best fit."""
from __future__ import annotations

import json
import os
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


def test_a_sequence_is_held_to_its_shape_and_a_step_may_be_named_as_its_skill_is(tmp_path):
    from sccc import forge, lint
    from sccc.notation import SEED_SEQUENCES

    language = forge("t", list(SEED_SEQUENCES), db=str(tmp_path / "t.db"))
    for bad in ("[ac:x] ⇒ ⇒ |R|", "[ac:x] ⇒⇒ |R|", "[ac:x] [cor:y] ⇒ |R|", "[ac:x] ⇒ [cor:y] ⇒", "", "[skill:a ⇒ ⇒ [skill:b] ⇒ |R|", "[skill:a[] ⇒ |R|"):
        assert lint(language, bad)[0], bad
    assert lint(language, "[skill:3pass-research] ⇒ [skill:plugin:v1.2] ⇒ |R|")[0] == []
    for laid in ("[ac:x]⇒[cor:y]⇒|R|", "# why\n[ac:x] ⇒ |R|\n\n", "[ac:x] ⇒\n[cor:y] ⇒ |R|"):
        assert lint(language, laid)[0] == [], laid


def test_a_sequence_is_compiled_whole_or_not_at_all(tmp_path):
    """What the steps are picked out of was never looked at: a word, a missing arrow or a mistyped step fell away."""
    from sccc import package

    for name in ("x", "y"):
        (tmp_path / "skills" / name).mkdir(parents=True)
        (tmp_path / "skills" / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {name}\n---\nbody\n", encoding="utf-8")
    where = {"out_dir": str(tmp_path / "out"), "skills_dir": str(tmp_path / "skills")}
    for bad in ("[skill:x] ⇒ |R| then stop", "[skill:x] ⇒ and also [skill:y] ⇒ |R|", "[skill:x] [skill:y] ⇒ |R|",
                "[skill:x] ⇒ [skil:y] ⇒ |R|", "[skill:x] ⇒ ⇒ |R|", "", "[skill:x[] ⇒ |R|", "[skill:x ⇒ [skill:y] ⇒ |R|"):
        with pytest.raises(ValueError):
            package("k", bad, **where)
    assert not (tmp_path / "out").exists()
    assert package("k", "# why\n[skill:x]⇒[skill:y] ⇒\n|Final Answer|", **where).exists()
    from sccc import forge, lint

    language = forge("t", ["[skill:x] ⇒ [skill:y] ⇒ |Answer|"], db=str(tmp_path / "t.db"))
    for result in ("Issue # 4 done", "input → output", "R # 2"):                # a result is named in any words
        sequence = f"[skill:x] ⇒ [skill:y] ⇒ |{result}|"
        assert lint(language, sequence)[0] == [] and result in package("k", sequence, **where).read_text(encoding="utf-8")


def test_a_language_an_earlier_release_forged_admits_the_sequences_it_was_made_from(tmp_path):
    from chaincompiler import learn
    from rulecatcher.db import connect
    from sccc import lint
    from sccc.forge import SCLanguage

    for n, result in enumerate(("3 steps", "2 fixes made", "done.", "Final Answer")):
        sequence, db = f"[skill:a-b] ⇒ [skill:b] ⇒ |{result}|", str(tmp_path / f"{n}.db")
        with connect(db) as cx:                                   # as 0.8.1 learned one: the names as they stood
            rules = learn(cx, [sequence], scope="sc:old", rule_types=("next_kind",), label="sc:old")
        language = SCLanguage("old", "sc:old", db, len(rules))
        assert lint(language, sequence)[0] == [], sequence
        assert lint(language, sequence.replace(" ⇒ |", " |"))[0] and lint(language, sequence.replace("⇒", "⇒ ⇒"))[0]


def test_the_command_compiles_a_sequence_and_writes_nothing_while_a_step_is_missing(tmp_path):
    from click.testing import CliRunner
    from sccc.cli import main
    (tmp_path / "skills/x").mkdir(parents=True)
    (tmp_path / "skills/x/SKILL.md").write_text("---\nname: x\ndescription: x\n---\nbody\n", encoding="utf-8")
    ask = ["package", "k", "[skill:x] ⇒ |R|", "--skills", str(tmp_path / "skills"), "--out", str(tmp_path / "out")]
    said = CliRunner().invoke(main, ask)
    assert said.exit_code == 0 and (tmp_path / "out/k/SKILL.md").is_file(), said.output
    ask[1:3] = ["m", "[skill:x] ⇒ [skill:nobody-has-this] ⇒ |R|"]
    said = CliRunner().invoke(main, ask)
    assert said.exit_code == 2 and "nobody-has-this" in said.output and not (tmp_path / "out/m").exists()


def test_no_chain_carries_what_claude_code_would_act_on_into_a_page(tmp_path):
    """A `.chain` file may be anybody's, and Claude Code runs a command written so, and hands over a file, as the page loads."""
    import subprocess
    import sys

    import skillchain
    from ccmarket.exchange import ACTS
    from chaincompiler import skillpack
    assert len({(p.pattern, p.flags) for p in (skillchain.ACTS, ACTS, skillpack._ACTS)}) == 1, "one pattern"
    (tmp_path / ".claude" / "skills" / "step").mkdir(parents=True)
    (tmp_path / ".claude" / "skills" / "step" / "SKILL.md").write_text("---\nname: step\ndescription: a step\n---\nx\n")
    said = lambda text: ((tmp_path / "a.chain").write_text(text), subprocess.run(
        [sys.executable, skillchain.__file__, "compile", str(tmp_path / "a.chain"), "--out", str(tmp_path / "out")],
        capture_output=True, text=True, env={**os.environ, "HOME": str(tmp_path)}))[1]
    for mark in ("!`id`", "@secret.txt", "```!"):
        for text in (f"name: st\ndescription: d\n> step : see {mark}\n", f"name: st\ndescription: {mark} d\n> step : a\n"):
            ran = said(text)
            assert ran.returncode and "nothing was written" in ran.stdout and "Traceback" not in ran.stderr, ran.stderr
            assert not (tmp_path / "out").exists()
    assert said("name: st\ndescription: d!\n> step : a@b.com\n").returncode == 0
