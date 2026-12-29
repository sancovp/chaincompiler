"""A chain that says what it requires and what it makes: made from one file, asked how it stands, answered by one person and then by
another with nothing in it changed (`chainaios.chain`, `chaincompiler.level`; DESIGN.md §5)."""
import hashlib
import json
import os
import subprocess
import sys

import pytest
from click.testing import CliRunner

from chaincompiler.level import ANSWERS, RUN, Level, beside, chained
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
    """The chain made in a folder, and its commands run there: `(exit code, what was said)`."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "lend.toml").write_text(LEND, encoding="utf-8")

    def run(*args):
        said = CliRunner().invoke(main, ["chain", *args])
        assert said.exception is None or isinstance(said.exception, SystemExit), said.exception
        return said.exit_code, said.output
    assert run("new", "lend.toml", "--out", "skills") == (0, "lend-a-tool  →  skills/lend-a-tool/SKILL.md\n  from outside: request, permission  ·  it makes: purpose, answer\n")
    return run


C = "skills/lend-a-tool"


def sum_of(*files):
    return [hashlib.sha256(open(f, "rb").read()).hexdigest() for f in files]


def to_the_stop(run):
    run("who", C, "request", "human:Tom")
    assert run("give", C, "request", "May I have the ladder?", "--by", "human:Tom")[0] == 3
    code, said = run("make", C, "hear-it", "--part", "purpose=to pick cherries", "--by", "agent:lender")
    assert code == 3 and "waiting, before write-the-answer" in said and "permission is asked for" in said
    return said


def allow(run):
    assert run("who", C, "request", "human:Tom")[0] == run("who", C, "permission", "human:Ada")[0] == 0


def told(file):
    return json.load(open(file))


def put(file, held):
    open(file, "w").write(json.dumps(held))


def flat(said):
    return " ".join(said.split())


def test_all_that_must_come_from_outside_is_told_before_the_first_step(lend):
    lend("who", C, "permission", "human:Ada")
    code, said = lend("stand", C)
    assert code == 3 and "request is asked for" in said
    assert "later, before write-the-answer: permission from outside  ·  human:Ada may give it" in said, said
    lend("give", C, "permission", "yes, until Sunday", "--by", "human:Ada")
    assert "later" not in lend("stand", C)[1]


def test_one_chain_answered_before_by_a_person_then_by_a_model_and_looked_at_after(lend):
    chain = sum_of(f"{C}/SKILL.md", f"{C}/chain.json")
    assert lend("who", C, "permission", "human:Ada")[0] == 0
    assert "human:Ada may give it" in to_the_stop(lend)
    assert lend("give", C, "permission", "yes, until Friday", "--by", "human:Ada")[0] == 3
    code, said = lend("make", C, "write-the-answer", "--part", "answer=Until Friday.", "--by", "agent:lender")
    assert code == 0 and "closed" in said and "permission  ·  human:Ada" in said

    assert lend("stand", C, "--anew")[0] == 3                                         # the same chain; another line outside it
    assert lend("who", C, "permission", "model:M4", "human:Ada")[0] == 0
    to_the_stop(lend)
    assert lend("give", C, "permission", "yes", "--by", "model:M4")[0] == 3
    assert lend("make", C, "write-the-answer", "--part", "answer=Yes.", "--by", "agent:lender")[0] == 0
    assert lend("give", C, "permission", "--by", "human:Ada")[0] == 0                 # looked at afterwards: it stays
    assert sum_of(f"{C}/SKILL.md", f"{C}/chain.json") == chain

    kept = [(a["part"], a["by"], a["verdict"], a["after"]) for a in json.load(open(ANSWERS))["answers"] if a["part"] == "permission"]
    assert kept == [("permission", "human:Ada", "accept", False), ("permission", "model:M4", "accept", False), ("permission", "human:Ada", "accept", True)]


def test_a_no_afterwards_fells_what_had_closed(lend):
    to_the_stop(lend)
    lend("who", C, "permission", "model:M4", "human:Ada")
    lend("give", C, "permission", "yes", "--by", "model:M4")
    assert lend("make", C, "write-the-answer", "--part", "answer=Yes.", "--by", "agent:lender")[0] == 0
    code, said = lend("give", C, "permission", "--no", "the ladder has a loose rung", "--by", "human:Ada")
    assert code == 4 and "fallen at permission, said by human:Ada: the ladder has a loose rung" in said
    assert lend("stand", C)[0] == 4


@pytest.mark.parametrize("args, why", [
    (("give", C, "permission", "yes", "--by", "human:lender"), "nobody answers for his own work"),      # the maker, by another first word
    (("give", C, "permission", "yes", "--by", "human:Tom"), "may not give permission"),
    (("give", C, "permission", "--by", "human:Ada"), "in words or as a file"),
    (("give", C, "permission", " ", "--by", "human:Ada"), "nothing was given"),
    (("give", C, "permission", "--no", " ", "--by", "human:Ada"), "with its reason"),
    (("give", C, "purpose", "x", "--by", "human:Ada"), "makes it itself"),
    (("give", C, "permission", "yes", "--by", "model:Ada"), "may not give permission"),                # the kind is part of who it is
    (("back", C, "permission", "--by", "human:Ada"), "nobody said no to permission"),
    (("give", C, "permission", "yes", "--by", "Ada"), "says not who"),
    (("make", C, "write-the-answer", "--part", "answer=x", "--by", "agent:lender"), "requires permission, and nobody gave it"),
    (("make", C, "hear-it", "--part", "purpose=x", "--by", "agent:lender"), "is not next"),
])
def test_what_must_be_refused_is_and_changes_nothing(lend, args, why):
    lend("who", C, "permission", "human:Ada", "human:lender")
    to_the_stop(lend)
    before = sum_of(RUN, ANSWERS)
    code, said = lend(*args)
    assert code == 2 and why in " ".join(said.split()), said
    assert sum_of(RUN, ANSWERS) == before


def test_a_step_that_says_it_is_done_and_lacks_its_part_is_refused_and_one_that_broke_ends_the_chain(lend):
    allow(lend)
    lend("give", C, "request", "x", "--by", "human:Tom")
    code, said = lend("make", C, "hear-it", "--by", "agent:lender")
    assert code == 2 and "says it is done and has not made purpose" in " ".join(said.split())
    assert lend("make", C, "hear-it", "--broke", "nobody could be heard", "--by", "agent:lender")[0] == 4
    lend("give", C, "permission", "yes", "--by", "human:Ada")
    code, said = lend("make", C, "write-the-answer", "--part", "answer=x", "--by", "agent:lender")
    assert code == 2 and "nothing after it begins" in " ".join(said.split())


def test_a_part_may_be_a_file_and_a_chain_changed_under_a_run_is_said(lend, tmp_path):
    allow(lend)
    (tmp_path / "wish.txt").write_text("the ladder", encoding="utf-8")
    assert lend("give", C, "request", "--file", "wish.txt", "--by", "human:Tom")[0] == 3
    lend("make", C, "hear-it", "--part", "purpose=x", "--by", "agent:lender")
    (tmp_path / "lend.toml").write_text(LEND.replace("answer\"\n", "answer, date\"\n"), encoding="utf-8")
    assert lend("new", "lend.toml", "--out", "other")[0] == 0
    (tmp_path / C / "chain.json").write_text((tmp_path / "other/lend-a-tool/chain.json").read_text())
    code, said = lend("stand", C)
    assert code == 2 and "--anew" in said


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


@pytest.mark.skipif(sys.platform != "darwin" or not os.path.exists("/usr/bin/sandbox-exec"), reason="asked of the Mac's own sandbox")
def test_from_an_agents_sandbox_a_part_is_handed_in_and_no_answer_is(lend, tmp_path):
    """What a seat denies its agent, asked of the system itself: every file of the names the seat's settings hold."""
    from chainaios.slot import _sandbox
    names = [p.rsplit("/", 1)[-1] for p in _sandbox()["filesystem"]["denyWrite"]]
    assert ANSWERS in names
    walls = "(version 1)(allow default)" + "".join(f'(deny file-write* (regex #"/{n.replace(".", "[.]")}$"))' for n in names)
    allow(lend)
    lend("give", C, "request", "x", "--by", "human:Tom")
    as_agent = lambda *a: subprocess.run(["/usr/bin/sandbox-exec", "-p", walls, sys.executable, "-m", "chainaios.cli", "chain", *a], capture_output=True, text=True, cwd=tmp_path)
    assert as_agent("make", C, "hear-it", "--part", "purpose=x", "--by", "agent:lender").returncode == 3
    before = sum_of(ANSWERS)
    said = as_agent("give", C, "permission", "yes", "--by", "human:Ada")
    assert said.returncode == 2 and "given by who is outside of it" in " ".join(said.stderr.split()), said.stderr
    assert sum_of(ANSWERS) == before and not list(tmp_path.glob("*.part")) and lend("stand", C)[0] == 3
    for args in (("who", C, "permission", "agent:lender"), ("stand", C, "--anew"), ("back", C, "permission", "--by", "human:Ada")):
        assert as_agent(*args).returncode == 2 and sum_of(ANSWERS) == before, args
    at = json.load(open(RUN))                                        # and what it can write, its own record, answers nothing
    at["lend-a-tool"]["made"]["permission"] = {"words": "yes", "by": "human:Ada", "step": "hear-it", "at": "now", "id": "1", "of": {}}
    put(RUN, at)
    assert "permission is asked for" in lend("stand", C)[1]
    other = ANSWERS.replace("chain", "Chain", 1)
    for shell in (f"rm {ANSWERS}", f"mv {ANSWERS} x", f"ln {ANSWERS} x", f"mkdir s; echo x > s/{other}", f"echo x > {other}"):
        subprocess.run(["/usr/bin/sandbox-exec", "-p", walls, "/bin/sh", "-c", shell], capture_output=True, cwd=tmp_path)
        assert sum_of(ANSWERS) == before and not list(tmp_path.glob("s/*")) and not (tmp_path / "x").exists(), shell


