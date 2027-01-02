"""The self-interpreter: one list, three functions, for everything that can be made here (`chainaios.si`, `chainaios.things`; DESIGN.md §14)."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from click.testing import CliRunner

from chainaios import si
from chainaios.cli import main
from chainaios.si import answers, check, how, make
from chainaios.things import THINGS

ALL = {t.name: t for t in THINGS}
PLANT, LEND = ALL["attention_chain"].whole, ALL["chain_of_reasoning"].whole


@pytest.fixture(autouse=True)
def here(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


def files(folder: Path) -> dict:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def laid(folder: Path) -> None:
    """What the whole texts of a skill chain and of a family lean on."""
    for what in ("attention_chain", "chain_of_reasoning"):
        assert make(what, ALL[what].whole, into=".", where=str(folder)).startswith("Made and checked:")
    drill = ALL["compiler"].whole
    for text in (drill, drill.replace("firedrillcc", "floodcc").replace("The bell rings", "The water rises")):
        assert make("compiler", text, into=".", where=str(folder)).startswith("Made and checked:")


# ── the list ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_file_is_what_the_library_tells_and_is_read_without_importing_anything():
    file = Path(si.__file__).parent / si.FILE
    assert json.loads(file.read_text(encoding="utf-8")) == si.told(), "run scripts/build_si_list.py"
    row = {"name", "group", "says", "first", "steps", "whole", "package", "skills", "starts_a_model", "over", "next"}
    told = json.loads(file.read_text(encoding="utf-8"))
    assert all(set(t) - {"file"} == row and t["starts_a_model"] is False for t in told["things"]) and set(told["functions"]) == {"how", "make", "check"}
    assert {t["group"] for t in told["things"]} == {g["name"] for g in told["groups"]}
    assert {t["name"]: t["file"] for t in told["things"] if "file" in t} == {"prompt": "template.json", "claude_md": "CLAUDE.md"}, "a skill's page is the rule, and only another file is named"
    assert {n: f["starts_a_model"] for n, f in told["functions"].items()} == {"how": False, "make": None, "check": False}


@pytest.mark.parametrize("name", ALL)
def test_what_one_reads_on_coming_to_a_thing_says_when_before_how(name):
    first = how(name)
    assert first.startswith("Take this WHEN ") and first.index("Step 1 of") > first.index(ALL[name].says) > 0
    assert make(name) == first == how(name.replace("_", " ").title()) == how(name.replace("_", "-")), "a text left out gives the first step"
    for step, text in ALL[name].steps:
        assert text in how(name, step)


def test_the_name_of_what_one_wants_is_no_kind_and_one_is_told_where_it_goes():
    assert "its own name goes into its text, `name:`" in make("morning-check", "x") and "its text" not in how("morning-check")


def test_nothing_that_is_asked_wrongly_is_taken_for_done():
    for said in (how("soup"), make("soup", "x"), how("agent", "soup"), check("nowhere"), make("agent", "x", where="nowhere")):
        assert said.startswith("❌"), said
    assert "Is it attention_chain" in how("atention chain")


# ── making ───────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("name", ALL)
def test_its_whole_text_passes_is_written_only_into_a_folder_and_is_right_there(here, name):
    if name in ("skill_chain", "compiler_family"):
        laid(here)
    before = files(here)
    tried = answers.make(name, ALL[name].whole)
    assert tried.ok and "Nothing is written yet" in str(tried) and files(here) == before, str(tried)
    made = answers.make(name, ALL[name].whole, into="made")
    assert made.ok and made.wrote and all(p.is_absolute() and p.exists() and str(p) in str(made) for p in made.wrote), str(made)
    if name != "compiler_family":
        looked = answers.check(str(here / "made"))
        assert looked.ok and "is right" in str(looked), str(looked)
    again = answers.make(name, ALL[name].whole, into="made")
    assert again.ok or "already" in str(again) or "there" in str(again), "made again in its place, or refused with the reason"


@pytest.mark.parametrize("name, right, wrong, says", [
    ("attention_chain", "⇒ |SayWhatItLacks|", "|SayWhatItLacks|", "by an arrow"),
    ("attention_chain", "[FeelTheSoil]", "[Feel the soil]", "as one word"),
    ("attention_chain", " ⇒ |SayWhatItLacks|", "", "nothing it comes to"),
    ("attention_chain", "when: WHEN a house", "when: a house", "no moment"),
    ("attention_chain", "when:", "whenn:", "`whenn:` means nothing here"),
    ("chain_of_reasoning", "|GiveTheAnswer|", "[GiveTheAnswer]", "nothing it comes to"),
    ("chain_of_reasoning", "[WeighTheRisk]", "[HearTheWish]", "a move twice"),
    ("chain_that_asks", 'requires = "purpose, permission"', 'requires = "purpose, answer"', "requires and makes"),
    ("chain_that_asks", "result =", "result ", "cannot be read"),
    ("language", "|ChooseTheCure|", "ChooseTheCure", "❌"),
    ("agent", "⇒ |HandItOver|", "|HandItOver|", "`hand-it-over:`"),
    ("compiler", 'order = "alarm steps+ end"', 'order = "steps+ end"', "❌"),
    ("thing_of_a_kind", "Tray: the cellar", "Trays: the cellar", "Trays"),
    ("prompt", '"LookUnderTheLeaves"]', '"LookUnderTheLeaves"', "cannot be read as JSON"),
    ("prompt", '"type": "Role"', '"type": "Rolle"', "block 1 has the type 'Rolle'"),
    ("prompt", '"mission"', '"task"', "block 1, Role: `task` means nothing there"),
    ("prompt", '"FeelTheSoil"', '"[FeelTheSoil"', "block 2, AttentionChain: the step '[FeelTheSoil' holds a sign of a chain"),
    ("prompt", '"One sentence on', '"[FeelTheSoil ⇒ |SayIt|\\nOne sentence on', "block 3, Section: line 2"),
    ("claude_md", ', "held": "HandItOver"', "", "block 4, AttentionChain has nothing it comes to"),
    ("claude_md", '"text": "What the street lends and gets back: each tool, who has it, and since when."', '"text": ""', "block 2, Text says nothing"),
])
def test_one_thing_wrong_is_named_and_nothing_is_written(here, name, right, wrong, says):
    assert right in ALL[name].whole
    said = answers.make(name, ALL[name].whole.replace(right, wrong), into="made")
    assert not said.ok and str(said).startswith("❌ Not made") and says in str(said), str(said)
    assert said.wrong and not said.wrote and files(here) == {}


@pytest.mark.parametrize("name, text, step", [
    ("attention_chain", "[LookAtIt] ⇒ |SayWhatItIs|", "name"), ("attention_chain", "name: look", "chain"), ("attention_chain", "[LookAtIt] ⇒ |SayWhatItIs|\nname: look", "name"),
    ("chain_of_reasoning", "[HearIt] ⇒ |AnswerIt|\nname: a\nwhen: WHEN asked\nHearIt: I hear", "name"),
    ("prompt", '{"blocks": [{"type": "Role", "role": "a cook"}]}', "name"), ("prompt", '{"name": "cook", "description": "cooks"}', "blocks"), ("claude_md", "{}", "blocks"),
    ("agent", "name: Lender\ndomain: lending\nblurb: lends\nmoves: [HearIt] ⇒ |AnswerIt|", "atoms"), ("agent", "name: Lender", "name")])
def test_a_text_that_is_right_so_far_is_told_what_comes_next(here, name, text, step):
    said = answers.make(name, text, into="made")
    assert said.ok and said.step == step and str(said).startswith("Right so far. Nothing is written yet.") and f"`{step}`" in str(said) and files(here) == {}, str(said)


@pytest.mark.parametrize("name, text, says", [
    ("attention_chain", "[LookAtIt] |SayWhatItIs|", "by an arrow"), ("attention_chain", "[LookAtIt] ⇒ |SayWhatItIs|\nwhen: always", "no moment"),
    ("chain_of_reasoning", "[HearIt] ⇒ [HearIt] ⇒ |AnswerIt|", "a move twice"), ("chain_of_reasoning", "[HearIt] ⇒ |AnswerIt|\nwhen: always", "no moment"),
    ("skill_chain", "[ac:nowhere] ⇒ |Done|", "there is no skill nowhere in"), ("skill_chain", "[ac:nowhere] |Done|", "Not made. '[ac:nowhere] |Done|' is not one chain"),
    ("language", "[LookAtIt] ⇒ |SayIt|\nmoves: [HearIt] |AnswerIt|", "by an arrow"), ("language", "[LookAtIt] ⇒ |SayIt|\nwhen: always", "no moment"),
    ("agent", "moves: [HearIt] |AnswerIt|", "by an arrow"), ("agent", "name: Lender\nhand-it-over: [AskWhatFor] |HandItOver|", "`hand-it-over:`"),
    ("compiler_family", "members: nowhere, nobody", "there is no nowhere, nobody")])
def test_what_is_wrong_is_told_before_what_is_missing(here, name, text, says):
    """A text cut short is not called right where what is there is wrong already."""
    said = answers.make(name, text)
    assert not said.ok and says in str(said), str(said)


def test_a_made_compiler_looks_at_a_chain_that_has_no_name_yet(here):
    assert answers.make("compiler", ALL["compiler"].whole, into=".").ok
    right, wrong = "[when:Smoke is seen] ⇒ [do:Ring the bell] ⇒ |Everybody has heard it|", "[FeelTheWater] ⇒ |SayWhatIsWrong|"
    assert "Right so far" in make("firedrillcc", right) == make("firedrillcc", f"chain: {right}")
    assert make("firedrillcc", wrong).startswith("❌") and "firedrillcc" in how()


@pytest.mark.parametrize("name, plain, headed", [
    ("attention_chain", "\n[Feel", "\nchain: [Feel"), ("chain_of_reasoning", "\n[Hear", "\nmoves: [Hear"), ("chain_of_reasoning", "\n[Hear", "\nmoves:\n[Hear"), ("language", "\n[Feel", "\nattention chain: [Feel"),
    ("agent", "\nhand-it-over:", "\natoms:\n  hand-it-over:"), ("agent", "\nhand-it-over:", "\natoms: hand-it-over:"), ("agent", "\nhand-it-over:", "\natoms:\n- hand-it-over:")])
def test_a_steps_own_name_may_stand_before_what_it_asks_for(here, name, plain, headed):
    whole = ALL[name].whole
    assert whole.count(plain) == 1 and answers.make(name, whole.replace(plain, headed), into="headed").ok and answers.make(name, whole, into="plain").ok
    told = lambda folder: {k: v for k, v in files(here / folder).items() if not k.endswith((".json", ".db"))}
    assert told("headed") == told("plain")


def test_a_prompt_is_the_builders_own_and_gives_its_text(here):
    from prompt_engineering import render_template
    assert answers.make("prompt", ALL["prompt"].whole, into="prompts").ok
    text = render_template("plant-doctor", base=here / "prompts")
    assert text.startswith("You are a plant doctor.") and "[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ |SayWhatItLacks|" in text
    (here / "prompts/plant-doctor/03-section.json").write_text('{"type": "Section", "heading": "Answer", "body": "[FeelTheSoil ⇒ |SayIt|"}', encoding="utf-8")
    assert "prompts/plant-doctor (prompt) is wrong" in check(".") and "no chain" in check(".")
    (here / "prompts/plant-doctor/03-section.json").unlink()
    assert "`03-section.json` is named in template.json" in check(".")


def test_a_claude_md_is_looked_at_wherever_it_lies_and_nobodys_is_written_over(here):
    (here / "shed").mkdir()
    page = here / "shed" / "CLAUDE.md"
    page.write_text("# The shed\n\nWhat the street lends.\n", encoding="utf-8")
    assert answers.make("claude_md", ALL["claude_md"].whole, into="shed").ok is False and page.read_text(encoding="utf-8").endswith("lends.\n")
    assert answers.make("claude_md", ALL["claude_md"].whole, into="other").ok
    said = check(".")
    assert "other (claude_md) is right" in said and "1 CLAUDE.md hold no chain, so nothing in them was looked at" in said, said
    page.write_text("# The shed\n\n```rune\n[AskWhatFor] ⇒ HandItOver|\n```\n\n```bash\n[ -f a ] ⇒ b\n```\n\nsee [the list](tools.csv) ⇒ it\n", encoding="utf-8")
    said = check(".")
    assert said.startswith("❌ 1 wrong, 1 right") and "line 4, '[AskWhatFor] ⇒ HandItOver|', is no chain" in said and said.count("is no chain") == 1, said


def test_a_claude_md_made_here_is_right_though_it_holds_no_chain_and_one_by_hand_is_said_to_hold_none(here):
    """Seen with a model: it made one in plain words, looked, and was told that nothing there was made here."""
    plain = '{"blocks": [{"type": "Heading", "text": "The shop"}, {"type": "Text", "text": "Read prices.csv before you write an offer."}]}'
    assert answers.make("claude_md", plain, into=".").ok
    assert "(claude_md) is right" in check(".") and not check(".").startswith("❌")
    (here / "CLAUDE.md").write_text("# mine\n", encoding="utf-8")
    (here / ".chaincompiler-wrote.json").unlink()
    assert "1 CLAUDE.md hold no chain" in check(".") and "no chain, so nothing in them was looked at" in check(".")
    assert how("CLAUDE.md") == how("claude_md")


def test_a_strangers_template_json_is_left_alone(here):
    (here / "site").mkdir()
    (here / "site" / "template.json").write_text('{"blocks": [{"colour": "red"}]}', encoding="utf-8")
    assert "holds nothing that was made here" in check(".")


@pytest.mark.parametrize("name", ["prompt", "claude_md", "agent"])
def test_what_is_no_skill_goes_into_no_agents_tree_and_one_is_told_so(here, name):
    assert answers.make("agent", ALL["agent"].whole, into=".").ok
    (root,) = [p.parent for p in here.glob("*/gba.json")]
    before = files(here)
    assert f"{name} is nothing an agent holds in its tree" in make(name, ALL[name].whole, into=str(root)) and files(here) == before


def test_a_copy_of_an_agent_packed_inside_it_is_told_as_one_and_an_agent_that_lives_there_is_looked_at(here):
    import shutil
    assert answers.make("agent", ALL["agent"].whole, into=".").ok
    (root,) = [p.parent for p in here.glob("*/gba.json")]
    copy = root / "package" / "aios"
    shutil.copytree(root, copy, ignore=shutil.ignore_patterns("package"))
    said = check(".")
    assert said.startswith("All right in ") and "1 copy of an agent, packed inside another without its sources, was not looked at" in said, said
    shutil.copytree(here / f".{root.name}.src", copy.parent / ".aios.src")                     # with its sources beside it, it is an agent like any other
    assert "package/aios (agent)" in check(".")


def test_an_agent_says_in_its_own_words_who_it_is(here):
    whole = ALL["agent"].whole
    plain = answers.make("agent", whole, into="plain")
    said = answers.make("agent", whole + "role: You look after the shed while its keeper is away.\n  You never sell.\nrules: Never shout, not at a late one.\nHearTheWish: she asks for\n", into="told")
    assert said.ok and answers.check("told").ok, str(said)
    page = (said.wrote[0] / "CLAUDE.md").read_text(encoding="utf-8")
    assert "## Role\n\nYou look after the shed while its keeper is away. You never sell." in page and "## Rules\n\nNever shout" in page and "HearTheWish → WeighTheRisk → GiveTheAnswer" in page
    assert files(said.wrote[0] / ".claude").keys() == files(plain.wrote[0] / ".claude").keys(), "and is the same agent beneath"
    from chainaios.gba import rebuild_gba
    rebuild_gba(said.wrote[0])
    assert (said.wrote[0] / "CLAUDE.md").read_text(encoding="utf-8") == page and answers.check("told").ok
    assert "`hand:`" in make("agent", whole + "hand: [AskWhatFor |HandItOver|"), "what begins as a chain is held to being one"


def test_every_page_says_when_it_is_wanted(here):
    for name in ("attention_chain", "chain_of_reasoning", "chain_that_asks", "language", "compiler", "thing_of_a_kind"):
        for page in answers.make(name, ALL[name].whole, into=name).wrote:
            line = page.read_text(encoding="utf-8").split("description: ", 1)[1].split("\n")[0]
            assert "WHEN" in line, f"{page}: {line}"
    assert "WHEN lend-a-tool comes to this step: ListenToTheRequest" in (here / "chain_that_asks/hear-it/SKILL.md").read_text(encoding="utf-8")


def test_somebody_elses_page_of_the_same_name_is_not_written_over(here):
    page = here / "skills" / "look-at-the-plant" / "SKILL.md"
    page.parent.mkdir(parents=True)
    page.write_text("mine\n")
    (here / "letter.txt").write_text("dear Kim\n")
    before = files(here)
    assert make("attention_chain", PLANT, into="skills").startswith("❌") and files(here) == before


@pytest.mark.parametrize("name", [n for n in ALL if n != "compiler_family"])
def test_a_page_a_person_changed_since_is_not_written_over_and_nothing_beside_it_is_left(here, name):
    if name == "skill_chain":
        laid(here)
    made = answers.make(name, ALL[name].whole, into="made")
    page = made.wrote[-1] if made.wrote[-1].is_file() else made.wrote[-1] / "CLAUDE.md"
    page.write_text(page.read_text(encoding="utf-8") + "\nmine\n", encoding="utf-8")
    (page.parent / "letter.txt").write_text("dear Kim\n")
    before = files(here)
    again = answers.make(name, ALL[name].whole.replace("WHEN", "When"), into="made")
    assert not again.ok and str(again).startswith("❌ Not made") and files(here) == before, str(again)


@pytest.mark.parametrize("name, last", [("chain_that_asks", "lend-a-tool"), ("chain_that_asks", "write-the-answer"), ("language", "plant-care"), ("language", "gardener")])
def test_of_several_all_are_written_or_none(here, name, last):
    """The last of them is somebody else's: what stood there stays, and those before it are not left behind."""
    theirs = here / "made" / last / "SKILL.md"
    theirs.parent.mkdir(parents=True)
    theirs.write_text("---\nname: theirs\ndescription: d\n---\n\nmine\n")
    before = files(here)
    said = answers.make(name, ALL[name].whole, into="made")
    assert not said.ok and files(here) == before and [p.name for p in (here / "made").iterdir()] == [last], str(said)


