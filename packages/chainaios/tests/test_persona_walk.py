"""A persona's ⚙️ workflow is walked: its loop sends the walk back, its terminal step waits for a round and a
confirmation (DESIGN.md §4)."""
from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from chainaios.cli import main
from chainaios.persona import Workflow, compile_persona, extract_workflow, walk_step

EXAMPLE = Path(__file__).resolve().parents[2] / "chaincompiler" / "examples" / "bizzibee.txt"
TEXT = EXAMPLE.read_text()


def _walk() -> Workflow:
    return Workflow(extract_workflow(TEXT))


def _to_the_loop(walk: Workflow) -> list[str]:
    seen = [walk.current["step"]]
    while "🔁" not in walk.current["ctrl"]:
        seen.append(walk.advance()["step"])
    return seen


def test_the_loop_step_sends_the_walk_back_and_counts_a_round():
    walk = _walk()
    first = _to_the_loop(walk)
    assert first[0] == "0" and first[-1] == "4.3"
    again = walk.advance()                                   # no confirmation: another round
    assert again["step"] == "1" and walk.rounds == 1
    assert _to_the_loop(walk)[-1] == "4.3"
    assert walk.advance()["step"] == "1" and walk.rounds == 2


def test_the_terminal_step_is_refused_before_a_whole_round():
    walk = _walk()
    _to_the_loop(walk)
    with pytest.raises(ValueError):
        walk.advance(confirm=True)
    assert walk.current["step"] == "4.3" and not walk.done   # a refused confirmation moves nothing


def test_a_confirmation_after_a_round_reaches_the_terminal_step_and_ends_the_walk():
    walk = _walk()
    _to_the_loop(walk)
    walk.advance()
    _to_the_loop(walk)
    terminal = walk.advance(confirm=True)
    assert terminal["step"] == "5" and "end" in terminal["ctrl"]
    assert walk.advance() is None and walk.done and walk.current is None
    assert walk.advance() is None                            # a finished walk stays finished


def test_a_workflow_with_no_loop_is_walked_straight_through():
    walk = Workflow(extract_workflow("⚙️1) first thing\n⚙️2) second thing\n⚙️3) third thing\n"))
    assert [walk.current["step"], walk.advance()["step"], walk.advance()["step"]] == ["1", "2", "3"]
    assert walk.advance() is None and walk.done


def test_a_step_keeps_its_whole_text_for_whoever_performs_it():
    long = "⚙️1) " + "do this and then that, " * 20 + "\n"
    step = extract_workflow(long)[0]
    assert len(step["body"]) == 140 and len(step["text"]) > 140


def test_the_walk_is_kept_in_the_personas_folder_between_calls(tmp_path):
    res = compile_persona(TEXT, tmp_path)
    folder = Path(res["skill"]).parent
    assert Path(res["workflow"]).is_file()
    assert walk_step(folder)["step"] == "0"
    assert walk_step(folder, advance=True)["step"] == "1"
    assert walk_step(folder)["step"] == "1"                  # asking where the walk is moves nothing
    assert walk_step(folder, restart=True)["step"] == "0"
    with pytest.raises(ValueError):
        while True:                                          # confirming at the loop, on the first pass, is refused
            now = walk_step(folder, advance=True)
            if "🔁" in now["ctrl"]:
                walk_step(folder, confirm=True)


def test_the_command_says_the_step_and_refuses_an_early_confirmation(tmp_path):
    folder = Path(compile_persona(TEXT, tmp_path)["skill"]).parent
    run = CliRunner()
    first = run.invoke(main, ["persona-step", str(folder)])
    assert first.exit_code == 0 and "step ⚙️0" in first.output and "round 1" in first.output
    while "⚙️4.3" not in run.invoke(main, ["persona-step", str(folder), "--advance"]).output:
        pass
    early = run.invoke(main, ["persona-step", str(folder), "--confirm"])
    assert early.exit_code != 0 and "whole round" in early.output
    assert "persona-step" in (folder / "SKILL.md").read_text()         # the compiled skill says how it is walked
