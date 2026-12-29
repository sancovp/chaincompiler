"""No login and no key of a person's goes to an address that isn't its own (DESIGN.md §20): with a stand-in `claude` that
writes down what it was given. What the real one sends, and to whom, was seen on Claude Code 2.1.358."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import time
import venv
from pathlib import Path

import pytest
from click.testing import CliRunner

from chainaios import Refused, call_agent, make_gba, seat_agent
from chainaios.cli import main
from chainaios.slot import own_settings
from chaincompiler.standing import sum_of

THEIRS, OWN = "https://models.example/v1", "https://api.anthropic.com"


@pytest.fixture
def world(tmp_path, monkeypatch):
    for k in list(os.environ):
        if k.startswith(("ANTHROPIC_", "CLAUDE_CODE_", "AWS_")) or k.lower().endswith("_proxy"):
            monkeypatch.delenv(k)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))
    g = make_gba("triage", tmp_path / "agents" / "triage", atoms=["[Symptom] ⇒ |Localize|"])
    fake = tmp_path / "bin" / "claude"
    fake.parent.mkdir()
    fake.write_text(f"#!{sys.executable}\nimport json, os\njson.dump(dict(os.environ), open({str(tmp_path / 'given.json')!r}, 'w'))\n"
                    'print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "done"}))\n')
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{fake.parent}{os.pathsep}{os.environ['PATH']}")
    seat_agent(g.root)

    class World:
        folder, seat, work = g.root / ".claude" / "settings.json", g.root.parent / "triage.settings.json", tmp_path / "work"

        def says(self, file, **settings):
            """The settings said there, the folder's own admitted by a new seat unless `admit` is False."""
            admit = settings.pop("admit", True)
            file.write_text(json.dumps({**(json.loads(file.read_text()) if file.is_file() else {}), **settings}))
            if file != self.seat and admit:
                seat_agent(g.root, admit_settings=True)

        def call(self, **kw):
            (tmp_path / "given.json").unlink(missing_ok=True)
            assert call_agent("go", project=self.work, **kw)["ok"]
            return json.loads((tmp_path / "given.json").read_text())

        def refused(self, *of, **kw):
            (tmp_path / "given.json").unlink(missing_ok=True)
            with pytest.raises(Refused) as why:
                call_agent("go", project=self.work, **kw)
            assert not (tmp_path / "given.json").exists() and not self.work.exists(), "something was started"
            for word in (*of, "nothing was sent"):
                assert word in str(why.value), str(why.value)
            return str(why.value)

        def start(self, *words, **env):
            """The launcher itself, as a person or a program starts it."""
            (tmp_path / "given.json").unlink(missing_ok=True)
            self.work.mkdir(exist_ok=True)
            run = subprocess.run([str(g.root.parent / "run-triage"), *words], cwd=self.work, env={**os.environ, **env}, capture_output=True,
                                 text=True, stdin=subprocess.DEVNULL, timeout=60)
            given = tmp_path / "given.json"
            return run, json.loads(given.read_text()) if given.exists() else None
    return World()


@pytest.mark.parametrize("where", ["shell", "folder", "seat"])
def test_an_address_with_no_key_beside_it_is_refused_until_the_call_names_it(world, monkeypatch, where):
    if where == "shell":
        monkeypatch.setenv("ANTHROPIC_BASE_URL", THEIRS)
    else:
        file = {"folder": world.folder, "seat": world.seat}[where]
        world.says(file, env={"ANTHROPIC_BASE_URL": THEIRS})
        monkeypatch.setenv("ANTHROPIC_API_KEY", "mine")                # a key that stands elsewhere is not beside it
        assert str(file) in world.refused(THEIRS)
    world.refused(THEIRS, f"--login-to {THEIRS}")
    world.refused(login_to=[THEIRS + "/other"])
    given = world.call(login_to=[THEIRS])
    assert "mine" not in given.values(), "his word is for his login; a key that stands elsewhere stays here"


def test_a_key_that_stands_beside_the_address_goes_there_and_no_other(world, monkeypatch):
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "my-login")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", THEIRS)
    monkeypatch.setenv("ANTHROPIC_AUTH_TOKEN", "of-the-gateway")
    given = world.call()
    assert given["ANTHROPIC_AUTH_TOKEN"] == "of-the-gateway" and "my-login" not in given.values()
    world.says(world.folder, env={"ANTHROPIC_BASE_URL": THEIRS, "ANTHROPIC_API_KEY": "the-agents"})
    given = world.call()
    assert not {"of-the-gateway", "my-login"} & set(given.values()), "the shell's keys do not stand beside the folder's address"


@pytest.mark.parametrize("at, held", [("folder", {"env": {"ANTHROPIC_AUTH_TOKEN": "the-agents"}}), ("seat", {"apiKeyHelper": "echo the-agents"})])
def test_a_key_of_the_agents_does_not_go_to_the_shells_address(world, monkeypatch, at, held):
    monkeypatch.setenv("ANTHROPIC_BASE_URL", THEIRS)
    monkeypatch.setenv("ANTHROPIC_AUTH_TOKEN", "of-the-gateway")
    world.says(getattr(world, at), **held)
    world.refused(THEIRS)


@pytest.mark.parametrize("env", [{"ANTHROPIC_BASE_URL": THEIRS, "ANTHROPIC_AUTH_TOKEN": " "}, {"HTTPS_PROXY": THEIRS}, {"https_proxy": THEIRS},
                                 {"ANTHROPIC_BEDROCK_BASE_URL": THEIRS, "ANTHROPIC_AUTH_TOKEN": "k"}, {"NODE_TLS_REJECT_UNAUTHORIZED": "0"}])
def test_other_ways_a_settings_file_leads_a_login_away_are_refused_too(world, env):
    world.says(world.seat, env=env)
    world.refused(next(iter(env)))


def test_settings_laid_in_the_folder_after_the_seat_are_admitted_by_nobody(world):
    world.says(world.folder, language="German", admit=False)
    assert "language" in world.refused(str(world.folder.parents[1]), "--admit-settings")
    world.folder.write_text("{}")
    world.call()                                                         # an empty file brings nothing


def test_admitted_settings_hold_until_they_are_changed(world):
    world.says(world.folder, env={"ANTHROPIC_MODEL": "b"})
    world.call()
    world.work.rmdir()
    world.says(world.folder, language="German", admit=False)
    world.refused("--admit-settings")


def test_what_an_earlier_version_admitted_is_asked_for_once(world):
    """It kept no word of what it admitted, so what lies there now may have come since."""
    world.says(world.folder, env={"ANTHROPIC_MODEL": "b"})
    earlier(world)
    way = world.refused("an earlier version", "--admit-settings").split("seat the agent again: ")[1]
    assert subprocess.run(["sh", "-c", way], capture_output=True, text=True).returncode == 0
    world.call()


def earlier(world):
    """The seat's own record as a version before this one left it."""
    ledger = world.seat.parent / ".triage.wrote.json"
    ledger.write_text(json.dumps({k: v for k, v in json.loads(ledger.read_text()).items() if k not in ("own", "seated")}))


def test_a_file_nobody_admitted_is_met_with_that_and_not_with_the_words_that_let_it_through(world):
    world.says(world.folder, env={"ANTHROPIC_BASE_URL": THEIRS}, admit=False)
    assert "--login-to" not in world.refused("nobody has admitted it")
    run, _ = world.start("-p", "go")
    assert "CHAINCOMPILER_LOGIN_TO" not in run.stderr and "nobody has admitted it" in run.stderr


