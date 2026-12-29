"""What the late reviews of the agent tier found, each as a law: a refusal said in one line and leaving nothing behind,
one name for one node, a loop that stays a loop, a done-check that keeps what it finds, a record many write at once,
and a launcher that passes a request to end on to its agent (DESIGN.md §7 · §8 · §20)."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from click.testing import CliRunner

from chainaios import call_agent, check_gba, construct_language, list_aioses, make_gba, read_check, run_check, seat_agent, set_check
from chainaios.cli import main
from chainaios.gba import construct_into, load_gba, named_atoms, rebuild_gba
from chainaios.persona import Workflow, extract_workflow
from chainaios.record import MADE, record_aios
from test_made_agents_reach_the_record import roots, seated
from test_slot import world  # noqa: F401  (the fixture: a config folder, an agent, a stand-in claude)

CHAIN = "[Symptom] ⇒ [Repro] ⇒ |Localize|"


@pytest.fixture(autouse=True)
def no_real_agent(tmp_path, monkeypatch):
    """No test here reads or writes the user's own configuration, whatever agent is bound in it."""
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))


def run(*args) -> tuple[int, str]:
    """A command's exit and output; a command that dies of an exception it did not turn into a refusal fails here."""
    r = CliRunner().invoke(main, [str(a) for a in args])
    assert r.exception is None or isinstance(r.exception, SystemExit), f"{args[:2]} died of {r.exception!r}"
    return r.exit_code, r.output


# ── a refusal is one line, and leaves nothing ───────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("command, held", [
    (("gba", "new"), "triage"), (("gba", "hba"), "triage"), (("cog", "new"), "triage-generate")])
@pytest.mark.parametrize("chain, why", [("{held}=" + CHAIN, "already has a node"), ("not a chain", "not an attention chain")])
def test_a_make_that_is_refused_says_why_and_leaves_nothing(tmp_path, command, held, chain, why):
    place = tmp_path / "place"
    place.mkdir()
    code, out = run(*command, "triage", place / "made" / "on the way" / "agent", "-a", chain.format(held=held))
    assert code == 2 and why in out and list(place.iterdir()) == []


def test_a_refused_make_clears_an_empty_folder_and_never_one_that_held_something(tmp_path):
    empty, full = tmp_path / "empty", tmp_path / "full"
    empty.mkdir()
    full.mkdir()
    (full / "mine.txt").write_text("kept")
    for folder, why in ((empty, ValueError), (full, FileExistsError)):
        with pytest.raises(why):
            make_gba("triage", folder, atoms=["not a chain"])
    assert empty.is_dir() and list(empty.iterdir()) == []
    assert (full / "mine.txt").read_text() == "kept"


@pytest.mark.parametrize("command", [
    ("gba", "construct", "{}", "n", CHAIN), ("gba", "search", "{}", "q"), ("gba", "check", "{}"), ("gba", "rebuild", "{}"),
    ("gba", "mint", "{}", "n", CHAIN), ("aios", "choose", "{}", "n"), ("aios", "grade", "{}", "n", "o", "✅"),
    ("aios", "gap", "{}", "n", "w"), ("aios", "check", "{}"), ("aios", "show", "{}"), ("cog", "flow", "{}"),
    ("persona-step", "{}")])
def test_every_command_given_a_folder_that_holds_no_agent_says_so(tmp_path, command):
    code, out = run(*[a.format(tmp_path) for a in command])
    assert code == 1 and out.startswith("Error: ")


@pytest.mark.parametrize("command, name", [
    (("gba", "check", "{}"), "gba.json"), (("gba", "search", "{}", "q"), "gba.json"), (("aios", "show", "{}"), "aios.json"),
    (("aios", "check", "{}"), "aios.json"), (("cog", "flow", "{}"), "cog.json")])
@pytest.mark.parametrize("held", ["[]", "{ broken"])
def test_a_manifest_that_cannot_be_read_is_named(tmp_path, command, name, held):
    (tmp_path / name).write_text(held)
    code, out = run(*[a.format(tmp_path) for a in command])
    assert code == 1 and str(tmp_path / name) in out