def test_one_that_breaks_off_halfway_leaves_what_stood_there(here, monkeypatch):
    import dataclasses
    from chainaios import things
    ours = ALL["attention_chain"]
    assert answers.make("attention_chain", PLANT, into="made").ok
    before, broke = files(here), []

    def halfway(text, into, where):
        out = ours.write(text.replace("find out", "say"), into, where) + ours.write(text.replace("look-at-the-plant", "another"), into, where)
        if into.name == "made":
            broke.append(files(here) != before)
            raise OSError("the disk is full")
        return out
    monkeypatch.setattr(things, "THINGS", [dataclasses.replace(ours, write=halfway)])
    said = make("attention_chain", PLANT, into="made")
    assert "the disk is full" in said and broke == [True] and files(here) == before and not (here / "made" / "another").exists()


def test_a_made_thing_says_where_it_can_go(here):
    assert "as `[ac:look-at-the-plant]`" in make("attention_chain", PLANT, into="skills") and "as `[cor:lend-or-not]`" in make("chain_of_reasoning", LEND, into="skills")
    assert "`firedrillcc` can be made like anything else here" in make("compiler", ALL["compiler"].whole, into=".") and "{name}" not in make("agent", ALL["agent"].whole, into=".")


def test_a_maker_that_prints_or_breaks_or_ends_the_program_is_an_answer(monkeypatch, capsys):
    import dataclasses
    from chainaios import things

    def prints(*_):
        print("noise")
        raise RuntimeError("it broke")
    for maker, says in ((prints, "its maker broke, RuntimeError: it broke"), (lambda *_: sys.exit(3), "its maker ended the program: 3")):
        monkeypatch.setattr(things, "THINGS", [dataclasses.replace(ALL["attention_chain"], write=maker)])
        said = make("attention_chain", PLANT, into="skills")
        assert said.startswith("❌ Not made") and says in said and capsys.readouterr().out == ""


