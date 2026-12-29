"""The command `personacc`: a persona's file made the role an agent carries and a skill, and refused when it is none."""
from __future__ import annotations

import json

import pytest
from click.testing import CliRunner

from chaincompiler.syntax import is_persona_text
from personacc.cli import main

SAID = {"name": "Keeper", "blurb": "keeps the house", "moves": [{"name": "Hear", "cues": ["you say"]}, {"name": "Lead"}],
        "blocks": [{"kind": "WHO YOU ARE", "body": "You keep a small house."}]}


def run(tmp_path, command, spec, *more):
    file = tmp_path / "p.json"
    file.write_text(spec if isinstance(spec, str) else json.dumps(spec))
    return CliRunner().invoke(main, [command, str(file), *map(str, more)])


def test_the_role_is_a_persona_text_that_says_who_the_agent_is(tmp_path):
    said = run(tmp_path, "role", SAID)
    assert said.exit_code == 0 and is_persona_text(said.output), said.output
    assert "You keep a small house." in said.output and "# Keeper" in said.output


def test_the_skill_holds_the_blocks_the_moves_and_their_cues(tmp_path):
    said = run(tmp_path, "package", SAID, "--out", tmp_path / "out")
    page = (tmp_path / "out/keeper/SKILL.md").read_text()
    assert said.exit_code == 0 and "You keep a small house." in page and "[Hear] ⇒ |Lead|" in page and "you say" in page


@pytest.mark.parametrize("spec", ["no json", "[]", {"name": "K"}, {"name": "K", "moves": [{"cues": []}]},
                                  {**SAID, "blocks": [{"kind": "X"}]}, {**SAID, "moves": [{"name": "Alone"}]},
                                  {**SAID, "chains": ["[Hear] [Lead]"]},
                                  {**SAID, "blocks": [{"kind": "X", "body": "[A] ⇒ and then |B|", "lang": "rune"}]}])
def test_what_is_no_persona_is_refused_and_writes_nothing(tmp_path, spec):
    for command, more in (("role", ()), ("package", ("--out", tmp_path / "out"))):
        said = run(tmp_path, command, spec, *more)
        assert said.exit_code == 2 and "Traceback" not in said.output, (command, said.output)
    assert not (tmp_path / "out").exists()


def test_a_persona_with_no_blocks_has_no_role_of_its_own(tmp_path):
    said = run(tmp_path, "role", {k: v for k, v in SAID.items() if k != "blocks"})
    assert said.exit_code == 2 and "--role" in said.output