def test_a_text_that_is_no_persona_program_is_refused_and_nothing_written(tmp_path):
    (tmp_path / "p.txt").write_text("junk\n")
    code, out = run("persona", tmp_path / "p.txt", "--out", tmp_path / "dist")
    assert code == 2 and "no persona program" in out and not (tmp_path / "dist").exists()


def test_a_place_no_agent_can_be_made_in_and_an_empty_check_are_refused_in_a_line(tmp_path):
    (tmp_path / "a-file").write_text("")
    assert run("gba", "new", "d", tmp_path / "a-file" / "x", "-a", CHAIN)[0] == 1
    assert run("done", "set", tmp_path, "")[0] == 2


# ── one name, one node ──────────────────────────────────────────────────────────────────────────────────────────────
def test_a_name_constructed_twice_is_refused_named_chains_or_not(tmp_path):
    g = make_gba("triage", tmp_path / "agent", atoms=["sev=" + CHAIN])
    construct_into(g, "rollback", ["[Change] ⇒ [Blast] ⇒ |Revert|"])
    before = g.manifest.read_text()
    for atoms in (["[Zed] ⇒ |Zz|"], ["redo=[Zed] ⇒ |Zz|"]):
        with pytest.raises(ValueError, match="rollback-cor"):
            construct_into(g, "rollback", atoms)
    with pytest.raises(ValueError, match="'sev-attention'|already has a node"):
        construct_into(g, "other", ["rollback-attention=[Zed] ⇒ |Zz|"])
    assert g.manifest.read_text() == before and check_gba(g.root)["closed"]


def test_an_agent_made_again_in_its_folder_takes_the_names_it_had(tmp_path):
    # the bodies of the first make are still beside it: what the agent holds is what its tree names, not every folder
    for _ in range(2):
        g = make_gba("triage", tmp_path / "agent", atoms=["sev=" + CHAIN])
        construct_into(g, "rollback", ["undo=[Change] ⇒ |Revert|"])
        assert check_gba(g.root)["closed"]


def test_seats_of_one_name_are_refused_before_anything_is_written(tmp_path):
    from corcc.notation import EINSTEIN, FEYNMAN
    g = make_gba("triage", tmp_path / "agent", atoms=["sev=" + CHAIN])
    before = g.manifest.read_text()
    for seats in ([EINSTEIN, EINSTEIN], [FEYNMAN, EINSTEIN, FEYNMAN]):
        with pytest.raises(ValueError, match="cannot seat the persona"):
            make_gba("triage", g.root, atoms=[CHAIN], seats=seats)
    with pytest.raises(ValueError, match="cannot seat the persona"):
        make_gba("triage", g.root, atoms=["thinklikeeinstein=" + CHAIN], seats=[EINSTEIN])
    assert g.manifest.read_text() == before
    assert make_gba("triage", g.root, atoms=[CHAIN], seats=[EINSTEIN, FEYNMAN]).closed


def test_only_what_the_tree_names_is_held(tmp_path):
    g = make_gba("triage", tmp_path / "agent", atoms=["sev=" + CHAIN])
    construct_into(g, "extra", ["loop=[A] ⇒ |B|"])                     # the loop's own node is triage-loop
    assert check_gba(g.root)["closed"]


def test_an_assignment_is_no_named_chain():
    for text in ("x = 1 ⇒ |B|", "x = A ⇒ |B|", "x == [A] ⇒ |B|", "x = +1 ⇒ |B|", 'x = "1" ⇒ |B|',
                 "x = .5 ⇒ |B|"):       # read as a chain named x, it would lose its first term
        with pytest.raises(ValueError, match="cannot read the name"):
            named_atoms("d", [text])
    assert named_atoms("d", ["x = |B|", "[A] ⇒ |B|"]) == {"x": "|B|", "d-attention": "[A] ⇒ |B|"}
    glyphs = ["n=🧭[A] ⇒ |B|", "m={a} ⇒ |B|"]                            # what opens with a glyph or a brace is no assignment
    assert named_atoms("d", glyphs) == {"n": "🧭[A] ⇒ |B|", "m": "{a} ⇒ |B|"}
    with pytest.raises(ValueError, match="already has a node"):       # an unnamed chain's name is checked too
        named_atoms("d", ["[A] ⇒ |B|"], taken=("d-attention",))