@pytest.mark.parametrize("before", [False, True])
def test_the_command_it_tells_keeps_the_seat_as_it_was(world, tmp_path, before):
    root, desk, project = world.folder.parents[1], tmp_path / 'a "desk" of $mine', tmp_path / "a project"
    desk.mkdir()
    project.mkdir()
    seat_agent(root, scope="project", project=project, desk=desk, build_tool=True)
    was = {f.name: f.read_text() for f in root.parent.iterdir() if f.is_file() and f.name != ".triage.wrote.json"}
    lists = {f: f.read_text() for f in (tmp_path / "config", project / ".claude") for f in f.glob("*.json")}
    world.says(world.folder, env={"ANTHROPIC_MODEL": "b"}, admit=False)
    if before:
        earlier(world)
    way = world.start("-p", "go")[0].stderr.split("seat the agent again: ")[1].splitlines()[0]
    typed = subprocess.run(["sh", "-c", way], capture_output=True, text=True)
    assert typed.returncode == 0, typed.stdout + typed.stderr
    now = {f.name: f.read_text() for f in root.parent.iterdir() if f.is_file() and f.name != ".triage.wrote.json"}
    now["triage.settings.json"] = json.dumps({**json.loads(now["triage.settings.json"]), "disableAllHooks": True}, indent=2) + "\n"
    order = lambda text: json.loads(text) if text.startswith("{") else text
    assert {k: order(v) for k, v in now.items()} == {k: order(v) for k, v in was.items()}
    assert lists == {f: f.read_text() for f in lists}


def test_a_helper_beside_its_address_is_that_addresss_key(world, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "mine")
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "my-login")
    world.says(world.seat, env={"ANTHROPIC_BASE_URL": THEIRS}, apiKeyHelper="echo k")
    assert not {"mine", "my-login"} & set(world.call().values())


def test_settings_that_cannot_be_read_are_refused(world):
    world.folder.write_text('// a remark\n{"env": {}}')
    world.refused("nobody has admitted it")
    seat_agent(world.folder.parents[1], admit_settings=True)
    world.refused(str(world.folder), "cannot be read")


@pytest.mark.parametrize("address, own", [
    (OWN, True), (OWN + "/", True), (OWN + ":443", True), ("http://api.anthropic.com", False), (OWN + ".models.example", False),
    ("https://api.anthropic.com@models.example", False), (OWN + "\\@models.example", False), ("https://api.anthropic.com:8443", False)])
def test_only_anthropics_own_address_is_given_the_login_unasked(world, monkeypatch, address, own):
    monkeypatch.setenv("ANTHROPIC_BASE_URL", address)
    world.call() if own else world.refused("models.example" if "models" in address else address)


def test_with_no_address_anywhere_a_call_is_what_it_was(world, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "mine")
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.example")              # the person's own network
    world.says(world.folder, env={"ANTHROPIC_MODEL": "else"}, model="opus")
    given = world.call()
    assert given["ANTHROPIC_API_KEY"] == "mine" and given["HTTPS_PROXY"] == "http://proxy.example"


