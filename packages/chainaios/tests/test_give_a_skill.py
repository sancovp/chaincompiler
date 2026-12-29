"""A skill made elsewhere given to an agent, by the call and by the command: a ritual, a skill chain that chooses among
them, and a compiler, which is a skill too (DESIGN.md §8 · §5)."""
from __future__ import annotations

import json
from pathlib import Path
import shutil

import pytest
from click.testing import CliRunner

import accc
import goldenreq
import sccc
from chainaios.aios import Aios
from chainaios.cli import main
from chainaios.gba import check_gba, construct_into, give_skill, load_gba, make_gba, rebuild_gba, search, spawn_sibling
from chaincompiler.compiler import ChainCompiler, make_package, read_spec

RITUAL = Path(__file__).resolve().parents[3] / "examples" / "compilers" / "ritual.toml"
TEA = "[when:The kettle sings] ⇒ [do:Pour the water] ⇒ [do:Wait 3 minutes] ⇒ |The tea is ready|"
BED = "[when:The clock strikes ten] ⇒ [do:Put the light out] ⇒ |The day is closed|"


def run(*args):
    return CliRunner().invoke(main, [*map(str, args)])


@pytest.fixture
def house(tmp_path):
    rituals = ChainCompiler.load(RITUAL)
    for name, chain in (("tea", TEA), ("bed", BED)):
        rituals.package(name, chain, out_dir=tmp_path / "made")
    return make_gba("house", tmp_path / "keeper", atoms=["listen=[Said] ⇒ |Begun|"])


def bytes_of(*folders):
    """Every file of the folders but the index, which is made anew at each rebuild."""
    return {p: p.read_bytes() for f in folders for p in sorted(f.rglob("*")) if p.is_file() and ".db" not in p.name}


def test_a_ritual_is_no_chain_an_agent_can_construct_and_it_can_be_given(house, tmp_path):
    with pytest.raises(ValueError):
        construct_into(house, "tea", [f"tea={TEA}"])
    given = give_skill(house, tmp_path / "made/tea", tmp_path / "made/bed", under="rituals")
    assert [(g["name"], g["left"]) for g in given] == [("tea", []), ("bed", [])]
    checked = check_gba(house.root)
    assert checked["closed"] is True and checked["unlisted_skills"] == []
    assert search(load_gba(house.root), "kettle sings")[0]["name"].endswith("tea")
    page = next(p for p in house.root.rglob("SKILL.md") if p.parent.name.endswith("-tea")).read_text()
    assert "1. Pour the water" in page and "kind: ritual" in page
    assert [o["name"] for o in Aios.load(house.root).options("rituals")] == ["tea", "bed"]


def test_what_was_given_stays_when_the_folder_it_came_from_is_gone(house, tmp_path):
    give_skill(house, tmp_path / "made/tea", under="rituals")
    shutil.rmtree(tmp_path / "made")
    before = bytes_of(house.root)
    assert rebuild_gba(house.root)[0] == 0 and bytes_of(house.root) == before
    construct_into(load_gba(house.root), "greet", ["hello=[Face] ⇒ |Name|"])
    assert check_gba(house.root)["closed"] is True and search(load_gba(house.root), "kettle")


def test_a_skill_chain_can_choose_among_what_is_given_and_be_given_itself(house, tmp_path):
    give_skill(house, tmp_path / "made/tea", tmp_path / "made/bed", under="rituals")
    sccc.package("one-meeting", "[ac:listen] ⇒ [choice:rituals] ⇒ |Held|", out_dir=str(tmp_path / "made"),
                 skills_dir=str(house.root))
    give_skill(house, tmp_path / "made/one-meeting")
    node = next(n for n in json.loads(house.manifest.read_text())["children"] if n["name"] == "one-meeting")
    assert node["kind"] == "sc" and check_gba(house.root)["closed"] is True