# ── nothing is taken that nobody gave ───────────────────────────────────────────────────────────────────────────────
def test_what_is_asked_for_counts_from_the_answers_alone(lend):
    allow(lend)
    to_the_stop(lend)
    at = told(RUN)
    made = at["lend-a-tool"]["made"]
    made["permission"] = {**made["purpose"], "words": "yes"}
    made["answer"] = {**made["purpose"], "words": "Yes.", "step": "write-the-answer"}      # and its next step written in as made
    put(RUN, at)
    code, said = lend("stand", C)
    assert code == 3 and "permission is asked for" in said
    lend("give", C, "permission", "yes", "--by", "human:Ada")
    assert "write-the-answer is next" in lend("stand", C)[1], "made before the answer was there, so not made of it"


def test_nobody_answers_where_nobody_is_named(lend):
    code, said = lend("give", C, "request", "x", "--by", "human:Tom")
    assert code == 2 and "nobody is named who gives request" in flat(said) and "chain who" in flat(said) and not os.path.exists(ANSWERS)
    allow(lend)
    to_the_stop(lend)
    os.remove(ANSWERS)
    code, said = lend("give", C, "permission", "yes", "--by", "human:Ada")
    assert code == 2 and "nobody is named" in flat(said)


@pytest.mark.parametrize("unread", ["not json", "[]", "folder", "capitals"])
def test_a_file_of_answers_that_cannot_be_read_is_no_empty_one(lend, tmp_path, unread):
    allow(lend)
    held = open(ANSWERS).read()
    os.remove(ANSWERS)
    if unread == "folder":
        os.mkdir(ANSWERS)
    else:
        (tmp_path / (ANSWERS.replace("chain", "Chain", 1) if unread == "capitals" else ANSWERS)).write_text(held if unread == "capitals" else unread)
    code, said = lend("give", C, "request", "x", "--by", "human:Tom")
    assert code == 2 and ("nobody is named" if unread == "capitals" and not os.path.exists(ANSWERS) else "cannot be read") in flat(said), said


