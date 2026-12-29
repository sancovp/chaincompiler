"""No command and no call that is given a folder writes over a file it did not make (DESIGN.md §4 · §8): it refuses before its first
write, names what stands there and says what to do, and the folder is as it was, to the byte."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import accc
from ccmarket.exchange import Exchange, Member, build
from chaincompiler.standing import stands
from click.testing import CliRunner
import corcc
from corcc.notation import Move, PersonaSpec
import personacc
import pytest
import sccc
import si
from si.scaffold import main as stamp
from skilltree import SkillTree, TreeNode

import chainaios
from chainaios import make_gba
from chainaios.aios import Aios, Refused
from chainaios.bandit import hierarchicalize, roll_up_algebra
from chainaios.cli import main
from chainaios.cog import make_cog
from chainaios.hba import make_hba

CHAIN = "[LookAtIt] ⇒ |SayWhatFails|"
WHO = PersonaSpec(name="Mender", blurb="mend it", moves=(Move("LookAtIt", ()), Move("MendIt", ())))
GLYPHS = "[CogID]: Mender\n[ROLE]: a mender\n[VarDefs]: { 🌸=Nectar, 🍯=Honey }\n⚙️1) look at it\n"
MINE = {"claude": ["CLAUDE.md"], "an AIOS": ["CLAUDE.md", "aios.json", ".claude/rules/mine.md"], "photos": ["photos/a.jpg"],
        "a page": ["SKILL.md"], "a hidden file": [".env"], "something nobody thought of": ["Ærø/§.xyz"], "a repository's file": [".git/HEAD", "notes.txt"]}


def sums(at: Path) -> dict:
    return {str(p.relative_to(at)): "link" if p.is_symlink() else hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "folder"
            for p in sorted(at.rglob("*"))}


def lay(folder: Path, files) -> Path:
    for file in files:
        (folder / file).parent.mkdir(parents=True, exist_ok=True)
        (folder / file).write_text("{}" if file.endswith(".json") else "mine\n")
    return folder


def run(*args):
    return CliRunner().invoke(main, [*map(str, args)])


DOORS = [("gba", "new"), ("gba", "hba"), ("cog", "new")]


@pytest.mark.parametrize("kind", MINE)
@pytest.mark.parametrize("door", [*DOORS, ("aios", "new")], ids=" ".join)
def test_a_command_that_makes_an_agent_refuses_a_folder_that_holds_anything(tmp_path, door, kind):
    folder = lay(tmp_path / "f", MINE[kind])
    before = sums(tmp_path)
    said = run(*door, folder) if door[0] == "aios" else run(*door, "d", folder, "-a", CHAIN)
    assert said.exit_code == 1 and sums(tmp_path) == before, said.output
    assert stands(folder)[0] in said.output and "another" in said.output, said.output


@pytest.mark.parametrize("make", [make_gba, make_hba, make_cog], ids=lambda f: f.__name__)
def test_the_calls_behind_them_refuse_it_too(tmp_path, make):
    folder = lay(tmp_path / "f", ["CLAUDE.md", "photos/a.jpg"])
    before = sums(tmp_path)
    with pytest.raises(FileExistsError, match="CLAUDE.md, photos"):
        make("d", folder, atoms=[CHAIN])
    assert sums(tmp_path) == before


@pytest.mark.parametrize("door", [*DOORS, ("aios", "new")], ids=" ".join)
def test_a_folder_with_nothing_but_git_is_free_and_keeps_it(tmp_path, door):
    folder = lay(tmp_path / "f", [".git/HEAD", ".DS_Store"])
    said = run(*door, folder) if door[0] == "aios" else run(*door, "d", folder, "-a", CHAIN)
    assert said.exit_code == 0, said.output
    assert (folder / ".git/HEAD").read_text() == "mine\n" and (folder / ".DS_Store").is_file() and (folder / "CLAUDE.md").is_file()


def test_a_make_that_fails_on_its_way_leaves_git_and_nothing_of_its_own(tmp_path, monkeypatch):
    folder = lay(tmp_path / "f", [".git/HEAD"])
    before = sums(tmp_path)
    monkeypatch.setattr("chainaios.cog.walkable", lambda root: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        make_cog("d", folder, atoms=[CHAIN])
    assert sums(tmp_path) == before


def test_the_place_of_an_agents_sources_is_asked_for_too_and_a_file_or_a_lost_link_in_its_own(tmp_path):
    lay(tmp_path / ".f.src", ["mine.txt"])
    (tmp_path / "g").write_text("mine\n")
    os.symlink(tmp_path / "gone", tmp_path / "h")
    before = sums(tmp_path)
    for name in "fgh":
        for door in DOORS[:2] if name == "f" else DOORS:
            assert run(*door, "d", tmp_path / name, "-a", CHAIN).exit_code == 1
            assert sums(tmp_path) == before, (door, name)


def test_a_manifest_of_somebody_elses_is_not_adopted_over(tmp_path):
    folder = lay(tmp_path / "f", ["aios.json", ".claude/rules/mine.md"])
    before = sums(tmp_path)
    with pytest.raises(Refused, match="no manifest of ours"):
        Aios.adopt(folder, record=False)
    assert run("aios", "adopt", folder).exit_code == 1 and sums(tmp_path) == before


# ── the packaging calls ──────────────────────────────────────────────────────────────────────────────────────────
def compiled(tmp_path: Path, out: str) -> dict:
    skills = str(tmp_path / "steps")
    accc.package("look", CHAIN, out_dir=skills)
    db = str(tmp_path / "c.db")
    return {"accc": ("x", lambda: accc.package("x", CHAIN, out_dir=out)),
            "corcc": ("mender", lambda: corcc.package(corcc.forge_persona(WHO, db=db), out_dir=out)),
            "sccc": ("x", lambda: sccc.package("x", "[ac:look] ⇒ |Done|", out_dir=out, skills_dir=skills)),
            "personacc": ("mender", lambda: personacc.package(personacc.bundle_of(
                {"name": "Mender", "blurb": "mend it", "moves": [{"name": "LookAtIt"}, {"name": "MendIt"}]}), out_dir=out))}


@pytest.mark.parametrize("which", ["accc", "corcc", "sccc", "personacc"])
def test_a_page_somebody_wrote_is_refused_and_one_made_here_is_made_again(tmp_path, which):
    out = tmp_path / "out"
    name, package = compiled(tmp_path, str(out))[which]
    lay(out / name, ["SKILL.md", "notes.txt"])
    before = sums(out)
    with pytest.raises(FileExistsError, match="SKILL.md"):
        package()
    assert sums(out) == before
    (out / name / "SKILL.md").unlink()
    package()
    made = sums(out)
    package()
    assert sums(out) == made and (out / name / "notes.txt").read_text() == "mine\n"


@pytest.mark.parametrize("mine", ["SKILL.md", "legend.json", "workflow.json"])
def test_a_glyph_persona_refuses_each_of_its_three_files(tmp_path, mine):
    (tmp_path / "p.txt").write_text(GLYPHS)
    out = tmp_path / "out"
    assert run("persona", tmp_path / "p.txt", "--out", tmp_path / "free").exit_code == 0
    (name,) = [p.name for p in (tmp_path / "free").iterdir()]
    lay(out / name, [mine])
    before = sums(out)
    said = run("persona", tmp_path / "p.txt", "--out", out)
    assert said.exit_code == 1 and mine in said.output and sums(out) == before
    assert run("persona", tmp_path / "p.txt", "--out", tmp_path / "free").exit_code == 0            # its own, made again


@pytest.mark.parametrize("mine", ["skills/d-attention/SKILL.md", "skills/dbandit/SKILL.md", "out/d/SKILL.md", "out/d/chain.json",
                                  "out/d-bandit-persona/CLAUDE.md", "out/d-bandit-persona/kb/README.md", "out/d-tree/letter.txt"])
def test_a_roll_up_asks_for_all_it_writes_before_it_writes_any(tmp_path, mine):
    def roll():
        return roll_up_algebra("d", [CHAIN], db=str(tmp_path / "c.db"), skills_dir=str(tmp_path / "skills"), out_dir=str(tmp_path / "out"))
    lay(tmp_path, [mine])
    before = sums(tmp_path)
    with pytest.raises(FileExistsError):
        roll()
    assert sums(tmp_path) == before
    (tmp_path / mine).unlink()
    assert roll().closed and roll().closed                                                        # free, and over its own


@pytest.mark.parametrize("mine", ["skills/d-attention/SKILL.md", "out/d/SKILL.md"])
def test_a_language_does_the_same(tmp_path, mine):
    lay(tmp_path, [mine])
    before = sums(tmp_path)
    with pytest.raises(FileExistsError):
        chainaios.construct_language("d", ac_chain=CHAIN, db=str(tmp_path / "c.db"), skills_dir=str(tmp_path / "skills"), out_dir=str(tmp_path / "out"))
    assert sums(tmp_path) == before


# ── the seat ─────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("mine", ["run-nurse", "nurse.settings.json", "nurse.mcp.json", "desk/.claude/chaincompiler-agents.json"])
def test_a_seat_refuses_a_file_of_its_name_that_no_seat_wrote_and_seats_again_over_its_own(tmp_path, mine):
    make_gba("d", tmp_path / "nurse", atoms=[CHAIN], record=False)
    (tmp_path / "desk").mkdir()
    (tmp_path / mine).parent.mkdir(exist_ok=True)
    (tmp_path / mine).write_text("mine\n")
    before = sums(tmp_path)
    seat = ("agent", "seat", tmp_path / "nurse", "--scope", "project", "--project", tmp_path / "desk")
    said = run(*seat)
    assert said.exit_code == 1 and Path(mine).name in said.output and sums(tmp_path) == before, said.output
    (tmp_path / mine).unlink()
    assert run(*seat, "--build-tool").exit_code == 0 and run(*seat).exit_code == 0


# ── the trees ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_no_writer_of_a_tree_takes_away_what_stands_there(tmp_path):
    lay(tmp_path / "src/one", [])
    accc.package("one", CHAIN, out_dir=str(tmp_path / "src"))
    SkillTree(TreeNode("root", "sc", description="r")).save(tmp_path / "t.json")
    ex = Exchange(name="e", master="master", trees=[Member("m", "t.json")], base=tmp_path)
    lay(tmp_path / "a", ["letter.txt"]); lay(tmp_path / "b/trees/m", ["letter.txt"]); lay(tmp_path / "c/bandit-self-tree", ["letter.txt"])
    lay(tmp_path / "d/house", ["letter.txt"]); lay(tmp_path / "e", ["serve.py"])
    before = sums(tmp_path)
    for write in (lambda: chainaios.build_tree("root", "r", [("one", tmp_path / "src/one")], tmp_path / "a"), lambda: build(ex, tmp_path / "b"),
                  lambda: hierarchicalize(workdir=tmp_path / "c", components={"p": ("a part", [CHAIN])}),
                  lambda: si.scaffold_repo("house", tmp_path / "t.json", tmp_path / "d"), lambda: si.tree_to_mcp(tmp_path / "a", "root", tmp_path / "e/serve.py")):
        with pytest.raises(FileExistsError):
            write()
        assert sums(tmp_path) == before
    assert stamp(["house", str(tmp_path / "t.json"), "--out", str(tmp_path / "d")]) == 1 and sums(tmp_path) == before
    chainaios.build_tree("root", "r", [("one", tmp_path / "src/one")], tmp_path / "free")
    lay(tmp_path / "free", ["letter.txt"])
    chainaios.build_tree("root", "r", [("one", tmp_path / "src/one")], tmp_path / "free")          # over its own, what is beside it stays
    assert (tmp_path / "free/letter.txt").read_text() == "mine\n"


def test_an_agent_made_again_by_its_forge_keeps_what_a_person_laid_beside_its_files(tmp_path):
    make_gba("d", tmp_path / "a", atoms=[CHAIN], record=False)
    lay(tmp_path / "a", ["letter.txt", ".claude/rules/mine.md"])
    assert make_gba("d", tmp_path / "a", atoms=[CHAIN], record=False).closed
    assert json.loads((tmp_path / "a/gba.json").read_text())["domain"] == "d"
    assert (tmp_path / "a/letter.txt").read_text() == (tmp_path / "a/.claude/rules/mine.md").read_text() == "mine\n"