# ── into an agent ────────────────────────────────────────────────────────────────────────────────────────────────
def test_what_goes_into_an_agent_stands_in_its_tree_once_somebody_said_where(here):
    assert make("agent", ALL["agent"].whole, into=".").startswith("Made and checked:")
    before = files(here)
    asked = answers.make("attention_chain", PLANT, into="lender")
    assert not asked.ok and "nobody has said what it is a part of in lender. Nothing was given to it yet." in str(asked) and "under:" in str(asked) and files(here) == before
    given = answers.make("attention_chain", PLANT + "under: hand-it-over\nwhy: a plant is lent too\n", into="lender")
    assert given.ok and given.wrote[0].is_file() and (here / "lender") in given.wrote[0].parents, str(given)
    assert "It holds:\n  look-at-the-plant" in make("chain_of_reasoning", LEND, into="lender")
    assert "FeelTheSoil" in given.wrote[0].read_text(encoding="utf-8") and answers.check("lender").ok
    assert "`into` names no agent's folder" in make("attention_chain", PLANT + "under: x\n", into="skills")
    assert "nothing an agent holds" in make("agent", ALL["agent"].whole.replace("Lender", "Other"), into="lender")


# ── a look at what lies there ────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("name, right, wrong", [("attention_chain", "⇒ [LookUnderTheLeaves]", "[LookUnderTheLeaves"), ("attention_chain", "[FeelTheSoil] ⇒", "[SmellTheSoil] ⇒"),
                                                ("chain_of_reasoning", "[HearTheWish] ⇒", "[MissTheWish] ⇒"), ("thing_of_a_kind", "- Basil: on top", "- Basil: below")])