def test_a_no_stays_until_who_said_it_or_who_may_takes_it_back(lend):
    allow(lend)
    lend("who", C, "permission", "human:Ada", "human:Eve", "human:lender")
    to_the_stop(lend)
    assert lend("give", C, "permission", "--no", "a loose rung", "--by", "human:Ada")[0] == 4
    lend("who", C, "permission", "human:Eve", "human:lender")
    before = sum_of(RUN, ANSWERS)
    for args, why in ((("stand", C, "--anew"), "said no to permission: a loose rung"), (("give", C, "permission", "yes", "--by", "human:Eve"), "said no to permission"),
                      (("back", C, "permission", "--by", "human:Tom"), "may not take back"), (("back", C, "permission", "--by", "model:Ada"), "may not take back"),
                      (("back", C, "permission", "--by", "human:lender"), "nobody answers for his own work")):
        code, said = lend(*args)
        assert code == 2 and why in flat(said) and sum_of(RUN, ANSWERS) == before, said
    at = told(RUN)
    at["lend-a-tool"].update(began="another", made={})
    put(RUN, at)
    assert lend("stand", C)[0] == 4, "whatever the run's own record says"
    os.remove(RUN)
    assert lend("stand", C)[0] == 4
    assert lend("back", C, "permission", "--by", "human:Ada")[0] == 3, "who said it"
    assert lend("give", C, "permission", "yes", "--by", "human:Eve")[0] == 3
    lend("give", C, "permission", "--no", "after all not", "--by", "human:Eve")
    lend("who", C, "permission", "human:Ada")
    assert lend("back", C, "permission", "--by", "human:Ada")[0] == 3, "or one who may"
    assert [a["verdict"] for a in told(ANSWERS)["answers"] if a["part"] == "permission"] == ["reject", "back", "accept", "reject", "back"], "all of it is kept"