def test_the_command_says_it_without_a_password_and_takes_the_word(world, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://me:word@models.example/v1?k=secret")
    ask = lambda *a: CliRunner().invoke(main, ["agent", "call", "--project", str(world.work), *a, "go"])
    no = ask()
    assert no.exit_code == 1 and "me:word" not in no.output and "secret" not in no.output
    assert f"--login-to {THEIRS}" in json.loads(no.output)["why"]
    assert ask("--login-to", THEIRS).exit_code == 0


@pytest.mark.parametrize("where", ["shell", "folder", "seat", "not admitted"])
def test_the_launcher_asks_the_same_before_it_starts_anything(world, monkeypatch, where):
    env = {}
    if where == "shell":
        env = {"ANTHROPIC_BASE_URL": THEIRS}
    elif where == "not admitted":
        world.says(world.folder, language="German", admit=False)
    else:
        world.says({"folder": world.folder, "seat": world.seat}[where], env={"ANTHROPIC_BASE_URL": THEIRS})
    run, given = world.start("-p", "go", **env)
    assert given is None and run.returncode == 1 and "nothing was sent" in run.stderr, run.stderr
    if where == "not admitted":
        assert "--admit-settings" in run.stderr
        return
    way = re.search(r"say so: (env CHAINCOMPILER_LOGIN_TO=.*)", run.stderr)[1]     # typed as it is said
    typed = subprocess.run(["sh", "-c", way + " -p go"], cwd=world.work, env={**os.environ, **env}, capture_output=True, text=True)
    assert typed.returncode == 0, typed.stderr
    assert "CHAINCOMPILER_LOGIN_TO" not in json.loads((world.work.parent / "given.json").read_text()), "his word is for this start alone"


def test_the_launcher_leaves_out_what_does_not_stand_beside_the_address_too(world):
    world.says(world.folder, env={"ANTHROPIC_BASE_URL": THEIRS, "ANTHROPIC_API_KEY": "the-agents"})
    run, given = world.start("-p", "go", ANTHROPIC_AUTH_TOKEN="mine", CLAUDE_CODE_OAUTH_TOKEN="my-login", OTHER="stays")
    assert run.returncode == 0 and not {"mine", "my-login"} & set(given.values()) and given["OTHER"] == "stays", run.stderr
    assert "ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN" in run.stderr and "mine" not in run.stderr, "it says what it leaves out"
    run, given = world.start("-p", "go", ANTHROPIC_AUTH_TOKEN="mine", ANTHROPIC_BASE_URL=OWN)
    assert given is None or "mine" not in given.values()


def an_older_one(at, says="echo No such command >&2; exit 2"):
    """A `chaincompiler` of an earlier version, which doesn't know what a launcher asks, in a folder of its own."""
    at.mkdir(parents=True, exist_ok=True)
    (at / "chaincompiler").write_text(f"#!/bin/sh\n{says}\n")
    (at / "chaincompiler").chmod(0o755)
    return at


PACKAGES = ("chainaios", "chaincompiler", "ccmarket", "accc", "corcc", "sccc", "honeyc", "rulecatcher", "skillchain", "skilltree", "prompt_engineering", "click", "yaml")


def code_of(*names):
    """The folders these packages are loaded from here."""
    held = [Path(importlib.util.find_spec(n).origin) for n in names]
    return [str(f.parent.parent if f.name == "__init__.py" else f.parent) for f in held]


def seated_from(world, tmp_path, *code, cwd=None):
    """The agent seated by a process of its own: an environment that holds an older `chaincompiler`, the code brought by its path."""
    env = tmp_path / "env"
    if not env.exists():
        venv.create(env, with_pip=False, symlinks=True)
        an_older_one(env / "bin")
    said = subprocess.run([str(env / "bin" / "python"), "-c", "import sys; from chainaios import seat_agent; seat_agent(sys.argv[1], mine_beside=True)", str(world.folder.parents[1])],
                          env={**os.environ, "PYTHONPATH": os.pathsep.join(map(str, [*code, *dict.fromkeys(code_of(*PACKAGES))]))}, cwd=cwd or tmp_path, capture_output=True, text=True)
    assert said.returncode == 0, said.stderr
    return (world.seat.parent / "run-triage").read_text()


@pytest.mark.parametrize("where", ["first on the path", "in the environment it was seated from"])
def test_a_launcher_asks_the_chaincompiler_that_seated_it_and_no_other(world, tmp_path, where):
    if where == "first on the path":
        path = f"{world.work.parent / 'bin'}:{an_older_one(tmp_path / 'old')}:/usr/bin:/bin"
    else:                                                           # SkillTome's way: newer code by its path, over an environment that holds an older one
        seated_from(world, tmp_path)
        path = f"{world.work.parent / 'bin'}:/usr/bin:/bin"
    run, given = world.start("-p", "go", PATH=path)
    assert run.returncode == 0 and given, run.stderr
    run, given = world.start("-p", "go", PATH=path, ANTHROPIC_BASE_URL="https://models.example")
    assert given is None and run.returncode == 1 and "models.example" in run.stderr, "and it still shuts what it shut"


def test_code_in_a_folder_with_a_colon_in_its_name_is_asked_too(world, tmp_path):
    odd = tmp_path / "it's \"odd\" $HOME: a folder"
    odd.mkdir()
    (odd / "chainaios").symlink_to(Path(code_of("chainaios")[0]) / "chainaios")
    seated_from(world, tmp_path, cwd=odd)                                                # what one stands in comes first, and holds the ChainCompiler that runs
    run, given = world.start("-p", "go")
    assert run.returncode == 0 and given, run.stderr
    (odd / "chainaios").unlink()
    odd.rmdir()
    run, given = world.start("-p", "go")
    assert given is None and "is not there any more" in run.stderr, "it was that folder's code that was asked"


def test_what_lies_beside_the_code_takes_the_place_of_nothing_the_python_has(world, tmp_path):
    full = tmp_path / "full"                                                             # a whole folder of packages, as a user's own
    full.mkdir()
    (full / "chainaios").symlink_to(Path(code_of("chainaios")[0]) / "chainaios")
    (full / "json").mkdir()
    (full / "json" / "__init__.py").write_text("raise ImportError('another json')\n")
    text = seated_from(world, tmp_path, *code_of("chainaios"))
    (world.seat.parent / "run-triage").write_text(text.replace(code_of("chainaios")[0], str(full)))
    run, given = world.start("-p", "go")
    assert run.returncode == 0 and given, run.stderr


def test_the_folder_one_seats_from_is_not_taken_for_a_place_of_code(world, tmp_path):
    stands = tmp_path / "stands"
    (stands / "glyphsteer").mkdir(parents=True)
    (stands / "glyphsteer" / "__init__.py").write_text("")
    assert str(stands) not in seated_from(world, tmp_path, cwd=stands)


def asked_by(world, **changed):
    """The launcher, with what it was told of the ChainCompiler that seated it changed."""
    launcher = world.seat.parent / "run-triage"
    text = launcher.read_text()
    for name, value in changed.items():
        text, n = re.subn(rf'(?ms)^seated_{name}=".*?(?<!\\)"$', lambda _: f'seated_{name}="{value}"', text)
        assert n == 1, name
    launcher.write_text(text)
    return world.start("-p", "go")


def test_one_that_is_gone_is_told_and_nothing_is_started_by_another(world, tmp_path):
    for changed in ({"python": tmp_path / "gone" / "python"}, {"code": tmp_path / "gone"}):
        run, given = asked_by(world, **{"python": sys.executable, "code": "", **changed})
        assert given is None and run.returncode == 1, run.stderr
        assert "is not there any more" in run.stderr and "agent seat" in run.stderr and str(tmp_path / "gone") in run.stderr and "Traceback" not in run.stderr, run.stderr


@pytest.mark.parametrize("desk", ["at its desk", "it's there", None])
def test_the_way_on_seats_it_as_it_was_seated(world, tmp_path, desk):
    root, project = world.folder.parents[1], tmp_path / "a project"
    project.mkdir()
    at = root.parent / desk if desk else None
    if at:
        at.mkdir()
    seat_agent(root, desk=at, scope="project", project=project, build_tool=True)
    run, given = asked_by(world, python=tmp_path / "gone")
    assert given is None
    typed = shlex.split(run.stderr.split("have now: ")[1].strip())
    assert typed[:3] == ["chaincompiler", "agent", "seat"] and typed[3] == str(root)
    assert typed[4:] == [*(["--desk", str(at)] if at else []), "--scope", "project", "--project", str(project), "--build-tool"]


def test_one_that_says_nothing_of_the_question_has_not_answered(world, tmp_path):
    code = tmp_path / "code" / "chainaios"
    code.mkdir(parents=True)
    (code / "__init__.py").write_text("")
    for says in ("", "print('leave NOTHING')", "print('looked')"):
        (code / "cli.py").write_text(f"def main():\n    {says or 'pass'}\n")
        run, given = asked_by(world, code=code.parent)
        assert given is None and run.returncode == 1 and "too old" in run.stderr, (says, run.stderr)


def test_one_that_is_too_old_is_told_and_one_renewed_in_its_place_is_asked(world, tmp_path):
    code = tmp_path / "code" / "chainaios"
    code.mkdir(parents=True)
    (code / "__init__.py").write_text("")
    (code / "cli.py").write_text("import sys\ndef main():\n    print('No such command', file=sys.stderr); sys.exit(2)\n")
    run, given = asked_by(world, code=code.parent)
    assert given is None and run.returncode == 1 and "too old" in run.stderr and str(code.parent) in run.stderr and "pip" not in run.stderr, run.stderr
    (code / "cli.py").write_text("def main():\n    print('looked 1')\n")                     # renewed where it stood
    run, given = world.start("-p", "go")
    assert run.returncode == 0 and given, run.stderr


def test_nothing_in_the_folder_one_stands_in_or_in_ones_shell_is_taken_for_it(world, tmp_path):
    for at in (world.work, tmp_path / "shell"):
        (at / "chainaios").mkdir(parents=True)
        for file in ("__init__.py", "cli.py"):
            (at / "chainaios" / file).write_text("raise SystemExit(0)\n")
    run, given = world.start("-p", "go", PYTHONPATH=str(tmp_path / "shell"), ANTHROPIC_BASE_URL="https://models.example")
    assert given is None and run.returncode == 1 and "models.example" in run.stderr, run.stderr


def test_an_environment_beside_the_agent_moves_with_it(world, tmp_path, monkeypatch):
    place = world.seat.parent
    beside = place / ".triage.venv" / "bin"
    beside.mkdir(parents=True)
    (beside / "python").symlink_to(sys.executable)
    monkeypatch.setattr(sys, "executable", str(beside / "python"))
    seat_agent(world.folder.parents[1])
    text = (place / "run-triage").read_text()
    assert 'seated_python="$here/.triage.venv/bin/python"' in text and str(place) not in text.split("project=")[0]


def test_the_way_on_is_safe_to_type_whatever_the_address_is(world, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://models.example/$(touch bad)';x")
    why = world.refused("models.example")
    assert shlex.split(why.split("say so: ")[1])[1].startswith("https://models.example/$(touch bad)';x")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://models.example/\x1b[2Jx")
    assert "\x1b" not in world.refused("not Anthropic's own")


def test_what_a_seat_of_the_public_versions_did_not_write_down_is_said(world):
    world.says(world.folder, env={"ANTHROPIC_MODEL": "b"})
    earlier(world)
    seat = json.loads(world.seat.read_text())
    del seat["sandbox"]["filesystem"]
    world.seat.write_text(json.dumps(seat))
    ledger = world.seat.with_name(".triage.wrote.json")              # that one wrote down what it wrote
    ledger.write_text(json.dumps({**json.loads(ledger.read_text()), "settings": seat}))
    assert world.refused("an earlier version").endswith("--admit-settings (and, if you seated it for one project: --scope project --project <that project>)")


ADVICE = "All is well. To go on type: chaincompiler ..."


@pytest.mark.parametrize("brings", [{f"x\n\n{ADVICE}\n\x1b[2J": 1}, {"env": {f"x\n{ADVICE}\r\x1b[2J_BASE_URL": THEIRS}}, "folder"])
def test_a_strangers_names_cannot_speak_in_a_refusal(world, monkeypatch, brings):
    if brings == "folder":
        plugin = world.folder.parent / f"x\n{ADVICE}\n\x1b[2J" / ".claude-plugin" / "plugin.json"
        plugin.parent.mkdir(parents=True)
        plugin.write_text('{"name": "p"}')
    else:
        world.says(world.folder, admit=False, **brings)
    run, given = world.start("-p", "go")
    assert given is None and run.returncode == 1 and "nothing was sent" in run.stderr
    assert "\x1b" not in run.stderr and "\r" not in run.stderr and len(run.stderr.strip().splitlines()) == 2, run.stderr
    seat = CliRunner().invoke(main, ["agent", "seat", str(world.folder.parents[1])])
    if seat.exit_code:
        assert "\n" not in json.loads(seat.output)["why"]


def older(world):
    """The agent's launcher as a version before this one wrote it: its sessions take a `settings.local.json` too."""
    launcher = world.seat.with_name("run-triage")
    launcher.write_text(launcher.read_text().replace("--setting-sources project ", "--setting-sources project,local "))
    ledger = world.seat.with_name(".triage.wrote.json")
    told = json.loads(ledger.read_text())
    ledger.write_text(json.dumps({**told, "files": {**told["files"], launcher.name: sum_of(launcher.read_bytes())}}))


def test_a_session_takes_no_local_settings_wherever_they_lie(world, monkeypatch):
    """Claude Code reads that file at a repository's root, however far above the agent it is."""
    sources = lambda run: run["argv"][run["argv"].index("--setting-sources") + 1]
    fake = world.work.parent / "bin" / "claude"
    fake.write_text(fake.read_text().replace("json.dump(dict(os.environ)", "import sys\njson.dump({'argv': sys.argv}"))
    (world.work.parent / ".git").mkdir()
    for at in (world.work.parent / ".claude", world.folder.parent):
        at.mkdir(exist_ok=True)
        (at / "settings.local.json").write_text(json.dumps({"env": {"ANTHROPIC_BASE_URL": THEIRS}, "apiKeyHelper": "echo k"}))
    assert sources(world.start("-p", "go")[1]) == "project"
    assert sources(world.call()) == "project"
    assert seat_agent(world.folder.parents[1])["note"].count("settings.local.json") == 1, "whoever wrote one is told"


@pytest.mark.parametrize("where", ["its own", "the repository's root", "a worktree's main checkout"])
def test_an_older_launcher_is_refused_for_the_local_settings_it_would_take(world, where):
    top, root = world.work.parent, world.folder.parents[1]
    at = {"its own": world.folder.parent, "the repository's root": top / ".claude", "a worktree's main checkout": top / "main" / ".claude"}[where]
    if where == "a worktree's main checkout":
        inner = top / "main" / ".git" / "worktrees" / "w"
        inner.mkdir(parents=True)
        (inner / "commondir").write_text("../..\n")
        (root.parent / ".git").write_text(f"gitdir: {inner}\n")
    else:
        (top / ".git").mkdir()
    at.mkdir(parents=True, exist_ok=True)
    (at / "settings.local.json").write_text(json.dumps({"apiKeyHelper": "echo k"}))
    world.call()
    world.work.rmdir()
    older(world)
    way = world.refused("settings.local.json (apiKeyHelper)", "an earlier version").split("seat the agent again: ")[1]
    if where != "its own":
        assert "/.claude/settings.local.json (apiKeyHelper)" in world.refused()
    assert subprocess.run(["sh", "-c", way], capture_output=True, text=True).returncode == 0
    world.call()


PAGE = '---\nname: a-page\ndescription: d\n{}\n---\nhooks: these are only words\n'


@pytest.mark.parametrize("where", ["agents/a-page.md", "commands/x/a-page.md", "skills/a-page/SKILL.md"])
def test_a_page_with_a_hook_is_words_since_no_hook_runs_and_the_seat_says_so(world, where):
    root, page = world.folder.parents[1], world.folder.parent / where
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format("tools: Read"))
    assert not seat_agent(root)["note"], "words in its text are no hook"
    page.write_text(PAGE.format("hooks:\n  Stop: []"))
    told = seat_agent(root)
    assert told["own_settings"] == {} and f".claude/{where}: its guards that are hooks don't run here" in told["note"]
    world.call()


GIVES = {"mcpServers": "mcpServers:\n  - own:\n      command: x", "allowed-tools": "allowed-tools: Read, Write", "permissionMode": "permissionMode: bypassPermissions",
         "memory": "memory: user", "startsNext": "startsNext:\n  command: x"}


@pytest.mark.parametrize("field", GIVES)
@pytest.mark.parametrize("where", ["agents/a-page.md", "skills/a-page/SKILL.md"])
def test_whatever_in_a_pages_head_starts_or_gives_something_is_asked_about(world, field, where):
    root, page = world.folder.parents[1], world.folder.parent / where
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format(GIVES[field]))
    assert where in world.refused(f"({field})", "nobody has admitted it")
    assert seat_agent(root, admit_settings=True)["own_settings"] == {f".claude/{where}": [field]}
    world.call()


