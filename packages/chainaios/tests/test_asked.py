"""Which model a call asks and where, and how it stands: with a stand-in `claude` that writes down what it was given and says
the events a real one said (Claude Code 2.1.358, seen on 2026-12-27)."""
from __future__ import annotations

import fcntl
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest
from click.testing import CliRunner

from chainaios import Refused, call_agent, make_gba, seat_agent
from chainaios.asked import hide
from chainaios.cli import main
from chainaios.slot import state

INIT = {"type": "system", "subtype": "init", "model": "asked-one"}
OK = {"type": "result", "subtype": "success", "is_error": False, "result": "done", "permission_denials": []}


def says(model, error=None, parent=None):
    return {"type": "assistant", "error": error, "parent_tool_use_id": parent, "message": {"model": model, "content": []}}


def fails(why, error):
    return [INIT, says("<synthetic>", error), {"type": "result", "subtype": "success", "is_error": True, "result": why}]


@pytest.fixture
def world(tmp_path: Path, monkeypatch):
    for k in list(os.environ):
        if k.startswith(("ANTHROPIC_", "CLAUDE_CODE_USE", "AWS_")):
            monkeypatch.delenv(k)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))
    g = make_gba("triage", tmp_path / "agents" / "triage", atoms=["[Symptom] ⇒ |Localize|"])
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "claude"
    fake.write_text(f'''#!{sys.executable}
import json, os, sys, time
if sys.argv[1:] == ["--version"]:
    sys.exit(print("2.1.358 (Claude Code)"))
def there(n):
    try: return os.fstat(n).st_ino == os.stat({str(tmp_path / "agents" / ".triage.calls" / ".lock")!r}).st_ino
    except OSError: return False
here = os.path.dirname(os.path.abspath(__file__))
json.dump({{"argv": sys.argv[1:], "env": dict(os.environ), "group": os.getpgid(0), "held": [n for n in range(3, 64) if there(n)]}}, open(here + "/given.json", "w"))
said = json.load(open(here + "/says.json"))
if said.get("child"):                       # it goes on when this has ended, holding what this was given to write in
    import subprocess
    subprocess.Popen([sys.executable, "-c", "import time; time.sleep(1.5); print(%r, flush=True); open(%r, 'w').close()" % (said["child"], here + "/child-wrote")])
for ev in said["events"]:
    print(ev if isinstance(ev, str) else json.dumps(ev), flush=True)
open(here + "/said", "w").close()
time.sleep(said["sleep"])
sys.exit(said["exit"])
''')
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    seat_agent(g.root)

    class World:
        root, tmp = g.root, tmp_path
        given = property(lambda self: json.loads((bin_dir / "given.json").read_text()))
        said = bin_dir / "said"

        def will(self, *events, exit=0, sleep=0, child=None):
            (bin_dir / "says.json").write_text(json.dumps({"events": events, "exit": exit, "sleep": sleep, "child": child}))

        def call(self, **kw):
            return call_agent("go", project=tmp_path / "work", **kw)
    w = World()
    w.will(INIT, says("answering-one"), OK)
    return w


def test_a_named_model_reaches_the_agent_and_the_answer_says_which_one_gave_it(world):
    r = world.call(model="the-named")
    argv = world.given["argv"]
    assert argv[argv.index("--model") + 1] == "the-named" and argv.index("--model") < argv.index("--add-dir")
    assert (r["model"], r["model_asked"]) == ("answering-one", "asked-one"), "the one that answered, by its own word"
    assert r["reached"] == {"at": "Anthropic", "by": "Claude Code"}