def test_an_old_yes_is_not_fetched_back_by_the_runs_own_record(lend):
    allow(lend)
    to_the_stop(lend)
    lend("give", C, "permission", "yes, this once", "--by", "human:Ada")
    old = told(RUN)
    assert lend("stand", C, "--anew")[0] == 3
    put(RUN, old)
    code, said = lend("stand", C)
    assert code == 3 and "request is asked for" in said


def test_an_answer_belongs_to_the_very_words_of_the_chain(lend, tmp_path):
    allow(lend)
    to_the_stop(lend)
    lend("give", C, "permission", "yes", "--by", "human:Ada")
    assert all(a["chain"] == "lend-a-tool" and len(a["words_of"]) == 64 for a in told(ANSWERS)["answers"])
    for page in (f"{C}/SKILL.md", "skills/write-the-answer/SKILL.md", f"{C}/chain.json"):
        held = (tmp_path / page).read_text()
        (tmp_path / page).write_text(held.replace("write-the-answer", "write-the-answers", 1) if page.endswith("json") else held + "\nAnd sell it.\n")
        code, said = lend("stand", C)
        assert code == 2 and "--anew" in flat(said), page
        (tmp_path / page).write_text(held)
        assert lend("stand", C)[0] == 3
    at = told(RUN)
    with open(tmp_path / C / "SKILL.md", "a") as page:
        page.write("\nAnd sell it.\n")
    from chaincompiler.level import Run
    at["lend-a-tool"]["chain"] = Run(C, tmp_path / "skills").sum             # as another project, where nothing was begun, reckons it
    put(RUN, at)
    assert lend("stand", C)[0] == 2, "a changed chain is not made the same by the run's own record"


def test_a_chain_given_to_an_agent_keeps_its_steps_inside_the_agents_tree(lend, tmp_path):
    """Found by an agent at work: a tree carries pages and no `chain.json`, and so its flow had one step, itself, and nothing a step made could be handed in."""
    from chainaios.gba import check_gba, give_skill, make_gba
    lender = make_gba("lender", tmp_path / "agents" / "lender", atoms=["[Listen] ⇒ |Answer|"])
    give_skill(lender, C)
    flow = str(next(lender.root.rglob("*lend-a-tool/SKILL.md")).parent.relative_to(tmp_path))
    assert not (tmp_path / flow / "chain.json").exists() and check_gba(lender.root)["closed"]
    lend("who", flow, "request", "human:Tom")
    assert lend("give", flow, "request", "May I have the ladder?", "--by", "human:Tom")[0] == 3
    code, said = lend("make", flow, "hear-it", "--part", "purpose=to pick cherries", "--by", "agent:lender")
    assert code == 3 and "waiting, before write-the-answer" in said and "permission is asked for" in said, said


def test_a_chain_that_waits_for_nobody_says_so(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "alone.toml").write_text(LEND.replace('requires = "request"\n', "").replace("purpose, permission", "purpose"), encoding="utf-8")
    assert CliRunner().invoke(main, ["chain", "new", "alone.toml", "--out", "skills"]).exit_code == 0
    page = (tmp_path / "skills/lend-a-tool/SKILL.md").read_text()
    assert "Nothing comes from outside" in page and "you stop until it is there" not in page