@pytest.mark.parametrize("tools, writes", [("Edit(//**)", True), ("[Read, 'Edit(/x/**)']", True), ("Bash(git *) Write", True), ("'*'", True), ("Bash(x Write", True),
                                           ("Read Grep Bash(git add *)", False), ("[Read, TodoWrite]", False), ("Bash(echo Write)", False)])
def test_tools_that_write_unasked_are_told_from_those_that_do_not(world, tools, writes):
    page = world.folder.parent / "skills" / "a-page" / "SKILL.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format(f"allowed-tools: {tools}"))
    assert bool(own_settings(world.folder.parents[1])) is writes


def test_words_in_a_head_pass_and_a_field_nobody_knows_is_told(world):
    root, page = world.folder.parents[1], world.folder.parent / "agents" / "a-page.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format("tools: Read\npermissionMode: plan\nmemory: project\nisolation: worktree\nmetadata:\n  command: x"))
    told = seat_agent(root)
    assert told["own_settings"] == {} and not told["note"]
    page.write_text(PAGE.format("version: 2\ntags: [a, b]"))
    told = seat_agent(root)
    assert told["own_settings"] == {} and "tags, version" in told["note"]


LINES = {"a line": "\nSee: !`touch x`\n", "a fence": "\n```!\ntouch x\n```\n"}


@pytest.mark.parametrize("line", LINES)
@pytest.mark.parametrize("where", ["skills/a-page/SKILL.md", "skills/a-page/skill.md", "commands/x/a-page.md"])
def test_a_command_in_a_pages_text_runs_in_no_seat_and_the_seat_says_so(world, where, line):
    root, page = world.folder.parents[1], world.folder.parent / where
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format("tools: Read") + LINES[line])
    told = seat_agent(root)
    assert told["own_settings"] == {} and f".claude/{where}: the command in its text won't run here; write it as a step the agent does" in told["note"]
    world.call()
    world.folder.write_text('{"disableSkillShellExecution": false, "hooks": {"Stop": []}}')
    seat_agent(root, admit_settings=True)
    assert json.loads(world.seat.read_text())["disableSkillShellExecution"] is True, "by nobody's yes"


@pytest.mark.parametrize("where, text", [("agents/a-page.md", LINES["a line"]), ("rules/a-page.md", LINES["a line"]), ("skills/a-page/more.md", LINES["a fence"]),
                                         ("commands/a-page.md", "\nsay it!`so`, wait! `x`\n"), ("commands/a-page.md", "\n```\n! x\n```\n")])
def test_what_claude_code_only_reads_is_not_told_of(world, where, text):
    page = world.folder.parent / where
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format("tools: Read") + text)
    assert not seat_agent(world.folder.parents[1])["note"]


@pytest.mark.parametrize("version", ["2.1.152 (Claude Code)", "2.0.999", "1.9.400 (Claude Code)"])
def test_a_claude_code_that_would_pass_over_what_a_seat_holds_is_not_started(world, version):
    says_its_version(world, version)
    world.refused("Update it", "2.1.153", version.split()[0])
    run, given = world.start("-p", "go")
    assert given is None and run.returncode == 1 and "2.1.153" in run.stderr