# ── a step marked 🔁 is a loop ───────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("text, back_to", [
    ("⚙️0) a\n⚙️2)🔁:{⚙️1-⚙️2}.\n⚙️3) end\n", "2"),               # no step 1: the range's first step there is
    ("⚙️1) a\n⚙️2.5) b\n⚙️3)🔁:{⚙️2-⚙️3}.\n⚙️4) end\n", "2.5"),
    ("⚙️4.9) a\n⚙️4.10) b\n⚙️5)🔁:{⚙️4.95-⚙️5}.\n⚙️6) end\n", "5"),  # 4.95 is past 4.10, as the parts of a number
    ("⚙️0) a\n⚙️1)🔁:{⚙️7-⚙️9}.\n⚙️2) end\n", "0"),               # a range past the loop itself: the whole workflow
    ("⚙️1) a\n⚙️2)🔁:{⚙️3-⚙️3}.\n⚙️3) end\n", "1"),               # a range naming the terminal step never leads on to it
    ("⚙️1) a\n⚙️2) b\n⚙️3)🔁:{⚙️4-⚙️5}.\n⚙️4) end\n", "1")])
def test_a_loop_whose_range_names_no_step_is_still_a_loop(text, back_to):
    walk = Workflow(extract_workflow(text))
    while "🔁" not in walk.current["ctrl"]:
        walk.advance()
    with pytest.raises(ValueError, match="whole round"):
        walk.advance(confirm=True)
    assert walk.advance()["step"] == back_to and walk.rounds == 1


# ── the done-check keeps what it finds ──────────────────────────────────────────────────────────────────────────────
def test_an_unreadable_check_is_answered_and_left_as_it_stands(tmp_path):
    kept = tmp_path / ".chaincompiler-done.json"
    kept.write_text("not json at all")
    code, out = run("done", "check", tmp_path)
    assert code == 1 and "cannot be read" in out
    assert run_check(tmp_path, check=["true"])["done"] is True
    assert kept.read_text() == "not json at all"


def test_a_check_the_agent_deleted_is_written_again_with_its_task(tmp_path):
    set_check(tmp_path, ["false"], task="the task")
    (tmp_path / ".chaincompiler-done.json").unlink()
    assert run_check(tmp_path, check=["false"], task="the task")["done"] is False
    assert read_check(tmp_path)["task"] == "the task" and read_check(tmp_path)["check"] == ["false"]


def test_a_run_of_another_command_than_the_file_holds_says_which(tmp_path):
    set_check(tmp_path, ["true"])
    run_check(tmp_path, check=["false"])
    run_check(tmp_path)
    assert [r.get("check") for r in read_check(tmp_path)["runs"]] == [["false"], None]


@pytest.mark.parametrize("args, check, task", [
    (("{p}", "./check.sh", "--task", "x"), ["./check.sh", "--task", "x"], ""),
    (("{p}", "--task", "t", "./check.sh", "--task", "x"), ["./check.sh", "--task", "x"], "t"),
    (("--task=t", "{p}", "./check.sh", "--", "-v"), ["./check.sh", "--", "-v"], "t"),
    (("{p}", "--task", "t", "--", "./check.sh", "--task=x"), ["./check.sh", "--task=x"], "t")])
def test_an_option_after_the_checks_first_word_is_the_checks_own(tmp_path, args, check, task):
    code, out = run("done", "set", *[a.format(p=tmp_path) for a in args])
    assert code == 0, out
    assert (read_check(tmp_path)["check"], read_check(tmp_path)["task"]) == (check, task)