def test_a_minted_sibling_can_be_given_a_ritual_too(house, tmp_path):
    q = tmp_path / "q.jsonl"
    asked = goldenreq.file_request("mint-grant", str(house.root), [], "mint", "agent:keeper", queue_path=q)
    goldenreq.accept(asked, "human:somebody", queue_path=q)
    made = spawn_sibling(house, "ritual-reader", ["read=[Said] ⇒ |Mended|"])
    give_skill(made, tmp_path / "made/bed", under="rituals")
    assert check_gba(made.root)["closed"] is True and Aios.load(made.root).options("rituals")[0]["name"] == "bed"


def test_a_compiler_that_was_made_is_given_and_works_from_its_page_in_the_agents_tree(house, tmp_path):
    folder = make_package(ChainCompiler.load(RITUAL), tmp_path / "compilers")
    said = run("gba", "give", house.root, folder, "--under", "tools")
    assert said.exit_code == 0 and "ritualcc" in said.output, said.output
    page = next(p for p in house.root.rglob("SKILL.md") if p.parent.name.endswith("-ritualcc"))
    shutil.rmtree(folder)
    assert read_spec(page) == read_spec(RITUAL)
    out = tmp_path / "from-the-page"
    said = run("compiler", "use", page, "tea", TEA, "--out", out)
    assert said.exit_code == 0, said.output
    assert (out / "tea/SKILL.md").read_bytes() == (tmp_path / "made/tea/SKILL.md").read_bytes()
    said = run("compiler", "use", page, "plan", "[Goal] ⇒ |Plan|", "--out", out)
    assert said.exit_code == 2 and not (out / "plan").exists()
    said = run("gba", "give", house.root, out / "tea", "--under", "rituals")
    assert said.exit_code == 0 and check_gba(house.root)["closed"] is True


def test_a_page_that_holds_no_compiler_is_refused(tmp_path):
    accc.package("look", "[Seen] ⇒ |Look|", out_dir=str(tmp_path))
    said = run("compiler", "use", tmp_path / "look/SKILL.md", "x", TEA, "--out", tmp_path / "out")
    assert said.exit_code == 2 and "page of no compiler" in said.output and not (tmp_path / "out").exists()


def test_given_again_takes_the_place_of_the_one_given_before_and_only_when_asked(house, tmp_path):
    give_skill(house, tmp_path / "made/tea", tmp_path / "made/bed", under="rituals")
    ChainCompiler.load(RITUAL).package("tea", TEA.replace("3 minutes", "5 minutes"), out_dir=tmp_path / "made")
    said = run("gba", "give", house.root, tmp_path / "made/tea")
    assert said.exit_code == 2 and "again" in said.output
    assert run("gba", "give", house.root, tmp_path / "made/tea", "--again").exit_code == 0
    pages = [p.read_text() for p in house.root.rglob("SKILL.md") if p.parent.name.endswith("-tea")]
    assert len(pages) == 1 and "Wait 5 minutes" in pages[0] and "3 minutes" not in pages[0]
    assert [o["name"] for o in Aios.load(house.root).options("rituals")] == ["tea", "bed"]
    assert check_gba(house.root)["closed"] is True


@pytest.mark.parametrize("wrong", ["no-page", "no-name", "own-chain", "the-node", "twice", "bad-under", "nothing"])
def test_what_cannot_be_given_is_refused_and_leaves_the_agent_as_it_was(house, tmp_path, wrong):
    give_skill(house, tmp_path / "made/tea", under="rituals")
    made, more = tmp_path / "made", {}
    (made / "empty").mkdir()
    (made / "nameless").mkdir(); (made / "nameless/SKILL.md").write_text("only words\n")
    accc.package("listen", "[Other] ⇒ |Words|", out_dir=str(made))
    accc.package("bells", "[Bell] ⇒ |Rung|", out_dir=str(made))
    accc.package("bed", "[Bell] ⇒ |Rung|", out_dir=str(made / "other"))
    sources = {"no-page": ["bed", "empty"], "no-name": ["bed", "nameless"], "own-chain": ["bed", "listen"],
               "the-node": ["bells"], "twice": ["bed", "other/bed"], "bad-under": ["bed"], "nothing": []}[wrong]
    more = {"the-node": {"under": "bells"}, "bad-under": {"under": "--"}, "own-chain": {"again": True}}.get(wrong, {})
    before = bytes_of(house.root, tmp_path / ".keeper.src")
    with pytest.raises((ValueError, FileNotFoundError)):
        give_skill(house, *(made / s for s in sources), **more)
    assert bytes_of(house.root, tmp_path / ".keeper.src") == before