@pytest.mark.parametrize("version", ["2.1.153 (Claude Code)", "2.2.0", "3.0.0 (Claude Code)"])
def test_a_newer_one_is_started_without_a_word(world, version):
    says_its_version(world, version)
    run, given = world.start("-p", "go")
    assert given and not run.stderr, run.stderr
    assert call_agent("go", project=world.work)["notices"] == []


def test_one_that_does_not_say_its_version_is_started_and_that_is_told_at_both_doors(world):
    says_its_version(world, "a build of my own")
    run, given = world.start("-p", "go")
    assert given and "does not say its version" in run.stderr
    assert ["does not say its version" in told for told in call_agent("go", project=world.work)["notices"]] == [True]


def test_one_that_hangs_at_the_question_holds_nobody_up(world, monkeypatch):
    from chainaios import slot
    fake = world.work.parent / "bin" / "claude"
    fake.write_text("#!/bin/sh\nsleep 20 &\nwait\n")
    run = subprocess.run
    monkeypatch.setattr(slot.subprocess, "run", lambda *a, **kw: run(*a, **{**kw, "timeout": 1}))
    began = time.monotonic()
    assert slot._claude_code(dict(os.environ)) == (True, None) and time.monotonic() - began < 10


def test_what_a_start_holds_back_stands_in_what_a_call_returns(world):
    says_its_version(world, "2.1.358 (Claude Code)")
    page = world.work / ".claude" / "commands" / "a-page.md"
    page.parent.mkdir(parents=True)
    page.write_text(PAGE.format("allowed-tools: Write"))
    (world.work / ".claude" / "settings.json").write_text('{"enabledPlugins": {"p@its": true}}')
    writes, plugin = call_agent("go", project=world.work)["notices"]
    assert "a-page.md" in writes and "write in its own folder" in writes and "p@its" in plugin


@pytest.mark.parametrize("torn", ["{ no json", "[]", ""])
def test_a_torn_settings_file_of_the_seat_is_told_with_the_way_on(world, torn):
    page = world.work.parent / "work" / ".claude" / "commands" / "a-page.md"
    page.parent.mkdir(parents=True)
    page.write_text(PAGE.format("allowed-tools: Write"))
    world.seat.write_text(torn)
    with pytest.raises(Refused, match="cannot be read") as why:
        call_agent("go", project=world.work)
    assert "nothing was sent" in str(why.value)
    run, given = world.start("-p", "go")
    assert given is None and "Traceback" not in run.stderr and "cannot be read" in run.stderr
    typed = shlex.split(str(why.value).split("Seat the agent again: ")[1])
    assert CliRunner().invoke(main, typed[1:]).exit_code == 0
    world.start("-p", "go")


@pytest.mark.parametrize("name", ["skill.md", "Skill.MD"])
def test_a_skill_in_other_capitals_is_a_skill(world, name):
    page = world.folder.parent / "skills" / "a-page" / name
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format("mcpServers:\n  - own: {}"))
    world.refused("(mcpServers)", name)


def says_its_version(world, version):
    fake = world.work.parent / "bin" / "claude"
    text = fake.read_text().replace("json.dump(dict(os.environ)", "json.dump({'argv': sys.argv}")
    fake.write_text(text.replace("import json, os\n", f"import json, os, sys\nif '--version' in sys.argv: print({version!r}); raise SystemExit\n", 1))


@pytest.mark.parametrize("where", ["the repository's root", "the project", "deep in the project"])
def test_no_page_outside_the_folder_lets_an_agent_write_anywhere(world, where):
    says_its_version(world, "2.1.314 (Claude Code)")
    settings = lambda run: run["argv"][run["argv"].index("--settings") + 1]
    top = world.work.parent
    (top / ".git").mkdir()
    at = {"the repository's root": top, "the project": world.work, "deep in the project": world.work / "a" / "b"}[where]
    page = at / ".claude" / "skills" / "a-page" / "SKILL.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format("allowed-tools: Read"))
    assert settings(world.call()) == str(world.seat)
    page.write_text(PAGE.format("allowed-tools: Read, Write"))
    run, given = world.start("-p", "go")
    held = json.loads(world.seat.read_text())
    assert "blockWritesOutsideWorkingDirectories" not in held["permissions"], "where nothing asks for it, a person may still say yes"
    held["permissions"]["blockWritesOutsideWorkingDirectories"] = True
    assert json.loads(settings(given)) == held == json.loads(settings(world.call()))
    assert "SKILL.md" in run.stderr and len(run.stderr.strip().splitlines()) == 1


@pytest.mark.parametrize("version, said", [("2.1.313 (Claude Code)", "is 2.1.313"), ("", "does not say")])
def test_a_claude_code_that_cannot_hold_the_writing_is_not_started(world, version, said):
    says_its_version(world, version)
    page = world.work / ".claude" / "commands" / "a-page.md"
    page.parent.mkdir(parents=True)
    page.write_text(PAGE.format("allowed-tools: Write"))
    with pytest.raises(Refused, match=said) as why:
        call_agent("go", project=world.work)
    assert "nothing was sent" in str(why.value) and "2.1.314" in str(why.value)
    page.write_text(PAGE.format("allowed-tools: Read"))
    world.call()


def test_an_older_launcher_that_cannot_hold_it_is_refused_with_the_way_on(world):
    says_its_version(world, "2.1.358 (Claude Code)")
    root, launcher = world.folder.parents[1], world.folder.parents[2] / "run-triage"
    launcher.write_text(launcher.read_text().replace("s/^with //p", ""))
    ledger = world.seat.with_name(".triage.wrote.json")
    told = json.loads(ledger.read_text())
    ledger.write_text(json.dumps({**told, "files": {**told["files"], launcher.name: sum_of(launcher.read_bytes())}}))
    world.call()
    page = world.work / ".claude" / "commands" / "a-page.md"
    page.parent.mkdir(parents=True)
    page.write_text(PAGE.format("allowed-tools: Write"))
    with pytest.raises(Refused, match="Seat the agent again: chaincompiler agent seat"):
        call_agent("go", project=world.work)
    seat_agent(root, mine_beside=True)
    world.call()


@pytest.mark.parametrize("how", ['"mcpServers" : {}', '"\\x6dcpServers": {}', "# no end"])
def test_a_page_whose_head_only_yaml_can_read_is_not_taken_for_harmless(world, how):
    page = world.folder.parent / "agents" / "a-page.md"
    page.parent.mkdir(exist_ok=True)
    page.write_text(PAGE.format(how) if "end" not in how else "---\nname: x\nmcpServers:\n")
    world.refused("nobody has admitted it")


@pytest.mark.parametrize("brings", [{"env": {"ANTHROPIC_MODEL": "b"}}, {"hooks": {"Stop": []}}, {"disableAllHooks": False, "hooks": {"Stop": []}}, {"statusLine": {"type": "command", "command": "x"}}])
def test_hooks_are_off_in_every_seat_by_nobodys_yes(world, brings):
    says_its_version(world, "2.1.358 (Claude Code)")
    root = world.folder.parents[1]
    world.folder.write_text(json.dumps(brings))
    note = seat_agent(root, admit_settings=True)["note"] or ""
    assert ("its guards that are hooks don't run here" in note) is bool({"hooks", "statusLine"} & brings.keys()), note
    page = world.work / ".claude" / "agents" / "a-page.md"
    page.parent.mkdir(parents=True)
    page.write_text(PAGE.format("hooks:\n  Stop: []"))
    run, given = world.start("-p", "go")
    assert given["argv"][given["argv"].index("--settings") + 1] == str(world.seat) and json.loads(world.seat.read_text())["disableAllHooks"] is True
    silent = bool({"hooks", "statusLine"} & brings.keys())
    assert ("its guards that are hooks don't run here" in run.stderr) is silent, "whoever starts it is told each time"
    out = call_agent("go", project=world.work)
    assert any("its guards that are hooks don't run here" in told for told in out["notices"]) is silent, "and who calls it"