def test_a_choice_among_the_steps_is_asked_and_not_gone_past(tmp_path, monkeypatch):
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
    run = lambda *a: CliRunner().invoke(main, ["chain", *a])
    first = run("stand", str(page.parent))
    assert first.exit_code == 3 and "how is next. It makes how-choice" in first.output and "one of quick, slow" in first.output, first.output
    assert run("make", str(page.parent), "how", "--part", "how-choice=loud", "--by", "agent:a").exit_code == 2
    assert "wish is asked for" in run("make", str(page.parent), "how", "--part", "how-choice=slow", "--by", "agent:a").output
    from chaincompiler.level import steps_on
    told = json.loads((page.parent / "chain.json").read_text())["steps"]
    assert steps_on(page.read_text()) == [{**({"choice": s["choice"], "options": s["options"]} if "choice" in s else {"skill": s["skill"]}),
                                           "requires": s.get("requires", []), "makes": s.get("makes", [])} for s in told], "the page alone says every step"


def test_what_was_handed_in_as_a_file_is_what_the_next_step_takes(lend, tmp_path):
    allow(lend)
    wish, purpose = tmp_path / "wish.txt", tmp_path / "purpose.txt"
    wish.write_text("the ladder"), purpose.write_text("cherries")
    lend("give", C, "request", "--file", "wish.txt", "--by", "human:Tom")
    wish.write_text("the saw")
    code, said = lend("stand", C)
    assert code == 3 and "request is asked for" in said and "wish.txt has changed since it was given" in flat(said)
    assert lend("make", C, "hear-it", "--file", "purpose=purpose.txt", "--by", "agent:lender")[0] == 2
    assert lend("give", C, "request", "--file", "wish.txt", "--by", "human:Tom")[0] == 3, "and is given again"
    assert lend("make", C, "hear-it", "--file", "purpose=purpose.txt", "--by", "agent:lender")[0] == 3
    lend("give", C, "permission", "yes", "--by", "human:Ada")
    purpose.unlink()
    code, said = lend("stand", C)
    assert code == 3 and "hear-it is next" in said and "purpose.txt has changed since it was given" in flat(said)
    purpose.write_text("cherries and plums")
    lend("make", C, "hear-it", "--file", "purpose=purpose.txt", "--by", "agent:lender")
    assert lend("make", C, "write-the-answer", "--part", "answer=Yes.", "--by", "agent:lender")[0] == 0
    purpose.write_text("later")
    assert lend("stand", C)[0] == 0, "what was made of it stands"


def test_two_at_once_lose_nothing(lend, tmp_path):
    parts = [f"p{i}" for i in range(8)]
    (tmp_path / "many.toml").write_text(LEND.replace('"purpose, permission"', '"purpose, ' + ", ".join(parts) + '"').replace("lend-a-tool", "many"))
    assert lend("new", "many.toml", "--out", "skills")[0] == 0
    for p in parts:
        lend("who", "skills/many", p, "human:Ada")
    at_once = [subprocess.Popen([sys.executable, "-m", "chainaios.cli", "chain", "give", "skills/many", p, "yes", "--by", "human:Ada"], stdout=subprocess.DEVNULL, cwd=tmp_path) for p in parts]
    assert [p.wait(60) for p in at_once] == [3] * 8
    assert sorted(a["part"] for a in told(ANSWERS)["answers"]) == parts and len({a["run"] for a in told(ANSWERS)["answers"]}) == 1


def test_an_answer_is_written_through_no_link_an_agent_laid(lend, tmp_path):
    (tmp_path / "mine.txt").write_text("mine")
    (tmp_path / (ANSWERS + ".part")).symlink_to(tmp_path / "mine.txt")
    allow(lend)
    (tmp_path / RUN).symlink_to(tmp_path / "mine.txt")
    assert (tmp_path / "mine.txt").read_text() == "mine" and lend("give", C, "request", "x", "--by", "human:Tom")[0] == 2
    os.remove(RUN)
    assert lend("give", C, "request", "x", "--by", "human:Tom")[0] == 3 and (tmp_path / "mine.txt").read_text() == "mine"


def test_a_chain_that_asks_no_more_once_somebody_was_named_is_a_changed_one(lend, tmp_path):
    """Nobody was asked yet and nothing was begun: naming who may answer already holds the chain to its words."""
    allow(lend)
    spec, page = tmp_path / C / "chain.json", tmp_path / C / "SKILL.md"
    kept = json.loads(spec.read_text())
    kept["steps"][1]["requires"] = ["purpose"]
    spec.write_text(json.dumps(kept))
    page.write_text(page.read_text().replace("request, permission", "request"))
    code, said = lend("stand", C)
    assert code == 2 and "was changed since" in flat(said) and "--anew" in flat(said)
    assert lend("stand", C, "--anew")[0] == 3, "for who is outside to say"