def test_a_page_somebody_changed_is_wrong_where_it_lies(here, name, right, wrong):
    page = answers.make(name, ALL[name].whole, into="skills").wrote[0]
    was = page.read_text(encoding="utf-8")
    assert right in was and answers.check("skills").ok
    page.write_text(was.replace(right, wrong, 1), encoding="utf-8")
    looked = answers.check("skills")
    assert not looked.ok and str(looked).startswith("❌") and "is wrong" in str(looked), str(looked)


def test_an_agent_is_looked_at_as_one_and_a_strangers_skill_is_left_alone(here):
    make("agent", ALL["agent"].whole, into=".")
    (here / "theirs").mkdir()
    (here / "theirs" / "SKILL.md").write_text("---\nname: theirs\ndescription: d\n---\n\nmine\n")
    said = answers.check(str(here))
    assert said.ok and "lender (agent) is right" in str(said) and "1 skills of other makers were not looked at" in str(said) and str(said).count("\n") == 1
    (here / "lender" / "CLAUDE.md").write_text("changed\n")
    assert "changed by hand: CLAUDE.md" in check(str(here))
    assert check(str(here / "theirs")).startswith("❌ Nothing was checked")


# ── what somebody else brings ────────────────────────────────────────────────────────────────────────────────────
def test_a_compiler_somebody_made_is_there_where_it_lies(here):
    make("compiler", ALL["compiler"].whole, into="compilers")
    assert "firedrillcc" in how() and how("firedrillcc").startswith("Take this WHEN a drill is wanted")
    chain = "[when:The bell rings twice] ⇒ [do:Count the children] ⇒ |Nobody is missing|"
    assert answers.make("firedrillcc", chain).step == "name" and make("firedrillcc", f"name: school\n{chain.replace('⇒ |', '|')}").startswith("❌")
    made = answers.make("firedrillcc", f"name: school\n{chain}", into="skills")
    assert made.ok and "Count the children" in made.wrote[0].read_text(encoding="utf-8")
    assert "firedrillcc" not in how(where=str(here / "skills"))