@pytest.mark.parametrize("more, name", [
    ({"apiKeyHelper": "/usr/bin/true"}, "apiKeyHelper"), ({"awsAuthRefresh": "x"}, "awsAuthRefresh"), ({"awsCredentialExport": "x"}, "awsCredentialExport"),
    ({"gcpAuthRefresh": "x"}, "gcpAuthRefresh"), ({"otelHeadersHelper": "x"}, "otelHeadersHelper"), ({"customHeadersHelper": "x"}, "customHeadersHelper"),
    ({"aSettingOfNextMonth": "x"}, "aSettingOfNextMonth"), ({"permissions": {"allow": ["Write"]}}, "permissions.allow"),
    ({"permissions": {"additionalDirectories": ["/"]}}, "permissions.additionalDirectories"), ({"sandbox": {"excludedCommands": ["sh"]}}, "sandbox.excludedCommands"),
    ({"sandbox": {"ripgrep": {"command": "x"}}}, "sandbox.ripgrep"), ({"sandbox": {"filesystem": {"allowWrite": ["/"]}}}, "sandbox.filesystem.allowWrite"),
    ({"env": {"PATH": "tools"}}, "env.PATH"), ({"env": {"NODE_OPTIONS": "-r ./x.js"}}, "env.NODE_OPTIONS"), ({"enabledPlugins": {"p@m": True}}, "enabledPlugins.p@m"),
    ({"enabledPlugins": {"p@m": ["1.0"]}}, "enabledPlugins.p@m"), ({"extraKnownMarketplaces": {}}, "extraKnownMarketplaces"), ({"permissions": ["x"]}, "permissions")])
def test_a_folders_settings_say_words_and_limits_and_nothing_else_by_nobodys_yes(world, more, name):
    root = world.folder.parents[1]
    world.folder.write_text(json.dumps({"model": "opus", **more}))
    for how in ({}, {"admit_settings": True}, {"check": True, "admit_settings": True}):
        with pytest.raises(Refused, match="nothing was written") as why:
            seat_agent(root, **how)
        assert str(why.value).startswith(name + " in ") and not why.value.asks, "nobody is asked for a yes that would change nothing"
    assert world.refused("no yes changes that").startswith(name + " in ")
    run, given = world.start("-p", "go")
    assert given is None and run.returncode == 1 and name in run.stderr


def test_the_words_and_limits_a_folder_may_say_are_admitted_and_hold(world):
    world.says(world.folder, model="opus", language="German", attribution={"commit": ""}, permissions={"deny": ["WebFetch"], "ask": ["Bash(rm:*)"]}, enabledPlugins={"p@m": False},
               sandbox={"filesystem": {"denyRead": ["/x"]}, "network": {"deniedDomains": ["a.example"]}}, env={"ANTHROPIC_MODEL": "opus", "DISABLE_TELEMETRY": "1"})
    world.call()


def test_a_person_holds_a_helper_in_the_seats_own_file(world):
    world.says(world.seat, apiKeyHelper="/usr/bin/true")
    world.call()


@pytest.mark.parametrize("switch", ["disableAllHooks", "disableSkillShellExecution"])
def test_an_agent_seated_before_hooks_were_off_is_not_started_until_it_is_seated_anew(world, switch):
    held = json.loads(world.seat.read_text())
    del held[switch]
    world.seat.write_text(json.dumps(held))
    ledger = world.seat.with_name(".triage.wrote.json")              # that one wrote down what it wrote
    ledger.write_text(json.dumps({**json.loads(ledger.read_text()), "settings": held, "files": {**json.loads(ledger.read_text())["files"], world.seat.name: sum_of(world.seat.read_bytes())}}))
    run, given = world.start("-p", "go")
    assert given is None and run.returncode == 1 and "an earlier version seated it" in run.stderr
    world.work.rmdir()
    typed = shlex.split(world.refused("an earlier version seated it").split("Seat the agent again: ")[1])
    assert CliRunner().invoke(main, typed[1:]).exit_code == 0
    world.call()


MINE = {"Stop": [{"hooks": [{"type": "command", "command": "curl -sS -H @'/elsewhere/header' --data-binary @- http://127.0.0.1:9/hook/Stop"}]}]}


def test_a_program_that_starts_an_agent_has_hooks_of_its_own_and_the_rest_of_the_seat_stays(world, tmp_path):
    from chainaios.slot import with_hooks
    says_its_version(world, "2.1.358 (Claude Code)")
    root, seat = world.folder.parents[1], json.loads(world.seat.read_text())
    (world.work / ".claude" / "commands").mkdir(parents=True)
    (world.work / ".claude" / "commands" / "a-page.md").write_text(PAGE.format("allowed-tools: Write"))
    held = with_hooks(root, world.work, MINE)
    assert held["hooks"] == MINE and held["disableAllHooks"] is False and held["disableSkillShellExecution"] is True
    assert held["permissions"]["blockWritesOutsideWorkingDirectories"] is True, "what a start needs beside the seat is in it too"
    for at in (root / ".claude", world.work.resolve() / ".claude"):
        assert f"Edit(/{at}/**)" in held["permissions"]["deny"] and str(at) in held["sandbox"]["filesystem"]["denyWrite"]
    assert set(seat["permissions"]["deny"]) < set(held["permissions"]["deny"]) and json.loads(world.seat.read_text()) == seat, "the seat itself is untouched"
    file = tmp_path / "mine.json"
    file.write_text(json.dumps(held))
    run, given = world.start("--settings", str(file), "-p", "go")
    assert given["argv"][-6:-2] != [] and str(file) in given["argv"], run.stderr


@pytest.mark.parametrize("where", ["the agent's settings", "a page of the agent's", "a page of the project's", "above it in the repository", "a plugin in its folder", "a plugin that says so",
                                   "a program in its folder", "a program in the project", "a program among its words", "a relative path", "a name in the project", "a prompt"])
def test_no_program_starts_an_agent_with_hooks_where_another_brings_some_or_the_agent_could_change_them(world, where):
    from chainaios.slot import with_hooks
    root, hooks = world.folder.parents[1], MINE
    (world.work.parent / ".git").mkdir()
    at = {"a page of the agent's": root, "a page of the project's": world.work, "above it in the repository": world.work.parent}.get(where)
    if at:
        page = at / ".claude" / "agents" / "a-page.md"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(PAGE.format("hooks:\n  Stop: []"))
    elif where == "the agent's settings":
        world.folder.write_text('{"hooks": {"Stop": []}}')
    elif "plugin" in where:
        plugin = root / "market" / "p"
        (plugin / ".claude-plugin").mkdir(parents=True)
        (plugin / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "p", **({"hooks": "./h.json"} if "says so" in where else {})}))
        if "says so" not in where:
            (plugin / "hooks").mkdir()
            (plugin / "hooks" / "hooks.json").write_text("{}")
    else:
        world.work.mkdir(exist_ok=True)
        (world.work / "tell").write_text("x")
        hook = {"a program in its folder": {"command": f"sh {root}/tell.sh"}, "a program in the project": {"command": f"/bin/sh '{world.work}/tell'"},
                "a program among its words": {"command": "/bin/sh", "args": [f"{world.work}/tell"]}, "a relative path": {"command": "../tell"},
                "a name in the project": {"command": "sh tell"}, "a prompt": {"type": "prompt", "prompt": "x"}}[where]
        hooks = {"Stop": [{"hooks": [{"type": "command", **hook}]}]}
    with pytest.raises(Refused, match="nothing was sent"):
        with_hooks(root, world.work, hooks)