# ── the record ──────────────────────────────────────────────────────────────────────────────────────────────────────
def folders(tmp_path: Path, n: int) -> list[Path]:
    made = [tmp_path / f"a{i:02}" for i in range(n)]
    for f in made:
        f.mkdir()
        (f / "aios.json").write_text("{}\n")
    return made


def test_agents_recorded_at_the_same_time_are_all_on_the_record(tmp_path):
    record, made = tmp_path / "record.json", folders(tmp_path, 40)
    with ThreadPoolExecutor(16) as pool:
        list(pool.map(lambda f: record_aios(f, domain=f.name, path=record), made))
    assert roots(record) == [str(f.resolve()) for f in made]


def test_programs_recording_at_the_same_time_lose_no_row(tmp_path):
    record, made = tmp_path / "record.json", folders(tmp_path, 24)
    go = ("import sys; from chainaios.record import record_aios\n"
          "for f in sys.argv[2:]: record_aios(f, domain=f[-3:], path=sys.argv[1])")
    writers = [subprocess.Popen([sys.executable, "-c", go, str(record), *map(str, made[i::4])]) for i in range(4)]
    seen = []
    while any(w.poll() is None for w in writers):               # a reader meanwhile never finds a part of it
        if record.exists():
            seen.append(len(json.loads(record.read_text())))
    assert [w.returncode for w in writers] == [0] * 4 and len(roots(record)) == 24
    assert seen == sorted(seen)


def test_a_write_loses_nothing_the_file_held(tmp_path):
    record, (one, two) = tmp_path / "record.json", folders(tmp_path, 2)
    foreign = [{"root": 7, "note": "another program's"}, "text"]
    record.write_text(json.dumps([{"name": "one", "domain": "one", "root": str(one), "colour": "red"}, *foreign]))
    record_aios(two, domain="two", path=record)
    rows = json.loads(record.read_text())
    assert rows[0]["colour"] == "red" and rows[1]["root"] == str(two.resolve()) and rows[2:] == foreign
    assert [r["name"] for r in list_aioses(path=record)] == ["one", "two"]
    for broken in ("{ broken", '{"root": "x"}'):                # a file that is no record is put aside, never written over
        record.write_text(broken)
        record_aios(two, domain="two", path=record)
        assert roots(record) == [str(two.resolve())]
    assert (tmp_path / "record.json.unread").read_text() == "{ broken"
    assert (tmp_path / "record.json.unread-2").read_text() == '{"root": "x"}'


def test_a_row_written_again_keeps_what_another_program_put_in_it(tmp_path):
    record, (one,) = tmp_path / "record.json", folders(tmp_path, 1)
    record.write_text(json.dumps([{"name": "old", "domain": "old", "root": str(one.resolve()), "colour": "red"}]))
    record_aios(one, domain="new", path=record)
    (row,) = json.loads(record.read_text())
    assert row["colour"] == "red" and row["domain"] == row["name"] == "new"


def test_a_record_kept_nowhere_and_one_whose_folder_takes_no_new_file(tmp_path):
    (one,) = folders(tmp_path, 1)
    record_aios(one, domain="one", path=Path("/dev/null"))
    assert not Path("/dev/null").is_file()
    shut = tmp_path / "shut"
    shut.mkdir()
    (shut / "record.json").write_text("[]")
    shut.chmod(0o500)
    try:
        record_aios(one, domain="one", path=shut / "record.json")
        assert roots(shut / "record.json") == [str(one.resolve())]
    finally:
        shut.chmod(0o700)


def test_a_record_kept_behind_a_link_is_written_behind_it(tmp_path):
    (one,) = folders(tmp_path, 1)
    real, link = tmp_path / "real.json", tmp_path / "link.json"
    real.write_text("[]")
    real.chmod(0o600)
    link.symlink_to(real)
    record_aios(one, domain="one", path=link)
    assert link.is_symlink() and roots(real) == [str(one.resolve())] and real.stat().st_mode & 0o777 == 0o600