HIGHER = '''
from pathlib import Path
from chaincompiler.answer import Fault, Refused
def make(text, into, where):
    from chainaios.si import answers
    if "house:" not in text:
        raise Refused(Fault("a rule of this house says which house", "`house: ...`"))
    kept = "\\n".join(l for l in text.splitlines() if not l.startswith("house:"))
    under = answers.make("chaincompiler:attention_chain", kept, into=str(into), where=str(where))
    if not under.ok:
        raise Refused(*under.wrong)
    page = under.wrote[0]
    page.write_text(page.read_text() + "\\nOf this house.\\n")
    return [page.parent]
def look(folder):
    page = Path(folder) / "SKILL.md"
    return [] if "Of this house." in page.read_text() else None
'''


def higher(here: Path, name: str, of: str, things: list, code: str = HIGHER) -> None:
    """A package laid beside the others as pip lays one: its list, its code, and its line in the entry-point group."""
    (here / "site" / name / "data").mkdir(parents=True)
    (here / "site" / name / "__init__.py").write_text("raise RuntimeError('a list is read without importing its package')\n" if code is None else "")
    (here / "site" / name / "maker.py").write_text(code or "")
    (here / "site" / name / "data" / "si.json").write_text(json.dumps({"form": 1, "of": of, "release": "1", "groups": [], "things": things}))
    info = here / "site" / f"{name}-1.0.dist-info"
    info.mkdir()
    (info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: 1.0\n")
    (info / "entry_points.txt").write_text(f"[chaincompiler.si]\n{name} = {name}\n")


def row(name: str, **more) -> dict:
    return {"name": name, "group": "chains", "says": "theirs", "first": f"Take this WHEN theirs, {name}", "steps": [{"name": "all", "text": "write it"}], "whole": "", **more}


def asked(here: Path, program: str) -> str:
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(here / "site"), *filter(None, [os.environ.get("PYTHONPATH")])])}
    ran = subprocess.run([sys.executable, "-c", program], cwd=here, env=env, capture_output=True, text=True)
    assert ran.returncode == 0, ran.stderr[-2000:]
    return ran.stdout