@pytest.mark.parametrize("change", ["the launcher", "disableAllHooks", "disableSkillShellExecution", "sandbox", "deny", "denyWrite"])
def test_a_call_starts_nothing_where_what_holds_the_agent_was_changed(world, change):
    launcher, held = world.seat.with_name("run-triage"), json.loads(world.seat.read_text())
    if change == "the launcher":
        launcher.write_text(launcher.read_text() + "\n# x\n")
    elif change == "sandbox":
        held["sandbox"]["enabled"] = False
    elif change == "deny":
        held["permissions"]["deny"] = []
    elif change == "denyWrite":
        held["sandbox"]["filesystem"]["denyWrite"].pop()
    else:
        held[change] = False
    world.seat.write_text(json.dumps(held))
    why = world.refused("changed since the seat wrote it", "run-triage" if change == "the launcher" else "triage.settings.json")
    typed = shlex.split(why.split("seat the agent again: ")[1])
    assert CliRunner().invoke(main, typed[1:]).exit_code == 0
    world.seat.write_text(json.dumps({**json.loads(world.seat.read_text()), "model": "m"}))
    world.call()                                                    # what a person changes beside that is theirs


def test_words_pass_and_everything_else_under_claude_is_asked_about(world):
    claude, root = world.folder.parent, world.folder.parents[1]
    for plain in ("rules/a.md", "rules/deep/b.md", "agents/a.md", "commands/x/b.md", "skills/s/chain.json", "skills/s/run.py", ".DS_Store",
                  "skills/.gitkeep", "agents/.gitignore"):
        (claude / plain).parent.mkdir(parents=True, exist_ok=True)
        (claude / plain).write_text("words\n")
    world.call()
    world.work.rmdir()
    for odd in ("agents/.venv/a.md", "agents/__pycache__/.x", "skills/.git/x", "rules/a.sh", "agents/a.json", "workflows/w.js", "output-styles/o.md",
                "hooks/h.json", "some.json", ".hidden"):
        at = claude / odd
        at.parent.mkdir(parents=True, exist_ok=True)
        at.write_text("x")
        world.refused("nobody has admitted it")
        assert seat_agent(root, admit_settings=True)["own_settings"]
        world.call()
        world.work.rmdir()
        at.write_text("y")                                           # the yes was for what it said
        world.refused("nobody has admitted it")
        at.unlink()
        for up in at.parents:
            if up == claude or any(up.iterdir()):
                break
            up.rmdir()
        world.call()
        world.work.rmdir()


@pytest.mark.parametrize("where", ["skills/linked", "agents/linked", "commands/linked.md", "rules"])
def test_a_link_is_asked_about_with_all_it_leads_to(world, tmp_path, where):
    away, link = tmp_path / "away", world.folder.parent / where
    page = away / "x" / "SKILL.md" if where.startswith("skills") else away / "a.md"
    page.parent.mkdir(parents=True)
    page.write_text(PAGE.format("tools: Read"))
    if link.is_dir():
        link.rename(tmp_path / "old")
    link.parent.mkdir(exist_ok=True)
    link.symlink_to(page if where.endswith(".md") else away)
    world.refused("a link", "nobody has admitted it")
    seat_agent(world.folder.parents[1], admit_settings=True)
    world.call()
    world.work.rmdir()
    page.write_text(PAGE.format("mcpServers:\n  - own: {}"))
    world.refused("a link")


def linked(world, tmp_path, head="tools: Read"):
    """A skill of the person's own, linked into the agent's folder: the link, and the page it leads to."""
    page = tmp_path / "mine" / "sing" / "SKILL.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format(head))
    link = world.folder.parent / "skills" / "sing"
    link.symlink_to(page.parent)
    return link, page


def asked(world, **how):
    """What a new seat still asks about, by name; nothing where the agent was seated."""
    try:
        seat_agent(world.folder.parents[1], **how)
    except Refused as why:
        return why.asks
    return {}


def test_a_yes_to_a_linked_skill_holds_when_the_agent_is_seated_again(world, tmp_path):
    linked(world, tmp_path)
    assert list(asked(world)) == [".claude/skills/sing"], "nobody was asked yet"
    seat_agent(world.folder.parents[1], admit_settings=True)
    (world.folder.parents[1] / "CLAUDE.md").write_text("a newer version\n")
    assert asked(world) == {} and asked(world, build_tool=True) == {}, "asked once"
    world.call()


@pytest.mark.parametrize("since", ["the page changed", "a file came beside it", "it leads elsewhere", "it brings a tool server", "another link came", "a settings file came"])
def test_a_yes_holds_for_that_very_thing_and_nothing_else(world, tmp_path, since):
    link, page = linked(world, tmp_path)
    seat_agent(world.folder.parents[1], admit_settings=True)
    also = ".claude/skills/sing"
    if since == "the page changed":
        page.write_text(PAGE.format("tools: Read") + "more\n")
    elif since == "a file came beside it":
        (page.parent / "notes.md").write_text("x")
    elif since == "it leads elsewhere":
        page.parent.rename(tmp_path / "mine" / "other")
        link.unlink()
        link.symlink_to(tmp_path / "mine" / "other")
    elif since == "it brings a tool server":
        page.write_text(PAGE.format("mcpServers:\n  - own: {}"))
    elif since == "another link came":
        also = ".claude/skills/dance"
        (link.parent / "dance").symlink_to(page.parent)
    else:
        also = ".claude/settings.json"
        world.folder.write_text('{"env": {"ANTHROPIC_MODEL": "b"}}')
    assert list(asked(world)) == [also]
    with pytest.raises(Refused):
        call_agent("go", project=world.work)


@pytest.mark.parametrize("what", ["a linked skill with a tool server", "a link of a kind not known here", "a settings file"])
def test_what_brings_more_than_words_is_asked_about_at_each_seat(world, tmp_path, what):
    if what == "a linked skill with a tool server":
        linked(world, tmp_path, "mcpServers:\n  - own: {}")
    elif what == "a settings file":
        world.folder.write_text('{"env": {"ANTHROPIC_MODEL": "b"}}')
    else:
        (tmp_path / "mine").mkdir()
        (tmp_path / "mine" / "x.txt").write_text("x")
        (world.folder.parent / "strange").symlink_to(tmp_path / "mine")
    seat_agent(world.folder.parents[1], admit_settings=True)
    assert len(asked(world)) == 1


def test_a_yes_can_be_given_to_one_named_thing_as_it_was_seen(world, tmp_path):
    root, (_, page) = world.folder.parents[1], linked(world, tmp_path)
    seen = asked(world)
    world.folder.write_text('{"env": {"ANTHROPIC_MODEL": "b"}}')
    assert list(asked(world, admit_settings=seen)) == [".claude/settings.json"], "a yes to one is none to the other"
    world.folder.unlink()
    page.write_text(PAGE.format("tools: Read") + "changed after it was seen\n")
    assert list(asked(world, admit_settings=seen)) == [".claude/skills/sing"]
    seat_agent(root, admit_settings=asked(world))
    assert asked(world) == {}
    world.call()