def test_the_command_says_why_a_record_was_not_carried(tmp_path, monkeypatch):
    source, blocker = tmp_path / MADE, tmp_path / "a-file"
    (one,) = folders(tmp_path, 1)
    assert run("agent", "record", tmp_path / "no-such-file.json")[0] == 2
    for broken in ("{ broken", '{"root": "x"}'):
        source.write_text(broken)
        code, out = run("agent", "record", source)
        assert code == 1 and str(source) in out
    source.write_text(json.dumps([{"name": "one", "root": str(one)}]))
    blocker.write_text("")
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(blocker / "record.json"))
    code, out = run("agent", "record", source)
    assert code == 1 and "could not be written" in out and str(blocker) in out


# ── the seat ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_an_agent_made_again_in_a_run_is_in_its_report(tmp_path, monkeypatch):
    folder, user, tmp = seated(tmp_path, monkeypatch)
    made = tmp / "project" / "made"
    fake = tmp / "bin" / "claude"
    fake.write_text(fake.read_text().replace('"root": "%s/made"}', '"root": "%s/made", "at": "\'"$(date +%s)$$"\'"}'))
    assert call_agent("make one", project=tmp / "project")["agents_made"] == [str(made)]
    assert call_agent("make it again", project=tmp / "project")["agents_made"] == [str(made)]
    fake.write_text(f"#!/bin/sh\n[ \"$1\" != --version ] || exec echo 2.1.358\nprintf '{{\"type\":\"result\",\"subtype\":\"success\",\"result\":\"done\"}}\\n'\n")
    assert call_agent("make nothing", project=tmp / "project")["agents_made"] == []


def test_a_call_and_the_launcher_say_when_the_users_record_could_not_take_the_agents(tmp_path, monkeypatch):
    folder, user, tmp = seated(tmp_path, monkeypatch)
    blocker = tmp / "a-file"
    blocker.write_text("")
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(blocker / "record.json"))
    rep = call_agent("make one", project=tmp / "project")
    assert rep["ok"] and rep["agents_made"] == [str(tmp / "project" / "made")] and rep["record_error"]
    r = subprocess.run([str(folder.parent / "run-maker"), "-p", "x"], capture_output=True, text=True,
                       env={**os.environ, "CHAINCOMPILER_PROJECT": str(tmp / "project")})
    assert r.returncode == 0 and "not on your record" in r.stderr and str(folder / "kb" / MADE) in r.stderr


def a_waiting_agent(tmp: Path, folder: Path, body: str) -> Path:
    """The stand-in `claude` as a program that says it has begun, then waits; `body` is what it does when asked to end."""
    ready = tmp / "ready"
    (tmp / "project").mkdir()
    (tmp / "bin" / "claude").write_text(f"""#!{sys.executable}
import json, os, signal, sys, time
if "--version" in sys.argv: print("2.1.358 (Claude Code)"); raise SystemExit
def ended(number, frame):
    open({str(tmp / 'heard')!r}, "a").write(signal.Signals(number).name + "\\n")
    {body}
for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP): signal.signal(s, ended)
json.dump([{{"name": "made", "root": {str(tmp / 'prepared' / 'made')!r}}}], open(os.environ["CHAINCOMPILER_AIOS_RECORD"], "w"))
open({str(ready)!r}, "w").write("")
end = time.time() + 60
while time.time() < end: time.sleep(0.05)
""")
    return ready


def until(there, seconds: float = 40) -> None:
    end = time.time() + seconds
    while not there():
        assert time.time() < end, "it never came"
        time.sleep(0.05)


@pytest.fixture
def heeds_an_interrupt():
    """A shell starts what it runs in the background deaf to an interrupt, and every program inherits that: a launcher
    started from a test run that is one could never be sent it."""
    before = signal.signal(signal.SIGINT, signal.default_int_handler)
    yield
    signal.signal(signal.SIGINT, before)


