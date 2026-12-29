"""Nothing an agent's maker writes holds a path of the computer it was made on (DESIGN.md §8): neither the folder it stands in nor a
temporary one. Read as bytes, hidden files too, since what a database no longer shows can still stand in its file."""
from __future__ import annotations

import os
import shutil
import sqlite3
import tempfile
from pathlib import Path

import pytest

from chainaios.cog import load_cog, make_cog
from chainaios.gba import check_gba, construct_into, load_gba, make_gba, search
from skilltree import SkillTree, build_index, materialize, walkable

CHAIN = "[Symptom] ⇒ [Scope] ⇒ |Severity|"


@pytest.fixture
def home(tmp_path, monkeypatch):
    """A folder of a person's, and a temporary one of the machine's, each with a name that stands nowhere else."""
    aside = tmp_path / "zq-temporary-zq"
    aside.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(aside))
    place = tmp_path / "zq-a-persons-home-zq"
    place.mkdir()
    return place


def holding(place: Path) -> list[str]:
    return sorted(f"{p.relative_to(place)}" for p in place.rglob("*") if p.is_file() and b"zq-" in p.read_bytes())


def test_an_agent_holds_no_path_of_its_maker(home):
    gba = make_gba("triage", home / "triage", atoms=[CHAIN])
    construct_into(gba, "rollback", ["[Change] ⇒ [Blast] ⇒ |Revert|"])
    assert holding(home) == []
    at = [row[0] for row in sqlite3.connect(gba.index_db).execute("SELECT path FROM skills")]
    assert at and all((gba.root / a).is_file() and not os.path.isabs(a) for a in at)         # it names each page from the agent's folder
    assert search(gba, "revert") and check_gba(gba.root)["closed"]


def test_a_cog_holds_no_path_of_its_maker_and_its_tree_can_be_written_again(home):
    cog = make_cog("triage", home / "triage", atoms=[CHAIN], seats={"G"})
    assert holding(home) == []
    shutil.move(home, home.parent / "elsewhere")                                              # what stands beside it goes with it
    tree = SkillTree.load(home.parent / "elsewhere" / "triage" / "skilltree.json")
    again = materialize(tree, home.parent / "again")
    page = next(again.rglob("SKILL.md")).read_text(encoding="utf-8")
    assert cog.closed and not walkable(again) and "Challenger" in page and "Observer" in page


def test_a_cog_that_cannot_be_made_leaves_nothing_beside_it_either(home, monkeypatch):
    def fails(*_, **__):
        raise OSError("no room")
    monkeypatch.setattr("chainaios.cog._make_seat", fails)
    with pytest.raises(OSError):
        make_cog("triage", home / "triage", atoms=[CHAIN])
    assert list(home.iterdir()) == []


def test_what_a_person_keeps_beside_a_cogs_place_stays(home):
    letter = home / ".triage.src" / "letter.txt"
    letter.parent.mkdir()
    letter.write_text("mine", encoding="utf-8")
    with pytest.raises(FileExistsError):
        make_cog("triage", home / "triage", atoms=[CHAIN])
    assert letter.read_text(encoding="utf-8") == "mine" and not (home / "triage").exists()


def test_an_agent_whose_index_holds_whole_paths_goes_on(home):
    """As 0.8.19 and every version before it wrote the index."""
    gba = make_gba("triage", home / "triage", atoms=[CHAIN])
    gba.index_db.unlink()
    build_index(gba.root, db_path=str(gba.index_db)).close()
    assert holding(home)
    old = load_gba(gba.root)
    assert search(old, "severity") and check_gba(old.root)["closed"]
    construct_into(old, "rollback", ["[Change] ⇒ [Blast] ⇒ |Revert|"])
    assert holding(home) == [] and search(old, "revert")                                       # its next change writes it without them


def test_a_cog_whose_flows_source_is_gone_goes_on(home):
    """As 0.8.19 and every version before it left one: the flow's source was a temporary folder, deleted."""
    cog = make_cog("triage", home / "triage", atoms=[CHAIN])
    shutil.rmtree(home / ".triage.src", ignore_errors=True)
    old = load_cog(cog.root)
    assert old.flow and "Challenger" in old.flow.read_text(encoding="utf-8")
    assert not walkable(old.root) and all(check_gba(s.root)["closed"] for s in (old.C, old.G, old.O))