def test_a_give_that_breaks_off_leaves_the_agent_as_it_was(house, tmp_path, monkeypatch):
    from chainaios import gba as module
    give_skill(house, tmp_path / "made/tea", under="rituals")
    before, real, calls = bytes_of(house.root, tmp_path / ".keeper.src"), module._reindex, []

    def fails_once(g):
        calls.append(1)
        if len(calls) == 1:
            raise OSError("the disk is full")
        return real(g)
    monkeypatch.setattr(module, "_reindex", fails_once)
    with pytest.raises(OSError, match="full"):
        give_skill(house, tmp_path / "made/bed", under="rituals")
    assert bytes_of(house.root, tmp_path / ".keeper.src") == before and check_gba(house.root)["closed"] is True


# ── an agent made whole by the command ────────────────────────────────────────────────────────────────────────────
def test_gba_new_seats_a_persona_a_role_and_rules(tmp_path):
    (tmp_path / "p.json").write_text(json.dumps({"name": "Keeper", "blurb": "lead", "moves": [{"name": "Hear"}, {"name": "Lead"}]}))
    (tmp_path / "role.md").write_text("You keep the house.\n")
    rules = tmp_path / "rules"; rules.mkdir()
    (rules / "01-bandit-loop.md").write_text("# Rule: one ritual at a time\n")
    (rules / "09-quiet.md").write_text("# Rule: speak low\n")
    said = run("gba", "new", "house", tmp_path / "k", "-a", "listen=[Said] ⇒ |Begun|", "--persona-json", tmp_path / "p.json",
               "--role", tmp_path / "role.md", "--rules", rules)
    assert said.exit_code == 0, said.output
    held = {p.name: p.read_text() for p in (tmp_path / "k/.claude/rules").iterdir()}
    assert held["01-bandit-loop.md"] == "# Rule: one ritual at a time\n" and held["09-quiet.md"] == "# Rule: speak low\n"
    assert {"02-the-law.md", "03-kb-reward.md", "04-self-expansion.md"} <= held.keys()
    assert "You keep the house." in (tmp_path / "k/CLAUDE.md").read_text()
    assert any("keeper" in p.parent.name for p in (tmp_path / "k").rglob("SKILL.md"))
    before = bytes_of(tmp_path / "k")
    assert rebuild_gba(tmp_path / "k")[0] == 0 and bytes_of(tmp_path / "k") == before


def test_gba_new_refuses_a_folder_that_holds_no_rule(tmp_path):
    (tmp_path / "rules").mkdir()
    said = run("gba", "new", "house", tmp_path / "k", "-a", "listen=[Said] ⇒ |Begun|", "--rules", tmp_path / "rules")
    assert said.exit_code == 2 and "holds no rule" in said.output and not (tmp_path / "k").exists()


def test_parts_makes_one_tree_over_the_parts_named(tmp_path):
    (tmp_path / "parts.json").write_text(json.dumps({"door": {"about": "lets in", "chains": ["[Knock] ⇒ |Open|"]},
                                                     "lamp": {"about": "gives light", "chains": ["[Dark] ⇒ |Lit|"]}}))
    said = run("parts", tmp_path / "parts.json", "--out", tmp_path / "self")
    assert said.exit_code == 0 and "closed=True  ·  2 parts" in said.output, said.output
    assert run("parts", tmp_path / "parts.json", "--out", tmp_path / "self").exit_code == 1, "nothing is written over"
    for wrong in ("{}", "[]", "no json", '{"door": {"about": "x"}}', '{"door": {"about": "x", "chains": []}}'):
        (tmp_path / "wrong.json").write_text(wrong)
        said = run("parts", tmp_path / "wrong.json", "--out", tmp_path / "other")
        assert said.exit_code == 2 and not (tmp_path / "other").exists(), (wrong, said.output)