@pytest.mark.parametrize("sent, heard", [("SIGTERM", "SIGTERM"), ("SIGINT", "SIGTERM"), ("SIGHUP", "SIGHUP")])
def test_a_request_to_end_sent_to_the_launcher_alone_reaches_the_agent_and_its_makes_the_record(tmp_path, monkeypatch,
                                                                                                heeds_an_interrupt, sent, heard):
    folder, user, tmp = seated(tmp_path, monkeypatch)
    ready = a_waiting_agent(tmp, folder, "sys.exit(7)")
    p = subprocess.Popen([str(folder.parent / "run-maker")], start_new_session=True, stdin=subprocess.DEVNULL,
                         env={**os.environ, "CHAINCOMPILER_PROJECT": str(tmp / "project")})
    until(ready.exists)
    p.send_signal(getattr(signal, sent))                          # the launcher alone, not its group
    assert p.wait(timeout=30) == 7, "the agent's own exit"
    assert (tmp / "heard").read_text().split() == [heard]
    assert roots(user) == [str(tmp / "prepared" / "made")]


def test_the_launcher_waits_on_for_an_agent_that_finishes_what_it_was_doing(tmp_path, monkeypatch):
    folder, user, tmp = seated(tmp_path, monkeypatch)
    ready = a_waiting_agent(tmp, folder, "time.sleep(1.5); open(%r, 'w').write(''); sys.exit(0)" % str(tmp / "finished"))
    p = subprocess.Popen([str(folder.parent / "run-maker")], start_new_session=True, stdin=subprocess.DEVNULL,
                         env={**os.environ, "CHAINCOMPILER_PROJECT": str(tmp / "project")})
    until(ready.exists)
    p.send_signal(signal.SIGTERM)
    assert p.wait(timeout=30) == 0 and (tmp / "finished").exists()


def test_the_agent_is_handed_what_the_launcher_is_given_to_read(tmp_path, monkeypatch):
    folder, user, tmp = seated(tmp_path, monkeypatch)
    (tmp / "project").mkdir()
    (tmp / "bin" / "claude").write_text(f"#!{sys.executable}\nimport sys\nif \"--version\" in sys.argv: print(\"2.1.358 (Claude Code)\"); raise SystemExit\nopen({str(tmp / 'got')!r}, 'w').write(input())\n")
    subprocess.run([str(folder.parent / "run-maker")], input="piped\n", text=True, timeout=40,
                   env={**os.environ, "CHAINCOMPILER_PROJECT": str(tmp / "project")})
    assert (tmp / "got").read_text() == "piped"
    (tmp / "bin" / "claude").write_text(f"#!{sys.executable}\nimport sys\nif \"--version\" in sys.argv: print(\"2.1.358 (Claude Code)\"); raise SystemExit\nopen({str(tmp / 'got')!r}, 'w').write(repr(sys.stdin.read()))\n")
    closed = subprocess.run(["/bin/sh", "-c", '"$0" <&-', str(folder.parent / "run-maker")], capture_output=True, text=True,
                            timeout=40, env={**os.environ, "CHAINCOMPILER_PROJECT": str(tmp / "project")})
    assert closed.returncode == 0 and (tmp / "got").read_text() == "''", closed.stderr


@pytest.mark.parametrize("keys, heard", [(b"typed\n", "typed"), (b"\x03", "interrupted")])
def test_at_a_terminal_the_agent_hears_what_is_typed_and_its_makes_reach_the_record(tmp_path, monkeypatch, heeds_an_interrupt,
                                                                                    keys, heard):
    folder, user, tmp = seated(tmp_path, monkeypatch)
    (tmp / "project").mkdir()
    row = json.dumps([{"name": "made", "root": str(tmp / "prepared" / "made")}])
    (tmp / "bin" / "claude").write_text(f"""#!{sys.executable}
import os, sys
if "--version" in sys.argv: print("2.1.358 (Claude Code)"); raise SystemExit
open(os.environ["CHAINCOMPILER_AIOS_RECORD"], "w").write({row!r})
open({str(tmp / 'ready')!r}, "w").write("")
try: got = input() if sys.stdin.isatty() else "no terminal"
except KeyboardInterrupt: got = "interrupted"
open({str(tmp / 'got')!r}, "w").write(got)
""")
    ours, theirs = os.openpty()
    own = "import fcntl, os, sys, termios; os.setsid(); fcntl.ioctl(0, termios.TIOCSCTTY, 0); os.execv(sys.argv[1], sys.argv[1:])"
    p = subprocess.Popen([sys.executable, "-c", own, str(folder.parent / "run-maker")], stdin=theirs, stdout=theirs,
                         stderr=theirs, env={**os.environ, "CHAINCOMPILER_PROJECT": str(tmp / "project")})
    os.close(theirs)

    def screen():                                       # a terminal nobody reads holds back whoever writes to it
        try:
            while os.read(ours, 1000):
                pass
        except OSError:
            pass
    threading.Thread(target=screen, daemon=True).start()
    until((tmp / "ready").exists)
    time.sleep(0.3)
    os.write(ours, keys)
    assert p.wait(timeout=40) == 0 and (tmp / "got").read_text() == heard
    assert roots(user) == [str(tmp / "prepared" / "made")]


