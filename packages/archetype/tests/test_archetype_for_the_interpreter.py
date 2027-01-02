"""An archetype, as the self-interpreter makes one (`archetype.si`; ChainCompiler's DESIGN.md §14)."""
import pytest

from archetype.si import THINGS, check, make
from chaincompiler.answer import Refused, Unfinished

TEXT = """name: Judge
when: WHEN the story needs her at the start, or changed at the end
persona: sure of herself, and fair to the letter
shadow: enjoys punishing people
self: holds the law and the pleasure in it, and names both
becoming: Witness
"""


def test_a_figure_in_ones_own_words_is_made_and_is_right_where_it_lies(tmp_path):
    (folder,) = make(TEXT, tmp_path, tmp_path)
    page = (folder / "SKILL.md").read_text(encoding="utf-8")
    assert "enjoys punishing people" in page and "Witness" in page and check(folder) == [] and THINGS[0].name == "archetype"


@pytest.mark.parametrize("right, wrong, says", [
    ("holds the law and the pleasure in it, and names both", "calm at last", "say it with `holds`"),
    ("enjoys punishing people", "sure of herself, and fair to the letter", "say what it does and denies"),
    ("becoming: Witness", "becoming: Judge", "name another"), ("WHEN the story", "the story", "no moment")])
def test_what_is_wrong_is_said_by_the_name_of_its_line_with_how_it_is_mended(tmp_path, right, wrong, says):
    with pytest.raises(Refused) as told:
        make(TEXT.replace(right, wrong), tmp_path, tmp_path)
    assert says in str(told.value) and "C1" not in str(told.value) and "C2" not in str(told.value) and not list(tmp_path.iterdir())


def test_one_cut_short_is_asked_for_the_rest(tmp_path):
    with pytest.raises(Unfinished):
        make("name: Judge", tmp_path, tmp_path)