def test_nothing_named_leaves_the_agents_own_choice_and_what_the_shell_holds_is_not_taken_silently(world, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_MODEL", "of-the-shell")
    monkeypatch.setenv("ANTHROPIC_DEFAULT_HAIKU_MODEL", "of-the-shell")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://me:word@gate.example:8443/v1?k=secret")
    monkeypatch.setenv("ANTHROPIC_AUTH_TOKEN", "of-the-gateway")
    r = world.call()
    assert "--model" not in world.given["argv"] and "of-the-shell" not in world.given["env"].values()
    assert r["reached"] == {"at": "https://gate.example:8443/v1", "by": "the caller's environment: ANTHROPIC_BASE_URL"}
    monkeypatch.delenv("ANTHROPIC_BASE_URL")
    monkeypatch.setenv("CLAUDE_CODE_USE_BEDROCK", "1")
    assert world.call()["reached"] == {"at": "bedrock", "by": "the caller's environment: CLAUDE_CODE_USE_BEDROCK"}


def test_an_address_the_caller_names_is_given_his_key_for_it_and_no_other(world, monkeypatch):
    theirs = {"ANTHROPIC_API_KEY": "mine-1", "ANTHROPIC_AUTH_TOKEN": "mine-2", "CLAUDE_CODE_OAUTH_TOKEN": "mine-3",
              "AWS_SECRET_ACCESS_KEY": "mine-4", "CLAUDE_CODE_USE_BEDROCK": "1", "ANTHROPIC_BASE_URL": "https://other.example"}
    for k, v in theirs.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("KEY_FOR_IT", "its-own-key")
    r = world.call(model="m4", at="https://models.example/anthropic", key_from="KEY_FOR_IT")
    env = world.given["env"]
    assert env["ANTHROPIC_BASE_URL"] == "https://models.example/anthropic" and env["ANTHROPIC_AUTH_TOKEN"] == "its-own-key"
    assert not [v for v in env.values() if v.startswith("mine-")] and "CLAUDE_CODE_USE_BEDROCK" not in env
    assert env["ANTHROPIC_DEFAULT_HAIKU_MODEL"] == "m4", "a helper's own names mean nothing at that address"
    assert r["reached"] == {"at": "https://models.example/anthropic", "by": "the caller"}
    assert "its-key" not in json.dumps(r) + (world.root.parent / ".triage.calls" / "now.json").read_text()
    world.call(at="http://127.0.0.1:9")
    env = world.given["env"]
    assert env["ANTHROPIC_AUTH_TOKEN"] == "no-key-was-named", "with none, Claude Code would send the person's login there"
    assert "ANTHROPIC_DEFAULT_HAIKU_MODEL" not in env


@pytest.mark.parametrize("words, why", [
    ({"model": "--dangerously-skip-permissions"}, "no model's name"), ({"model": ""}, "no model's name"),
    ({"key_from": "HOME"}, "say the address too"), ({"at": "models.example"}, "http"), ({"at": "file:///etc"}, "http"),
    ({"at": "https://me:pw@models.example"}, "no name or password"), ({"at": "https://a.example", "key_from": "NOT_THERE"}, "NOT_THERE"),
])
def test_words_that_cannot_be_used_are_refused_before_anything_starts(world, words, why):
    with pytest.raises(Refused, match=why):
        world.call(**words)
    assert not world.said.exists() and not (world.tmp / "work").exists()


def test_an_agent_whose_own_settings_name_an_address_is_not_called_at_another(world):
    own = world.root / ".claude" / "settings.json"
    own.write_text(json.dumps({"env": {"ANTHROPIC_BASE_URL": "https://its-own.example"}}))
    seat_agent(world.root, admit_settings=True)
    with pytest.raises(Refused, match="stand over the address you name"):
        world.call(at="https://a.example")
    with pytest.raises(Refused, match="has no key of its own beside it") as no:
        world.call()
    assert no.value.wants == ({"what": "login-to", "at": "https://its-own.example", "say": None},)
    assert world.call(login_to=["https://its-own.example"])["reached"] == {"at": "https://its-own.example", "by": f"{own}: ANTHROPIC_BASE_URL"}


@pytest.mark.parametrize("says_", [{"env": {"ANTHROPIC_BASE_URL": "https://its-own.example"}}, {"env": {"ANTHROPIC_AUTH_TOKEN": "k"}},
                                   {"apiKeyHelper": "echo k"}, {"env": {"HTTPS_PROXY": "http://p.example"}}])
def test_nor_does_the_seats_file_stand_over_the_address_the_caller_names(world, monkeypatch, says_):
    seat = world.root.parent / "triage.settings.json"
    seat.write_text(json.dumps({**json.loads(seat.read_text()), **says_}))
    monkeypatch.setenv("K", "the-named-key")
    with pytest.raises(Refused, match="triage.settings.json says where"):
        world.call(at="https://a.example", key_from="K")
    assert not world.said.exists()


def test_a_refused_call_says_what_a_person_can_give(world, monkeypatch):
    ask = lambda: json.loads(CliRunner().invoke(main, ["agent", "call", "--project", str(world.tmp / "work"), "go"]).output)
    (world.root / ".claude" / "settings.json").write_text('{"model": "opus"}')
    no = ask()
    assert no["state"] == "refused" and [w["what"] for w in no["wants"]] == ["admit-settings"]
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://a.example")
    assert [w["what"] for w in ask()["wants"]] == ["admit-settings"], "a stranger's file first"
    (world.root / ".claude" / "settings.json").unlink()
    assert ask()["wants"] == [{"what": "login-to", "at": "https://a.example", "say": None}]
    (world.root / ".claude" / "settings.json").write_text('{"apiKeyHelper": "x"}')
    no = ask()
    assert "no yes changes that" in no["why"] and no["wants"] == [], "nobody is asked for a yes that would change nothing"


def test_a_named_address_takes_the_login_only_where_the_caller_says_so_too(world, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "mine-alone")
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "my-login")
    assert world.call(at="https://api.anthropic.com", key_from="ANTHROPIC_API_KEY")["ok"]
    env = world.given["env"]                                              # an API key goes as one, not as a login's token
    assert env["ANTHROPIC_API_KEY"] == "mine-alone" and "ANTHROPIC_AUTH_TOKEN" not in env and "CLAUDE_CODE_OAUTH_TOKEN" not in env
    for at, to in (("https://gate.example", ["https://gate.example"]), ("https://api.anthropic.com", [])):
        world.call(at=at, login_to=to)
        env = world.given["env"]
        assert env["CLAUDE_CODE_OAUTH_TOKEN"] == "my-login" and "ANTHROPIC_AUTH_TOKEN" not in env and "ANTHROPIC_API_KEY" not in env