def test_a_higher_level_lays_its_own_over_ours_and_ours_stays_beneath_it(here):
    higher(here, "house", "house", [row("attention_chain", over="chaincompiler:attention_chain", make="house.maker:make", check="house.maker:look")])
    out = asked(here, f"""
from chainaios.si import answers, how, make, check
text = {PLANT!r}
print(how("attention chain")); print("==")
print(make("attention_chain", text)); print("==")
print(make("attention_chain", text + "house: ours\\n", into="a")); print("==")
print(make("chaincompiler:attention_chain", text, into="b")); print("==")
print(check("a")); print("=="); print(check("b")); print("=="); print(how())
""").split("==\n")
    assert out[0].startswith("Take this WHEN theirs") and "says which house" in out[1] and out[1].startswith("❌")
    assert "Of this house." in (here / "a/look-at-the-plant/SKILL.md").read_text() and "Of this house." not in (here / "b/look-at-the-plant/SKILL.md").read_text()
    assert "(attention_chain) is right" in out[4] and "(chaincompiler:attention_chain) is right" in out[5]
    assert "\n  attention_chain: theirs" in out[6] and "\n  chaincompiler:attention_chain: " in out[6]


def test_two_of_one_name_the_first_stands_and_the_other_is_told(here):
    higher(here, "bbb", "bbb", [row("agent"), row("soup"), row("ghost", over="nobody:here"), row("attention_chain", over="chaincompiler:attention_chain")])
    higher(here, "aaa", "aaa", [row("soup"), row("attention_chain", over="chaincompiler:attention_chain")])
    higher(here, "torn", "torn", [{"name": "Not A Name"}])
    out = asked(here, "from chainaios.si import how, make; print(how()); print('=='); print(how('soup')); print(how('agent')[:40]); print(make('soup', 'x'))")
    listed, single = out.split("==\n")
    assert "bbb:agent is reached by its whole name alone: `agent` is chaincompiler:agent" in listed and "bbb:soup is reached by its whole name alone: `soup` is aaa:soup" in listed
    assert "aaa:attention_chain lies over `attention_chain` already" in listed and "there is no such thing here" in listed and "the list of torn (torn) is left out" in listed
    assert "Take this WHEN work of one kind" in single and "names nothing that makes it" in single