def test_a_call_past_its_timeout_returns_as_soon_as_the_agent_ends(tmp_path, monkeypatch):
    folder, user, tmp = seated(tmp_path, monkeypatch)
    a_waiting_agent(tmp, folder, "sys.exit(0)")
    began = time.time()
    rep = call_agent("wait", project=tmp / "project", timeout=6)
    assert rep["exit"] == "timeout" and time.time() - began < 6 + 9       # not the ten seconds a deaf agent is given
    assert roots(user) == [str(tmp / "prepared" / "made")]


def test_a_chain_whose_focus_no_door_reads_is_refused_in_one_line_and_nothing_made(tmp_path):
    for focus in ("Root Cause", "Root-Cause", "Étape"):
        code, out = run("gba", "new", "t", tmp_path / "a", "-a", f"[{focus}] ⇒ |Fix|")
        assert code == 2 and "one word" in out and "Traceback" not in out and not (tmp_path / "a").exists(), out


def test_a_chain_wrapped_over_two_lines_makes_the_agent_one_line_would(tmp_path):
    code, out = run("gba", "new", "w", tmp_path / "a", "-a", "[Diff] ⇒ [Risk] ⇒\n|Understood|")
    assert code == 0 and "closed=True" in run("gba", "check", tmp_path / "a")[1], out


def test_a_chain_that_would_approve_itself_is_refused_by_every_maker(tmp_path):
    """A language made from the one chain it is to judge has that chain's own fault for its shape."""
    for n, bad in enumerate(("[A] ⇒ [B] |C|", "[A] ⇒ |C| then stop")):
        code, out = run("gba", "new", "t", tmp_path / f"a{n}", "-a", f"x={bad}")
        assert code == 2 and "not an attention chain" in out and not (tmp_path / f"a{n}").exists(), out
        with pytest.raises(ValueError):
            construct_language("t", ac_chain=bad, db=str(tmp_path / f"{n}.db"), skills_dir=str(tmp_path / f"s{n}"),
                               out_dir=str(tmp_path / f"o{n}"))
        assert not (tmp_path / f"s{n}").exists() and not (tmp_path / f"o{n}").exists()


def test_a_rebuild_whose_registry_cannot_be_written_keeps_the_trust_it_held(tmp_path, monkeypatch):
    from ccmarket import load_registry, promote
    from ccmarket.onewriter import one_writer
    agent = make_gba("triage", tmp_path / "agent", atoms=["[Frame] ⇒ [Test] ⇒ |Close|"], record=False).root
    promote(agent / "registry.json", "agent", by="a maintainer")
    held = (agent / "registry.json").read_bytes()
    monkeypatch.setattr("ccmarket.onewriter.WAIT", 0.2)
    with one_writer(agent / "registry.json"):                   # another program keeps the folder locked
        with pytest.raises(TimeoutError):
            rebuild_gba(agent)
    assert (agent / "registry.json").read_bytes() == held
    rebuild_gba(agent)
    trust = {e["name"]: e["trust"] for e in load_registry(agent / "registry.json")["entries"]}
    assert trust.pop("agent") == "verified" and set(trust.values()) == {"unverified"}