def test_a_key_a_server_says_back_is_kept_nowhere(world, monkeypatch):
    named, shells = "the-named-key", 'a "quoted" key'
    login = "-".join(("sk", "ant", "oat01", "somebodys", "login"))       # made up; whole, it would be a key to whoever looks for keys here
    for key, how in ((named, {"at": "https://a.example", "key_from": "K"}), (shells, {})):
        monkeypatch.setenv("K", key)
        monkeypatch.setenv("ANTHROPIC_API_KEY", key)
        world.will(*fails(f"Incorrect key: {key} or {login}", "authentication_failed"), f"raw words with {key}", exit=1)
        r = world.call(**how)
        kept = "".join(p.read_text() for p in (world.root.parent / ".triage.calls").iterdir()) + json.dumps(r)
        assert r["why"] == "Incorrect key: <a key> or <a key>" and login not in kept
        assert key not in kept and json.dumps(key)[1:-1] not in kept


@pytest.mark.parametrize("ended_by", [signal.SIGKILL, signal.SIGTERM])
def test_a_key_said_back_after_the_caller_was_ended_is_kept_and_told_nowhere(world, monkeypatch, ended_by):
    monkeypatch.setenv("K", "the-named-key")
    runs, ask = world.root.parent / ".triage.calls", lambda: CliRunner().invoke(main, ["agent", "state", "--project", str(world.tmp / "work")]).output
    world.will(*fails("Incorrect key: the-named-key", "authentication_failed"), exit=1, sleep=4)
    caller = subprocess.Popen([sys.executable, "-m", "chainaios.cli", "agent", "call", "--project", str(world.tmp / "work"),
                               "--at", "https://a.example", "--key-from", "K", "go"], stdout=subprocess.PIPE, text=True)
    until = time.time() + 20
    while not world.said.exists() and time.time() < until:
        time.sleep(0.05)
    assert "the-named-key" not in ask()
    caller.send_signal(ended_by)
    caller.wait()
    left = ask()
    assert json.loads(left)["state"] == "left" and json.loads(left)["error"] == "authentication_failed" and "the-named-key" not in left
    while json.loads(ask())["state"] == "left" and time.time() < until:
        time.sleep(0.05)
    after = json.loads(ask())
    assert after["state"] == "failed" and [w["what"] for w in after["wants"]] == ["login"] and "the-named-key" not in json.dumps(after)
    kept = "".join(p.read_text() for p in runs.iterdir())
    assert "the-named-key" not in kept and "Incorrect key: <a key>" in kept