def test_a_list_is_found_without_importing_its_package(here):
    higher(here, "loud", "loud", [row("noise")], code=None)
    assert "Take this WHEN theirs, noise" in asked(here, "from chainaios.si import how; print(how('noise'))")


@pytest.mark.parametrize("package, thing, right, wrong", [("personacc", "persona", "before anything: [FeelTheSoil] ⇒", "before anything: [FeelTheSoil"), ("archetype", "archetype", "when: WHEN a claim", "when: a claim")])
def test_the_packages_beside_ours_bring_things_of_their_own(here, package, thing, right, wrong):
    pytest.importorskip(package)
    info = here / "site" / f"{package}_told-1.0.dist-info"                # as an install lays it; the environment's own may be from before
    info.mkdir(parents=True)
    (info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {package}-told\nVersion: 1.0\n")
    (info / "entry_points.txt").write_text(f"[chaincompiler.si]\n{package} = {package}\n")
    out = asked(here, f"""
import json, pathlib, {package}
from chainaios.si import check, how, make
whole = next(t for t in json.loads((pathlib.Path({package}.__file__).parent / "data/si.json").read_text())["things"] if t["name"] == {thing!r})["whole"]
print(how({thing!r})); print("=="); print(make({thing!r}, whole)); print("=="); print(make({thing!r}, whole, into="made")); print("=="); print(check("made")); print("==")
assert {right!r} in whole
print(make({thing!r}, whole.replace({right!r}, {wrong!r}), into="wrong"))
""").split("==\n")
    assert out[0].startswith("Take this WHEN") and "It is right and whole" in out[1] and "Made and checked:" in out[2] and f"({thing}) is right" in out[3], out
    assert out[4].startswith("❌ Not made") and not (here / "wrong").exists(), out[4]


# ── the terminal ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_terminal_calls_the_same_three(here):
    run = lambda *a, **k: CliRunner().invoke(main, [*a], **k)
    assert run("how").output == how() + "\n" and run("how", "agent", "atoms").output == how("agent", "atoms") + "\n" and run("how", "soup").exit_code == 1
    (here / "plant.txt").write_text(PLANT, encoding="utf-8")
    made = run("make", "attention_chain", "plant.txt", "--into", "skills")
    assert made.exit_code == 0 and str(here.resolve() / "skills/look-at-the-plant/SKILL.md") in made.output
    assert run("make", "attention_chain", "-", input="[Look at] ⇒ |It|").exit_code == 1
    assert run("check", "skills").exit_code == 0 and run("make", "agent", "plant.txt", "--loud").exit_code == 2
