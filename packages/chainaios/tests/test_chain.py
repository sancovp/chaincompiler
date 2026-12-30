"""A chain that says what it requires and what it makes: made from one file, and its page says where to stop and ask. Nothing is kept of how
far one is (`chainaios.chain`, `chaincompiler.level`; DESIGN.md §0, §5)."""
import json

import pytest
from click.testing import CliRunner

from chaincompiler.level import Level, beside, chained
from chainaios.cli import main

LEND = '''
name = "lend-a-tool"
description = "WHEN somebody asks to borrow a tool, hear what it is for, have it allowed, and answer."
result = "TheAnswerIsWritten"

[step.hear-it]
chain = "[ListenToTheRequest] ⇒ [AskWhatItIsFor] ⇒ |SayWhatIsAsked|"
requires = "request"
makes = "purpose"

[step.write-the-answer]
chain = "[ReadWhatWasAllowed] ⇒ [ChooseTheWords] ⇒ |WriteTheAnswer|"
requires = "purpose, permission"
makes = "answer"
'''


@pytest.fixture()
def lend(tmp_path, monkeypatch):
    """The chain made in a folder: its page."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "lend.toml").write_text(LEND, encoding="utf-8")
    said = CliRunner().invoke(main, ["chain", "new", "lend.toml", "--out", "skills"])
    assert (said.exit_code, said.output) == (0, "lend-a-tool  →  skills/lend-a-tool/SKILL.md\n  from outside: request, permission  ·  it makes: purpose, answer\n")
    return tmp_path / "skills" / "lend-a-tool" / "SKILL.md"


def test_its_page_says_each_step_and_to_stop_and_ask(lend):
    page = " ".join(lend.read_text(encoding="utf-8").split())
    assert "1. `hear-it` requires request and makes purpose." in page and "2. `write-the-answer` requires purpose, permission and makes answer." in page
    assert "From outside comes: request, permission. **You never give that yourself.**" in page and "stop and ask the person you work for" in page
    assert "If nobody is there, end, and say what you are waiting for." in page and "Where a step breaks, go no further" in page


def test_no_page_sends_its_reader_to_a_command(lend):
    """A chain shapes how somebody thinks or writes, and no program holds how far he is."""
    for page in lend.parent.parent.rglob("SKILL.md"):
        assert "chaincompiler" not in page.read_text(encoding="utf-8"), page


@pytest.mark.parametrize("typed", [["stand", "skills/lend-a-tool"], ["stand", "skills/lend-a-tool", "--anew"], ["who", "skills/lend-a-tool", "request", "human:Tom"],
                                   ["make", "skills/lend-a-tool", "hear-it", "--part", "purpose=cherries", "--by", "agent:a"],
                                   ["give", "skills/lend-a-tool", "request", "a ladder", "--by", "human:Tom"], ["back", "skills/lend-a-tool", "request", "--by", "human:Tom"],
                                   ["stand", "--help"]])
def test_a_word_that_kept_a_run_is_gone_and_says_what_to_do(lend, tmp_path, typed):
    before = sorted(tmp_path.rglob("*"))
    said = CliRunner().invoke(main, ["chain", *typed])
    flat = " ".join(said.output.split())
    assert said.exit_code == 2 and f"`chain {typed[0]}` is gone since 0.8.22, and nothing was done" in flat and "stop and ask them" in flat and "make it again" in flat
    assert sorted(tmp_path.rglob("*")) == before
    assert typed[0] + " " not in CliRunner().invoke(main, ["chain", "--help"]).output.split("Commands:")[1]


@pytest.mark.parametrize("change, why", [
    (('makes = "purpose"', 'makes = "purpose, request"'), "requires and makes request"),
    (('requires = "request"', 'requires = "answer"'), "which only write-the-answer makes, after it"),
    (('makes = "answer"', 'makes = "purpose"'), "requires and makes purpose"),
    (('requires = "purpose, permission"\nmakes = "answer"', 'requires = "permission"\nmakes = "purpose"'), "one name is one thing"),
    (('makes = "answer"', 'makes = "the Answer"'), "small letters"),
    (('makes = ', 'gives = '), "means nothing"),
    (('result = "TheAnswerIsWritten"', ''), "`result` is not given"),
])
def test_a_file_that_tells_no_chain_says_why_and_leaves_nothing(tmp_path, monkeypatch, change, why):
    monkeypatch.chdir(tmp_path)
    assert change[0] in LEND
    (tmp_path / "lend.toml").write_text(LEND.replace(*change), encoding="utf-8")
    said = CliRunner().invoke(main, ["chain", "new", "lend.toml", "--out", "skills"])
    assert said.exit_code == 2 and why in " ".join(said.output.split()), said.output
    assert not (tmp_path / "skills").exists()


def test_a_chain_that_says_nothing_of_it_is_the_page_it_was(tmp_path):
    import accc
    import sccc
    accc.package("look", "[LookAtIt] ⇒ |SayWhatItIs|", out_dir=str(tmp_path))
    page = sccc.package("just-look", "[ac:look] ⇒ |Seen|", out_dir=str(tmp_path), skills_dir=str(tmp_path))
    assert "requires" not in page.read_text() and "requires" not in (page.parent / "chain.json").read_text()


def test_side_by_side_each_open_end_is_named():
    a, b = Level.told("a", "wish", "page"), Level.told("b", "page, yes", "book")
    assert beside([a, b]) == {"unmade": {"wish": ["a"], "yes": ["b"]}, "unrequired": {"book": ["b"]}}
    assert chained("both", [a, b]) == Level("both", ("wish", "yes"), ("page", "book"))


def test_a_chain_given_to_an_agent_keeps_its_steps_on_its_page(lend, tmp_path):
    """A tree carries pages and no `chain.json`, so there the page alone says every step, and where to stop."""
    from chainaios.gba import check_gba, give_skill, make_gba
    lender = make_gba("lender", tmp_path / "agents" / "lender", atoms=["[Listen] ⇒ |Answer|"])
    give_skill(lender, "skills/lend-a-tool")
    page = next(lender.root.rglob("*lend-a-tool/SKILL.md"))
    assert not (page.parent / "chain.json").exists() and check_gba(lender.root)["closed"]
    said = page.read_text(encoding="utf-8")
    assert "1. `hear-it` requires request and makes purpose." in said and "stop and ask the person you work" in said


def test_a_chain_that_waits_for_nobody_says_so(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "alone.toml").write_text(LEND.replace('requires = "request"\n', "").replace("purpose, permission", "purpose"), encoding="utf-8")
    assert CliRunner().invoke(main, ["chain", "new", "alone.toml", "--out", "skills"]).exit_code == 0
    page = (tmp_path / "skills/lend-a-tool/SKILL.md").read_text()
    assert "Nothing comes from outside" in page and "stop and ask" not in page


def test_a_choice_among_the_steps_names_what_it_chooses_from(tmp_path, monkeypatch):
    import accc
    import sccc
    monkeypatch.chdir(tmp_path)
    accc.package("ask", "[Ask] ⇒ |Told|", out_dir="skills", requires=["wish"], makes=["page"])
    node = tmp_path / "skills" / "how"
    accc.package("quick", "[Do] ⇒ |Done|", out_dir=str(node / ".claude" / "skills"))
    accc.package("slow", "[Think] ⇒ |Done|", out_dir=str(node / ".claude" / "skills"))
    accc.package("how", "[Choose] ⇒ |Chosen|", out_dir=str(tmp_path / "skills"))
    monkeypatch.setitem(sccc.package.__globals__, "_choice_node", lambda ref, where: {"coord": "0.1", "options": ["quick", "slow"], "folder": str(node)})
    page = sccc.package("make-it", "[choice:how] ⇒ [skill:ask] ⇒ |Made|", out_dir="skills", skills_dir="skills")
    assert "1. `how` (one of `quick`, `slow`) requires nothing and makes how-choice." in page.read_text()
    assert json.loads((page.parent / "chain.json").read_text())["steps"][0]["makes"] == ["how-choice"]