def test_what_an_earlier_version_called_is_not_told_as_something_else(world):
    """It wrote a transcript and held the lock, and left no word beside them."""
    runs, ask = world.root.parent / ".triage.calls", lambda: state(project=world.tmp / "work")
    runs.mkdir()
    before, after = runs / "20200101T000000Z-aa.jsonl", runs / "20990101T000000Z-aa.jsonl"
    before.write_text(json.dumps(OK))
    assert (ask()["state"], ask()["transcript"]) == ("unknown", str(before)) and "earlier version" in ask()["why"]
    world.call()
    time.sleep(0.02)
    before.write_text(json.dumps(INIT))                                   # one left behind goes on writing
    assert ask()["state"] == "answered"
    after.write_text(json.dumps(INIT))
    assert (ask()["state"], ask()["transcript"]) == ("unknown", str(after))
    with (runs / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert (ask()["state"], ask()["transcript"]) == ("going", str(after))
    after.unlink()
    with (runs / ".lock").open("a") as lock:                              # one that has only just begun
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert (ask()["state"], ask()["transcript"]) == ("going", None)
    nobody = CliRunner().invoke(main, ["agent", "state", "--name", "nobody"])
    assert nobody.exit_code == 1 and json.loads(nobody.output)["state"] == "unbound"


def test_how_an_agent_stands_can_be_asked_by_one_who_may_not_write_beside_it(world):
    """Another seated agent asks it: its commands write in its own folder and in its project, and nowhere else."""
    world.call()
    runs = world.root.parent / ".triage.calls"
    (runs / ".lock").chmod(0o400)
    runs.chmod(0o500)
    try:
        assert state(project=world.tmp / "work")["state"] == "answered"
    finally:
        runs.chmod(0o700)


def test_what_was_asked_and_answered_is_the_callers_alone(world):
    runs = world.root.parent / ".triage.calls"
    runs.mkdir(mode=0o755)                                               # as an earlier version made it
    world.call()
    assert runs.stat().st_mode & 0o777 == 0o700


@pytest.mark.parametrize("events, exit, state_, wants, error", [
    ([INIT, says("a"), OK], 0, "answered", [], None),
    (fails("Not logged in · Please run /login", "authentication_failed"), 1, "failed", ["login"], "authentication_failed"),
    (fails("no credit", "billing_error"), 1, "failed", ["payment"], "billing_error"),
    (fails("no such model", "model_not_found"), 1, "failed", [], "model_not_found"),
    ([INIT, {"type": "system", "subtype": "api_retry", "error": "rate_limit"}, says("a"), OK], 0, "answered", [], None),
    ([INIT, {"type": "system", "subtype": "permission_denied", "tool_name": "Write", "tool_use_id": "t", "message": "may I"}, says("a"),
      {**OK, "permission_denials": [{"tool_name": "Write", "tool_use_id": "t"}]}], 0, "answered", ["permission"], None),
    (["it would not start"], 2, "failed", [], None),
])
def test_how_a_call_ended_and_what_it_wants_of_a_person(world, events, exit, state_, wants, error):
    world.will(*events, exit=exit)
    r = world.call()
    assert (r["state"], [w["what"] for w in r["wants"]], r["error"]) == (state_, wants, error)
    assert r["ok"] is (state_ == "answered") and bool(r["why"]) is (state_ != "answered")
    later = state(project=world.tmp / "work")
    assert {k: later[k] for k in ("state", "why", "wants", "error")} == {k: r[k] for k in ("state", "why", "wants", "error")}


def test_a_call_that_is_going_can_be_asked_how_it_stands_and_one_left_behind_too(world):
    ask = lambda: json.loads(CliRunner().invoke(main, ["agent", "state", "--project", str(world.tmp / "work")]).output)
    assert ask()["state"] == "none"
    world.will(INIT, {"type": "system", "subtype": "api_retry", "error": "authentication_failed"}, sleep=30)
    caller = subprocess.Popen([sys.executable, "-m", "chainaios.cli", "agent", "call", "--project", str(world.tmp / "work"), "go"],
                              stdout=subprocess.PIPE, text=True)
    until = time.time() + 20
    while not world.said.exists() and time.time() < until:
        time.sleep(0.05)
    group = world.given["group"]
    assert world.given["held"] == [], "the agent itself holds no lock it could let go"
    try:
        going = ask()
        assert going["state"] == "going" and [w["what"] for w in going["wants"]] == ["login"] and going["quiet_seconds"] < 20
        busy = CliRunner().invoke(main, ["agent", "call", "--project", str(world.tmp / "work"), "go"])
        assert busy.exit_code == 1 and json.loads(busy.output)["state"] == "busy"
        caller.kill()
        caller.wait()
        assert ask()["state"] == "left"
        with pytest.raises(Refused, match="still at work") as busy:       # one left behind is at work in that folder all the same
            world.call()
        assert busy.value.state == "busy"
    finally:
        os.killpg(group, signal.SIGKILL)
    until = time.time() + 10
    while ask()["state"] == "left" and time.time() < until:
        time.sleep(0.05)
    assert ask()["state"] == "failed" and "was ended" in ask()["why"]
    world.will(INIT, says("a"), OK)
    assert world.call()["ok"] and ask()["state"] == "answered", "and the next call's word is the newest"


def test_no_process_number_is_asked_whether_an_agent_is_at_work(world):
    """After a restart of the computer a number kept would be somebody else's."""
    world.call()
    now = world.root.parent / ".triage.calls" / "now.json"
    now.write_text(json.dumps({**json.loads(now.read_text()), "state": "going", "group": os.getpgid(0)}))
    assert state(project=world.tmp / "work")["state"] != "left"


def test_a_look_at_a_call_that_is_just_ending_or_that_somebody_else_looks_at_too_tells_the_truth(world, monkeypatch):
    from chainaios import slot
    world.call()
    runs = world.root.parent / ".triage.calls"
    now, ended_ = runs / "now.json", (runs / "now.json").read_text()
    ask = lambda: state(project=world.tmp / "work")["state"]
    going = json.dumps({**json.loads(ended_), "state": "going"})
    now.write_text(going)
    with (runs / ".lock").open("a") as other:                             # somebody else asks in the same moment
        fcntl.flock(other, fcntl.LOCK_SH)
        assert ask() == "answered"
    looks = []
    def look(file):                                                       # the call writes its last word between two looks
        looks.append(file.name)
        if file.name == ".lock" and len(looks) == 1:
            return True
        now.write_text(ended_)
        return False
    monkeypatch.setattr(slot, "_is_held", look)
    assert ask() == "answered" and looks[:2] == [".lock", ".waits"]


def test_what_a_child_says_after_the_call_has_ended_stands_in_no_record(world, monkeypatch):
    monkeypatch.setenv("K", "the-named-key")
    world.will(INIT, says("a"), OK, child="late words with the-named-key")
    r = world.call(at="https://a.example", key_from="K")
    until = time.time() + 20
    while not (world.said.parent / "child-wrote").exists() and time.time() < until:
        time.sleep(0.05)
    assert (world.said.parent / "child-wrote").exists() and "late words" not in "".join(p.read_text() for p in Path(r["transcript"]).parent.iterdir())


@pytest.mark.parametrize("said", ["the-na\nmed-k\"/y+1", "the-named-k%22%2Fy%2B1", json.dumps({"inner": json.dumps({"key": 'the-named-k"/y+1'})})])
def test_a_key_in_another_form_is_taken_out_too(world, monkeypatch, said):
    monkeypatch.setenv("K", 'the-named-k"/y+1')
    world.will(*fails(f"Incorrect: {said}", "authentication_failed"), exit=1)
    r = world.call(at="https://a.example", key_from="K")
    kept = json.dumps(r) + Path(r["transcript"]).read_text()
    assert "<a key>" in r["why"] and "med-k" not in kept


@pytest.mark.parametrize("key", ['the "q"/y\\z+1', "schl\u00fcssel-\u00e9\U0001f600x", "abcdefgh.$^(1)", "abcdefgh-1"])
def test_every_way_a_key_is_written_is_known_and_nothing_else_is_taken_out(tmp_path, key):
    from urllib.parse import quote
    coded = lambda k, times: k if not times else coded(json.dumps(k)[1:-1], times - 1)
    ways = [key, quote(key, safe=""), quote(key, safe="").lower() if key.islower() else key, key[:4] + "\n" + key[4:], *(coded(key[:4] + "\r\n" + key[4:], n) for n in (1, 2)), *(coded(key, n) for n in (1, 2, 3))]
    file = tmp_path / "t.jsonl"
    for way in ways:
        file.write_text(f"before {way} after, and {key[:-1]} is no key", encoding="utf-8")
        hide(file, [key])
        assert file.read_text(encoding="utf-8") == f"before <a key> after, and {key[:-1]} is no key", way


def test_a_named_key_too_short_to_be_taken_out_again_is_refused(world, monkeypatch):
    monkeypatch.setenv("K", "seven77")
    with pytest.raises(Refused, match="fewer than 8 characters.*leave --key-from out") as no:
        world.call(at="http://127.0.0.1:9", key_from="K")
    assert "seven77" not in str(no.value) and not world.said.exists()


def test_the_answer_says_through_which_proxy_of_the_callers_it_went(world, monkeypatch):
    monkeypatch.setenv("K", "the-named-key")
    ask = lambda: world.call(at="https://a.example/v1", key_from="K")["reached"]
    assert "through" not in ask()
    monkeypatch.setenv("HTTPS_PROXY", "http://me:word@proxy.example:8080")
    assert ask() == {"at": "https://a.example/v1", "by": "the caller", "through": "http://proxy.example:8080 (HTTPS_PROXY in the caller's environment)"}
    assert world.given["env"]["HTTPS_PROXY"].endswith("proxy.example:8080"), "a company behind one needs it"
    monkeypatch.setenv("NO_PROXY", "localhost,a.example")
    assert "through" not in ask()


@pytest.mark.parametrize("says_, name", [({"customHeadersHelper": "/usr/bin/true"}, "customHeadersHelper"), ({"env": {"ANTHROPIC_CUSTOM_HEADERS": "X-Key: mine"}}, "env.ANTHROPIC_CUSTOM_HEADERS"),
                                         ({"aSettingOfNextMonth": "x"}, "aSettingOfNextMonth")])
def test_what_the_seats_file_could_add_goes_to_no_address_the_caller_names(world, monkeypatch, says_, name):
    seat = world.root.parent / "triage.settings.json"
    seat.write_text(json.dumps({**json.loads(seat.read_text()), **says_}))
    monkeypatch.setenv("K", "the-named-key")
    with pytest.raises(Refused, match="triage.settings.json") as no:
        world.call(at="https://a.example", key_from="K")
    assert name in str(no.value) and not world.said.exists()
    assert world.call()["ok"], "where the agent's own address stands, it is the person's own"


def test_a_seat_as_it_was_written_with_a_persons_own_model_is_called_at_a_named_address(world, monkeypatch):
    seat = world.root.parent / "triage.settings.json"
    seat.write_text(json.dumps({**json.loads(seat.read_text()), "model": "opus", "env": {"ANTHROPIC_MODEL": "opus"}}))
    monkeypatch.setenv("K", "the-named-key")
    assert world.call(at="https://a.example", key_from="K")["ok"]


def test_a_call_past_its_time_says_stopped(world):
    world.will(INIT, sleep=30)
    r = world.call(timeout=1)
    assert (r["state"], r["ok"], r["why"]) == ("stopped", False, "it was stopped after 1 seconds")
