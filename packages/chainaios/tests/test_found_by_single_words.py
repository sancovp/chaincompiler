"""An agent asks in ordinary words, and a chain writes its names together: `[FindTheDeadWood]` is found by "dead wood", and by its whole word as
ever. What was found before is found still, in the order it had (DESIGN.md §8). The navigator's `si_search` goes by the same road."""
from __future__ import annotations

import pytest

from chainaios.found import find, parts
from chainaios.gba import make_gba, search
from skilltree import search_tree

CHAINS = ["prune=[WalkRoundTheTree] ⇒ [FindTheDeadWood] ⇒ |CutItAtTheCollar|",
          "water=[FeelTheSoil] ⇒ [PourSlowly] ⇒ |StopWhenItRunsThrough|",
          "read-xml=[OpenTheXMLFile] ⇒ [CountTo3Times] ⇒ |SayWhatItHolds|"]


@pytest.fixture
def garden(tmp_path):
    return make_gba("garden", tmp_path / "garden", atoms=CHAINS)


def names(hits):
    return [h["name"] for h in hits]


@pytest.mark.parametrize("asked", ["dead wood", "wood", "DeadWood", "dead_wood", "dead-wood", "FindTheDeadWood", "findthedeadwood"])
def test_a_name_written_together_is_found_by_its_words_and_by_the_whole(garden, asked):
    assert any(n.endswith("-prune") for n in names(search(garden, asked))), asked
    assert not any(n.endswith("-water") for n in names(search(garden, asked)))


@pytest.mark.parametrize("asked", ["xml", "file", "3 times", "read xml", "read-xml", "read_xml"])
def test_capitals_in_a_row_digits_and_hyphens(garden, asked):
    assert any(n.endswith("read-xml") for n in names(search(garden, asked))), asked


def test_the_command_and_the_navigator_find_it_as_well(garden):
    from click.testing import CliRunner
    from chainaios.cli import main
    from si.server import si_search
    said = CliRunner().invoke(main, ["gba", "search", str(garden.root), "dead wood"])
    assert "prune" in said.output and "SKILL.md" in said.output
    assert any(n.endswith("-prune") for n in names(si_search(str(garden.root), "dead wood")))


@pytest.mark.parametrize("newest", [True, False])
@pytest.mark.parametrize("limit", [1, 2, 5, 50])
@pytest.mark.parametrize("asked", ["the", "garden", "loop search chain", "walk it", "FindTheDeadWood", "water", "feel the soil", "a tree of the agent's chains", "NOT severity"])
def test_what_was_found_before_is_found_still_in_its_order(garden, asked, limit, newest):
    before = names(search_tree(garden.root, asked.lower(), limit=limit, newest_only=newest))
    now = names(find(garden.root, asked, limit=limit, newest_only=newest))
    assert [n for n in now if n in before] == before and len(now) == len(set(now)) and len(now) <= 2 * limit


def test_a_branch_and_an_empty_question_hold_as_before(garden):
    where = next(h["coord"] for h in search(garden, "dead wood") if h["name"].endswith("-prune"))
    assert names(search(garden, "dead wood", scope_coord=where)) == [f"{where}-prune"]
    other = next(h["coord"] for h in search(garden, "FeelTheSoil") if h["name"].endswith("-water"))
    assert search(garden, "dead wood", scope_coord=other) == [] and search(garden, " ?! ") == []


def test_the_parts_of_a_word():
    assert parts("FindTheDeadWood") == ["Find", "The", "Dead", "Wood"] and parts("OpenTheXMLFile") == ["Open", "The", "XML", "File"]
    assert parts("CountTo3Times") == ["Count", "To", "3", "Times"] and parts("ÖffneDieTür") == ["Öffne", "Die", "Tür"]
    assert parts("wood") == ["wood"] and parts("WOOD") == ["WOOD"] and parts("Wood") == ["Wood"]
