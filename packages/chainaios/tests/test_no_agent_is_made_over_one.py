"""A command never makes an agent where one stands (DESIGN.md §8): it would write the tree from the chains named this time, and
every part the agent was given since would be gone without a word."""
from __future__ import annotations

import accc
from click.testing import CliRunner
import pytest

from chainaios import make_gba
from chainaios.cli import main
from chainaios.gba import give_skill, load_gba

LOOK = "look=[LookAtIt] ⇒ |SayWhatFails|"


def run(*args):
    return CliRunner().invoke(main, [*map(str, args)])


def held(root):
    return {p: p.read_bytes() for p in sorted(root.parent.rglob("*")) if p.is_file()}


@pytest.fixture
def shop(tmp_path):
    root = tmp_path / "shop"
    assert run("gba", "new", "bikes", root, "-a", LOOK).exit_code == 0
    accc.package("greet", "[LookUp] ⇒ |SayHello|", out_dir=str(tmp_path / "made"))
    give_skill(load_gba(root), tmp_path / "made/greet", under="manners")
    return root


@pytest.mark.parametrize("door", [("gba", "new"), ("gba", "hba"), ("cog", "new")])
def test_the_folder_of_an_agent_is_refused_and_keeps_every_part(shop, door):
    before = held(shop)
    said = run(*door, "bikes", shop, "-a", LOOK)
    assert said.exit_code == 1 and held(shop) == before
    for word in ("bikes", "greet", "manners", "gba construct", "gba give", "another folder"):
        assert word in said.output, said.output


@pytest.mark.parametrize("door", [("gba", "new"), ("gba", "hba"), ("cog", "new")])
def test_the_folder_of_three_seats_is_refused_too(tmp_path, door):
    root = tmp_path / "three" / "c"
    assert run("cog", "new", "bikes", root, "-a", LOOK).exit_code == 0
    before = held(root)
    said = run(*door, "bikes", root, "-a", LOOK)
    assert said.exit_code == 1 and held(root) == before and "/G <name>" in said.output


def test_a_folder_that_is_there_and_holds_no_agent_is_taken_and_a_forge_makes_its_own_again(tmp_path):
    (tmp_path / "a").mkdir()
    assert run("gba", "new", "bikes", tmp_path / "a", "-a", LOOK).exit_code == 0
    assert make_gba("bikes", tmp_path / "a", atoms=[LOOK, "price=[AddItUp] ⇒ |NameThePrice|"]).closed


def test_a_chain_of_topics_is_made_and_said_to_be_one_by_every_door_that_makes_one(tmp_path):
    topics = "look=[Bicycle] ⇒ [Symptom] ⇒ |Cause|"
    for door in (("gba", "new", "d", tmp_path / "a"), ("gba", "hba", "d", tmp_path / "b"), ("cog", "new", "d", tmp_path / "c")):
        said = run(*door, "-a", topics, "-a", LOOK.replace("look=", "again="))
        assert said.exit_code == 0 and said.output.count("a word of advice") == 1, said.output
    said = run("gba", "construct", tmp_path / "a", "more", topics.replace("look", "see"))
    assert said.exit_code == 0 and "a word of advice" in said.output, said.output
