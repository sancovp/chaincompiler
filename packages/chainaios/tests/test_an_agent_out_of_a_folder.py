"""An agent made out of the folder of its sources (DESIGN.md §8, AN AGENT OUT OF A FOLDER). The one made here, `examples/lighthouse`, is quite unlike CompiloApe, for which
the maker was first written: two families of its own, one rule, no finished skills, no definition, and nothing asked of whoever installs it."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil

import pytest
from click.testing import CliRunner
from skilltree import Skill

from chainaios.cli import main
from chainaios.gba import check_gba, construct_into, load_gba, rebuild_gba, search
from chainaios import maker
from chainaios.maker import Refused, Sources, make

LIGHTHOUSE = Path(__file__).resolve().parents[3] / "examples" / "lighthouse"
TOML = (LIGHTHOUSE / "agent.toml").read_text(encoding="utf-8")


@pytest.fixture
def sources(tmp_path):
    return Path(shutil.copytree(LIGHTHOUSE, tmp_path / "sources"))


def run(*args, code=0):
    said = CliRunner().invoke(main, [*map(str, args)])
    assert said.exit_code == code, said.output
    return said.output


def everything(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def test_one_quite_unlike_the_first_is_made_whole(sources, tmp_path):
    before = everything(sources)
    said = run("build", sources, "--out", tmp_path / "coast", "--name", "north-light")
    root = tmp_path / "coast" / "north-light"
    assert "the agent Fresnel" in said and check_gba(root)["closed"] and everything(sources) == before
    role = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert "You go LookOut → ChooseTheSignal → LightIt. Your folder is `north-light`." in role and "{{" not in role
    assert "WHEN a night is over" in (root / ".claude/rules/03-kb-reward.md").read_text(encoding="utf-8")
    assert any(hit["name"].endswith("lighthouse-fog") for hit in search(load_gba(root), "hear the horn"))
    assert [p.name for p in (root / ".claude/agents").iterdir()] == ["north-light.md"] and sorted(p.name for p in (tmp_path / "coast").iterdir()) == [".north-light.src", "north-light"]
    held = b"".join(everything(tmp_path / "coast").values()).lower()
    assert b"compiloape" not in held and str(tmp_path).encode().lower() not in held       # nothing of the first, and no place


def test_made_again_over_itself_it_keeps_what_it_learned_and_the_old_one_stands_whole(sources, tmp_path):
    place = tmp_path / "coast"
    run("build", sources, "--out", place)
    root = place / "lighthouse"
    assert "`--replace`" in run("build", sources, "--out", place, code=2)
    (root / "kb" / "night.md").write_text("clear", encoding="utf-8")
    (root / "CLAUDE.md").write_text("mine", encoding="utf-8")
    old = everything(root)
    (sources / "who.md").write_text("# {{PERSONA}}\n\nYou keep two lights.\n", encoding="utf-8")
    said = run("build", sources, "--out", place, "--replace")
    (kept,) = place.glob(".lighthouse.before-*")
    assert str(kept) in said and everything(kept / "lighthouse") == old
    assert (root / "kb" / "night.md").read_text() == "clear" and "two lights" in (root / "CLAUDE.md").read_text() and check_gba(root)["closed"]
    construct_into(load_gba(root), "storm", ["shut=[ShutTheDoor] ⇒ |WaitItOut|"])
    before = everything(place)
    assert "storm" in run("build", sources, "--out", place, "--replace", code=2) and everything(place) == before
    run("build", sources, "--out", place, "--replace", "--discard-grown")


@pytest.mark.parametrize("fault", [OSError, KeyboardInterrupt])
@pytest.mark.parametrize("after", [False, True])                            # stopped before the move is made, or right after it
@pytest.mark.parametrize("at", [1, 2, 3, 4])
def test_stopped_at_any_move_it_leaves_the_place_as_it_was(tmp_path, monkeypatch, fault, after, at):
    place, work, aside = tmp_path / "coast", tmp_path / "coast" / ".light.forging-x", tmp_path / "coast" / ".light.before-x"
    for folder, says in ((place / "light", "old"), (place / ".light.src", "old"), (work / "light", "new"), (work / ".light.src", "new")):
        folder.mkdir(parents=True)
        (folder / "page.md").write_text(says, encoding="utf-8")
    before, real, moves = everything(place), os.replace, []

    def replace(one, to):
        moves.append(one)
        if len(moves) == at and not after:
            raise fault("planted")
        real(one, to)
        if len(moves) == at:
            raise fault("planted")

    aside.mkdir()
    monkeypatch.setattr(maker.os, "replace", replace)
    with pytest.raises(fault):
        maker._swap((work / "light", work / ".light.src"), (place / "light", place / ".light.src"), aside)
    assert everything(place) == before and not aside.exists()


def test_it_says_which_unit_it_was_made_for_and_still_does_when_it_is_made_anew(sources, tmp_path):
    from chainaios.aios import Aios
    run("build", sources, "--out", tmp_path / "coast")
    assert "unit" not in Aios.load(tmp_path / "coast" / "lighthouse").manifest                                                # nobody said one
    (sources / "agent.toml").write_text('unit = "harbour-lights"\n' + TOML, encoding="utf-8")
    run("build", sources, "--out", tmp_path / "coast", "--replace")
    root = tmp_path / "coast" / "lighthouse"
    rebuild_gba(root)
    construct_into(load_gba(root), "storm", ["shut=[ShutTheDoor] ⇒ |WaitItOut|"])
    assert json.loads((root / "gba.json").read_text(encoding="utf-8"))["_profile"]["unit"] == "harbour-lights" == Aios.load(root).manifest["unit"]


@pytest.mark.parametrize("said", ["../harbour", "/a/place/of/mine", "two words", ""])
def test_a_unit_is_told_by_its_name_and_never_by_a_place(sources, tmp_path, said):
    (sources / "agent.toml").write_text(f'unit = "{said}"\n' + TOML, encoding="utf-8")
    assert "`unit`" in run("build", sources, "--out", tmp_path / "coast", code=2) and not (tmp_path / "coast").exists()


def test_claude_code_can_call_it_though_its_sources_bring_no_definition(sources, tmp_path):
    run("build", sources, "--out", tmp_path / "coast", "--name", "north-light")
    called = Skill.parse((tmp_path / "coast/north-light/.claude/agents/north-light.md").read_text(encoding="utf-8"))
    assert called.name == "north-light"
    assert called.description == "Fresnel, the agent of lighthouse: keeps a light, and tells the ships where the rocks are. Call it WHEN fog comes in · WHEN the sun is down"
    assert "LookOut → ChooseTheSignal → LightIt" in called.content and "{{" not in called.content
    (sources / "called.md").write_text("---\nname: {{NAME}}\ndescription: mine\n---\nYou are {{PERSONA}}.\n", encoding="utf-8")
    (sources / "agent.toml").write_text('definition = "called.md"\n' + TOML, encoding="utf-8")
    run("build", sources, "--out", tmp_path / "coast", "--name", "north-light", "--replace")
    assert "description: mine" in (tmp_path / "coast/north-light/.claude/agents/north-light.md").read_text(encoding="utf-8")       # its maker's own stands


def test_it_says_by_name_what_one_can_ask_it_for(sources, tmp_path):
    from chainaios.aios import Aios
    root = tmp_path / "coast" / "lighthouse"

    def asked(more, *args):
        (sources / "agent.toml").write_text(more + TOML, encoding="utf-8")
        run("build", sources, "--out", tmp_path / "coast", *args)
        rebuild_gba(root)
        held = Aios.load(root)
        assert held.manifest["asked"] == json.loads((root / "gba.json").read_text(encoding="utf-8"))["_profile"]["asked"]
        assert all(held.find_skill(name) for name in held.manifest["asked"])                       # each is a skill it has
        return held.manifest["asked"]

    assert asked("") == ["lighthouse-loop", "lighthouse-fog", "lighthouse-lamp-at-dusk"]            # nobody said: its own flow and every family
    assert asked('asked = ["fog"]\n', "--replace") == ["lighthouse-loop", "lighthouse-fog"]
    a_skill(sources / "finished", "row-out")
    given = 'given = "finished"\norder = "as-given"\n'
    assert asked(given, "--replace") == ["lighthouse-loop", "row-out"]                                # one that was given finished skills is asked for those
    assert asked(given + 'asked = ["row-out", "fog"]\n', "--replace") == ["lighthouse-loop", "row-out", "lighthouse-fog"]
    (sources / "agent.toml").write_text('asked = ["storm"]\n' + TOML, encoding="utf-8")
    assert "`asked` names 'storm'" in run("build", sources, "--out", tmp_path / "coast", "--replace", code=2)


def test_what_it_asks_whoever_installs_it_for_has_to_be_given(sources, tmp_path):
    (sources / "agent.toml").write_text(TOML.replace("[chains.fog]", 'asks = ["harbour.md"]\n\n[chains.fog]', 1), encoding="utf-8")
    (tmp_path / "harbour.md").write_text("The harbour is Kiel.\n", encoding="utf-8")
    assert "harbour.md" in run("build", sources, "--out", tmp_path / "coast", code=2) and not (tmp_path / "coast").exists()
    run("build", sources, "--out", tmp_path / "coast", "--with", tmp_path / "harbour.md")
    assert "Kiel" in (tmp_path / "coast/lighthouse/.claude/rules/harbour.md").read_text(encoding="utf-8")


def test_an_example_unlike_the_others_places_nothing(sources, tmp_path):
    with (sources / "fog.ac").open("a", encoding="utf-8") as file:
        file.write("{HearTheHorn} -> |SoundItBack|\n")
    said = run("build", sources, "--out", tmp_path / "coast", code=2)
    assert "corpus_gates_clean" in said and "{HearTheHorn} -> |SoundItBack|" in said and list((tmp_path / "coast").iterdir()) == []


@pytest.mark.parametrize("was, now, said", [
    ('role = "who.md"', 'role = "nobody.md"', "'nobody.md', and no such file"),
    ('role = "who.md"', 'role = "../outside.md"', "no such file lies in the folder"),
    ('domain = "lighthouse"', "", "`domain` is not given"),
    ("[chains.fog]", "[chain.fog]", "`chain` means nothing here"),
    ('when = "WHEN fog comes in"', "", "[chains.fog]` says `examples`"),
    ('domain = "lighthouse"', 'domain = "lighthouse"\nneeds = "99.0.0"', "needs 99.0.0"),
    ('domain = "lighthouse"', 'domain = "lighthouse"\ngiven = "skills"', "no skill's folder lies in it"),
    ('"rule-03-kb-reward.md"', '"rule-03-the-log.md"', "has the number of `03-kb-reward.md`"),
    ('"rule-03-kb-reward.md"', '"the-log.md"', "`rule-<two digits>-<its name>.md`"),
    ('persona = "keeper.json"', 'persona = "who.md"', "is no persona")])
def test_a_folder_that_tells_no_agent_is_refused_by_what_is_wrong(sources, tmp_path, was, now, said):
    (tmp_path / "outside.md").write_text("somebody's", encoding="utf-8")
    for other in ("rule-03-the-log.md", "the-log.md"):
        (sources / other).write_text("# Rule: the log\n", encoding="utf-8")
    (sources / "agent.toml").write_text(TOML.replace(was, now, 1), encoding="utf-8")
    with pytest.raises(Refused) as why:
        make(sources, tmp_path / "coast", "light")
    assert said in str(why.value) and not (tmp_path / "coast").exists()


def a_skill(at, name):
    (at / name).mkdir(parents=True)
    (at / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: WHEN {name}\n---\n\nDo it.\n", encoding="utf-8")
    return at / name


def test_a_finished_skill_is_given_and_what_lies_beside_its_page_is_named(sources, tmp_path):
    (a_skill(sources / "finished", "row-out") / "chart.csv").write_text("a,b", encoding="utf-8")
    (sources / "agent.toml").write_text(TOML.replace("[chains.fog]", 'given = "finished"\norder = "as-given"\n\n[chains.fog]', 1), encoding="utf-8")
    assert "row-out was given with its page; what lies beside that did not go along: chart.csv" in run("build", sources, "--out", tmp_path / "coast")
    assert any(hit["name"].endswith("row-out") for hit in search(load_gba(tmp_path / "coast" / "lighthouse"), "row out"))


def test_nobody_said_where_the_finished_skills_stand(sources, tmp_path):
    for name in ("row-out", "row-in-fog"):
        a_skill(sources / "finished", name)
    lines = TOML.replace("[chains.fog]", 'given = "finished"\nORDER\n\n[chains.fog]', 1)
    (sources / "agent.toml").write_text(lines.replace("ORDER", ""), encoding="utf-8")
    said = run("build", sources, "--out", tmp_path / "coast", code=3)
    assert "row-in-fog, row-out" in said and "--question" in said and 'order = "order.toml"' in said and 'order = "as-given"' in said and not (tmp_path / "coast").exists()
    form = run("build", sources, "--question").split("```toml\n")[1].split("```")[0]
    assert '[skill."row-out"]' in form and not (tmp_path / "coast").exists()
    (sources / "agent.toml").write_text(lines.replace("ORDER", 'order = "order.toml"'), encoding="utf-8")
    (sources / "order.toml").write_text(form, encoding="utf-8")
    assert "row-out" in run("build", sources, "--out", tmp_path / "coast", code=2) and not (tmp_path / "coast").exists()          # a form not filled in
    (sources / "order.toml").write_text('[skill."row-out"]\npart_of = "the tree"\nwhy = "it stands for itself"\n\n[skill."row-in-fog"]\npart_of = "row-out"\nwhy = "it is done while rowing"\n', encoding="utf-8")
    run("build", sources, "--out", tmp_path / "coast")
    tree = json.loads((tmp_path / "coast/lighthouse/gba.json").read_text(encoding="utf-8"))
    (out,) = [node for node in tree["children"] if node["name"] == "row-out"]
    assert [child["name"] for child in out["children"]] == ["row-in-fog"] and tree["_tree"]["order"] == "by-meaning"


def test_a_rule_of_its_own_stands_beside_the_ones_every_agent_gets(sources, tmp_path):
    (sources / "rule-05-the-yes-is-a-persons.md").write_text("# Rule: ask before you put it out\n", encoding="utf-8")
    (sources / "agent.toml").write_text(TOML.replace('"rule-03-kb-reward.md"', '"rule-03-kb-reward.md", "rule-05-the-yes-is-a-persons.md"'), encoding="utf-8")
    run("build", sources, "--out", tmp_path / "coast")
    root = tmp_path / "coast" / "lighthouse"
    rebuild_gba(root)
    assert "before you put it out" in (root / ".claude/rules/05-the-yes-is-a-persons.md").read_text(encoding="utf-8") and len(list((root / ".claude/rules").iterdir())) == 5


@pytest.mark.parametrize("way", ["a path", "a link", "a linked skill"])
def test_a_finished_skill_outside_the_folder_is_refused(sources, tmp_path, way):
    theirs = a_skill(tmp_path / "theirs", "row-out").parent
    if way == "a link":
        (sources / "finished").symlink_to(theirs)
    elif way == "a linked skill":
        (sources / "finished").mkdir()
        (sources / "finished" / "row-out").symlink_to(theirs / "row-out")
    given = "../theirs" if way == "a path" else "finished"
    (sources / "agent.toml").write_text(TOML.replace("[chains.fog]", f'given = "{given}"\n\n[chains.fog]', 1), encoding="utf-8")
    assert "lies outside the folder" in run("build", sources, "--out", tmp_path / "coast", code=2) and not (tmp_path / "coast").exists()


def test_something_else_in_its_place_stays(sources, tmp_path):
    (tmp_path / "coast" / "lighthouse").mkdir(parents=True)
    (tmp_path / "coast" / "lighthouse" / "letter.txt").write_text("mine", encoding="utf-8")
    before = everything(tmp_path / "coast")
    assert "is not a Fresnel install" in run("build", sources, "--out", tmp_path / "coast", "--replace", code=2)
    assert everything(tmp_path / "coast") == before


def test_a_folder_that_is_neither_is_told_the_ways_there_are(tmp_path):
    (tmp_path / "x").mkdir()
    said = " ".join(run("build", tmp_path / "x", code=2).split())
    assert "a thing of a kind" in said and "the page of a thing" in said and "agent.toml" in said


def test_the_sources_are_read_whole(sources):
    held = Sources.read(sources)
    assert held.persona.name == "Fresnel" and list(held.chains) == ["fog", "lamp-at-dusk"] and list(held.rules) == ["03-kb-reward.md"] and held.asks == [] and held.definition is None