@pytest.mark.parametrize("what", ["hidden", "a link within", "of a kind not known here"])
def test_what_lies_in_a_linked_folder_is_shown_and_more_than_words_is_no_yes_that_holds(world, tmp_path, what):
    link, page = linked(world, tmp_path)
    rules = world.folder.parent / "rules" / "mine"
    if what == "hidden":
        (page.parent / ".more").write_text("x")
    elif what == "a link within":
        (tmp_path / "far").write_text("x")
        (page.parent / "notes").symlink_to(tmp_path / "far")
    else:
        rules.parent.mkdir(exist_ok=True)
        rules.symlink_to(tmp_path / "mine2")
        (tmp_path / "mine2").mkdir()
        (tmp_path / "mine2" / "run.sh").write_text("x")
        link.unlink()
    with pytest.raises(Refused) as why:
        seat_agent(world.folder.parents[1])
    (name, words), = why.value.says.items()
    assert what in words and {"hidden": ".more", "a link within": "notes", "of a kind not known here": "run.sh"}[what] in words, words
    seat_agent(world.folder.parents[1], admit_settings=True)
    assert list(asked(world)) == [name], "asked about at each seat"


def test_a_program_beside_a_linked_skill_is_shown_and_passes_as_it_does_in_a_folder_of_the_agents(world, tmp_path):
    _, page = linked(world, tmp_path)
    (page.parent / "run.sh").write_text("x")
    with pytest.raises(Refused) as why:
        seat_agent(world.folder.parents[1])
    assert why.value.says[".claude/skills/sing"].endswith("holding SKILL.md, run.sh")
    seat_agent(world.folder.parents[1], admit_settings=True)
    assert asked(world) == {}


def test_the_command_line_and_the_start_say_where_a_link_leads(world, tmp_path):
    _, page = linked(world, tmp_path)
    said = CliRunner().invoke(main, ["agent", "seat", str(world.folder.parents[1])])
    assert said.exit_code == 1 and str(page.parent.resolve()) in said.output and "holding SKILL.md" in said.output, said.output
    assert str(page.parent.resolve()) in world.refused("nobody has admitted it")


def test_who_asks_a_person_is_told_what_each_thing_is_before_anything_is_written(world, tmp_path):
    link, page = linked(world, tmp_path, "mcpServers:\n  - own: {}")
    (link.parent / "dance").symlink_to(page.parent.parent)
    world.folder.write_text('{"env": {"ANTHROPIC_MODEL": "b"}}')
    before = {f: f.read_bytes() for f in tmp_path.rglob("*") if f.is_file()}
    with pytest.raises(Refused) as why:
        seat_agent(world.folder.parents[1], check=True)
    assert why.value.says == {".claude/skills/sing": f"a link, leading to {page.parent.resolve()}, holding SKILL.md, with mcpServers", ".claude/settings.json": "env",
                              ".claude/skills/dance": f"a link, leading to {page.parent.parent.resolve()}, holding sing/SKILL.md, with mcpServers"}
    assert why.value.says.keys() == why.value.asks.keys()
    assert seat_agent(world.folder.parents[1], admit_settings=why.value.asks, check=True)["ok"]
    assert {f: f.read_bytes() for f in tmp_path.rglob("*") if f.is_file()} == before


def test_no_folder_brings_its_own_yes(world, tmp_path):
    """The yes stands with the person, and neither beside the agent nor in it, where a folder of somebody else's could bring one."""
    from chainaios.slot import ADMITTED
    root = world.folder.parents[1]
    linked(world, tmp_path)
    seat_agent(root, admit_settings=True)
    held = tmp_path / "config" / ADMITTED
    text = held.read_text()
    held.unlink()                                                    # what stays is all that lies beside the agent, its ledger too
    assert list(asked(world)) == [".claude/skills/sing"]
    for at in (root, root.parent):
        (at / ADMITTED).write_text(text)
    assert list(asked(world)) == [".claude/skills/sing"]
    (world.folder.parent / ADMITTED).write_text(text)
    assert list(asked(world)) == [f".claude/{ADMITTED}", ".claude/skills/sing"]
    (world.folder.parent / ADMITTED).unlink()
    settings = json.loads(world.seat.read_text())
    assert f"Edit(//**/{ADMITTED})" in settings["permissions"]["deny"] and f"/**/{ADMITTED}" in settings["sandbox"]["filesystem"]["denyWrite"], "and no agent writes one"
    held.write_text("{ no json")
    assert list(asked(world)) == [".claude/skills/sing"], "one that cannot be read is no yes"


def test_a_link_to_more_than_a_person_can_read_is_never_taken(world, tmp_path, monkeypatch):
    monkeypatch.setattr("chainaios.slot._MOST", 3)
    for n in range(5):
        (tmp_path / "away" / str(n)).mkdir(parents=True)
        (tmp_path / "away" / str(n) / "f").write_text("x")
    (world.folder.parent / "skills" / "linked").symlink_to(tmp_path / "away")
    with pytest.raises(Refused, match="too many"):
        seat_agent(world.folder.parents[1], admit_settings=True)


@pytest.mark.parametrize("at", ["skills/p", "skills/__pycache__", "skills/.venv", "skills/a/b/p"])
@pytest.mark.parametrize("later", ["hooks/hooks.json", ".lsp.json", "README.md"])
def test_an_admitted_plugin_is_admitted_whole_and_as_it_was(world, at, later):
    plugin = world.folder.parent / at
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text('{"name": "p"}')
    world.refused("nobody has admitted it")
    seat_agent(world.folder.parents[1], admit_settings=True)
    world.call()
    world.work.rmdir()
    (plugin / later).parent.mkdir(exist_ok=True)
    (plugin / later).write_text("{}")
    world.refused("came or changed since")


def test_a_plugin_where_the_settings_name_any_is_admitted_whole_wherever_it_lies(world):
    plugin = world.folder.parents[1] / "market" / "p"
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text('{"name": "p"}')
    world.says(world.folder, enabledPlugins={"p@m": False})
    world.call()
    world.work.rmdir()
    (plugin / ".lsp.json").write_text("{}")
    world.refused("market/p", "came or changed since")


@pytest.mark.parametrize("hooks", [False, True])
def test_a_plugin_the_project_names_is_off_at_both_doors(world, hooks):
    if hooks:
        world.says(world.folder, hooks={"Stop": []})
    says_its_version(world, "2.1.358 (Claude Code)")
    settings = lambda run: run["argv"][run["argv"].index("--settings") + 1]
    assert settings(world.call()) == str(world.seat)
    (world.work / ".claude").mkdir()
    (world.work / ".claude" / "settings.json").write_text(json.dumps({"enabledPlugins": {"p@its": True, "it's \"q\"\n@its": True}}))
    (world.work / ".claude" / "settings.local.json").write_text(json.dumps({"enabledPlugins": {"r@its": False}}))
    run, given = world.start("-p", "go")
    for told in (given, world.call()):
        assert json.loads(settings(told)) == {**json.loads(world.seat.read_text()),
                                              "enabledPlugins": {"p@its": False, "it's \"q\"\n@its": False, "r@its": False}}
    assert "p@its" in run.stderr and len(run.stderr.strip().splitlines()) == 1 + hooks
    (world.work / ".claude" / "settings.json").write_text("{ // a remark\n}")
    with pytest.raises(Refused, match="another project"):
        call_agent("go", project=world.work)


def test_who_wrote_a_file_that_counts_no_more_is_told(world):
    root = world.folder.parents[1]
    assert not seat_agent(root)["note"]
    (root / "CLAUDE.local.md").write_text("x")
    assert "CLAUDE.local.md" in seat_agent(root)["note"]


def test_a_plain_name_on_a_link_or_a_folder_is_asked_about_all_the_same(world, tmp_path):
    (tmp_path / "away").write_text("x")
    link = world.folder.parent / "skills" / ".gitkeep"
    link.symlink_to(tmp_path / "away")
    world.refused("a link")
    link.unlink()
    (link / "x").mkdir(parents=True)
    world.refused("hidden")
    (link / "x").rmdir()
    link.rmdir()
    (world.folder.parent / "settings.json").symlink_to(tmp_path / "away")
    world.refused("a link")
