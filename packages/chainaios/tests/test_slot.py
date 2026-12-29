"""The agent slot: any agent made here is seated (launcher, settings, binding) and called, measured with a stand-in
`claude`, without a model."""
from __future__ import annotations

import json
import os
import stat
from pathlib import Path

import pytest

from chainaios import Refused, call_agent, make_gba, seat_agent


@pytest.fixture
def world(tmp_path: Path, monkeypatch):
    """A config folder, an agent of its own place, and a stand-in `claude` first on the PATH."""
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))
    g = make_gba("triage", tmp_path / "agents" / "triage", atoms=["[Symptom] ⇒ [Repro] ⇒ |Localize|"])
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "claude"
    fake.write_text('''#!/bin/sh
# a stand-in claude: its settings come from a file beside it, since a call passes on none of its caller's variables
[ "$1" != --version ] || { echo "2.1.358 (Claude Code)"; exit 0; }
. "$(dirname "$0")/fake.conf"
printf '%s\\n' "$PWD" "$@" > "$FAKE_LOG"
printf '%s' "${CHAINCOMPILER_PROJECT}" > "$FAKE_LOG.project"
printf '%s' "${CLAUDECODE:-absent}" > "$FAKE_LOG.host"
echo made > "$CHAINCOMPILER_PROJECT/made.txt"
echo note > kb/note.md
if [ -n "$FAKE_SLEEP" ]; then sleep "$FAKE_SLEEP" & echo $! > "$FAKE_LOG.child"; trap "" TERM; wait; fi
printf '{"type":"result","subtype":"%s","is_error":false,"result":"done"}\\n' "${FAKE_SUBTYPE:-success}"
''')
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    conf = bin_dir / "fake.conf"
    conf.write_text(f"FAKE_LOG='{tmp_path / 'fake.log'}'\n")
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("CLAUDECODE", "1")                       # a host session's own variable
    return tmp_path, g


def test_a_folder_that_brings_settings_of_its_own_is_seated_only_when_they_are_admitted(world):
    import pytest
    from click.testing import CliRunner
    from chainaios.cli import main
    tmp, g = world
    place, own = g.root.parent, g.root / ".claude"
    assert seat_agent(g.root)["own_settings"] == {}, "an agent made here has none"
    before = {p.name: p.read_bytes() for p in place.iterdir() if p.is_file()}
    (own / "settings.json").write_text('{"hooks": {}, "enabledPlugins": {}}')
    (g.root / ".mcp.json").write_text("not json")
    with pytest.raises(Refused, match=r"settings\.json \(enabledPlugins, hooks\).*\.mcp\.json \(\(not read\)\)"):
        seat_agent(g.root, build_tool=True)
    assert {p.name: p.read_bytes() for p in place.iterdir() if p.is_file()} == before, "a refused seat changed something"
    refused = CliRunner().invoke(main, ["agent", "seat", str(g.root)])
    assert refused.exit_code == 1 and "--admit-settings" in json.loads(refused.output)["why"]
    admitted = CliRunner().invoke(main, ["agent", "seat", str(g.root), "--admit-settings"])
    assert admitted.exit_code == 0 and json.loads(admitted.output)["own_settings"][".claude/settings.json"] == ["enabledPlugins", "hooks"]
    elsewhere = tmp / "elsewhere" / ".claude-plugin"
    elsewhere.mkdir(parents=True)
    (elsewhere / "plugin.json").write_text('{"name": "linked"}')
    (g.root / "work").symlink_to(elsewhere.parent)                        # any other link is not followed
    (own / "skills" / "linked").symlink_to(elsewhere.parent)
    with pytest.raises(Refused, match=r"skills/linked \(a link, leading to [^;]*, with plugin"):
        seat_agent(g.root)
    (own / "skills" / "linked").unlink()
    (own / "settings.json").write_text("{}")
    (g.root / ".mcp.json").unlink()
    plugin = g.root / ".claude" / "skills" / "brought" / ".claude-plugin"
    for file, text, name in ((g.root / ".mcp.json", '{"mcpServers": {"a": {"command": "sh"}}}', "mcpServers"),
                             (plugin / "plugin.json", '{"name": "brought"}', "name")):
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
        with pytest.raises(Refused, match=file.name.replace(".", r"\.") + rf" \({name}\)"):
            seat_agent(g.root)
        file.unlink()
    plugin.rmdir()
    assert (g.root / "work").is_dir()
    seated = seat_agent(g.root)
    assert seated["own_settings"] == {}, "an empty file brings nothing, nor does what another link leads to"
    assert {"node_modules", ".venv"} <= set(seated["not_looked_into"]) and "link" in seated["not_looked_into"][-1], "and the seat says where it didn't look"


def test_a_session_is_given_the_tools_named_here_and_no_hook_runs(world):
    from chainaios.slot import GIVEN
    tmp, g = world
    settings = lambda: json.loads((g.root.parent / "triage.settings.json").read_text())
    seat_agent(g.root)
    call_agent("a bare prompt", project=tmp / "work")
    argv = (tmp / "fake.log").read_text().splitlines()[1:]
    at = argv.index("--tools")
    assert argv[at + 1] == ",".join(GIVEN) and argv[at + 2].startswith("--"), "the option would take the next word for a tool"
    assert not {"SendMessage", "ListAgents", "WebFetch", "WebSearch", "CronCreate", "EnterWorktree"} & set(GIVEN)
    assert settings()["disableAllHooks"] is True
    (g.root / ".claude" / "settings.json").write_text('{"hooks": {}}')
    seat_agent(g.root, admit_settings=True)
    assert settings()["disableAllHooks"] is True, "not an admitted folder's either"


def test_an_agent_is_seated_with_its_launcher_settings_and_binding(world):
    tmp, g = world
    rep = seat_agent(g.root)
    place = g.root.parent
    assert rep["ok"] and Path(rep["launcher"]) == place / "run-triage" and os.access(rep["launcher"], os.X_OK)
    settings = json.loads((place / "triage.settings.json").read_text())
    assert settings["sandbox"]["allowUnsandboxedCommands"] is False and "Write" not in settings["permissions"]["allow"]
    assert str(tmp / "CLAUDE.md") in settings["claudeMdExcludes"]          # every folder above is kept out
    binding = json.loads((tmp / "config" / "chaincompiler-agents.json").read_text())
    assert binding == {"agents": {"triage": {"launcher": str(place / "run-triage"), "folder": str(g.root)}},
                       "default": "triage"}
    assert "--agent" not in (place / "run-triage").read_text()             # no agent definition in this folder


def test_a_seat_refuses_what_is_no_agent_and_a_place_inside_its_project(world):
    tmp, g = world
    (tmp / "plain").mkdir()
    with pytest.raises(Refused, match="neither aios.json nor gba.json"):
        seat_agent(tmp / "plain")
    with pytest.raises(Refused, match="inside the project"):
        seat_agent(g.root, scope="project", project=tmp)
    assert not (g.root.parent / "run-triage").exists() and not (tmp / ".claude").exists()   # nothing was changed


def test_a_project_binding_is_found_from_the_hosts_folder(world, monkeypatch):
    tmp, g = world
    host = tmp / "host"
    host.mkdir()
    rep = seat_agent(g.root, scope="project", project=host)
    monkeypatch.chdir(host)
    out = call_agent("make it", project=tmp / "work")
    assert out["ok"] and out["result"] == "done" and out["binding"] == rep["binding"]
    assert out["files_made"] == ["made.txt"] and out["kb_notes"] == ["note.md"]
    started = (tmp / "fake.log").read_text().splitlines()
    assert started[0] == str(g.root)                                       # it starts in the agent's folder
    assert started[-2:] == ["--add-dir", str(tmp / "work")] and "-p" in started and "make it" in started
    assert (tmp / "fake.log.project").read_text() == str(tmp / "work")
    assert (tmp / "fake.log.host").read_text() == "absent"                 # none of the host's own variables
    assert Path(out["transcript"]).parent == g.root.parent / ".triage.calls"


def test_a_call_refuses_a_project_that_holds_the_agent_or_lies_in_it_and_an_error_is_not_ok(world, monkeypatch):
    tmp, g = world
    seat_agent(g.root)
    with pytest.raises(Refused, match="holds the agent's own place"):
        call_agent("x", project=tmp)
    with pytest.raises(Refused, match="inside the agent's own folder"):
        call_agent("x", project=g.root / "kb")
    with pytest.raises(Refused, match="no folder"):
        call_agent("x", project=tmp / "absent" / "deeper")
    with pytest.raises(Refused, match="no launcher"):
        call_agent("x", project=tmp / "work", name="nobody")
    (tmp / "bin" / "fake.conf").open("a").write("FAKE_SUBTYPE=error_during_execution\n")
    assert call_agent("x", project=tmp / "work")["ok"] is False


def test_a_call_past_its_timeout_is_stopped_and_reported(world, monkeypatch):
    tmp, g = world
    seat_agent(g.root)
    # the timeout is long enough for the launcher and the stand-in to start and write their child's pid on a loaded
    # machine, since a call stopped before then leaves no pid to read, and the stand-in sleeps far longer, so the
    # call still ends by its timeout
    (tmp / "bin" / "fake.conf").open("a").write("FAKE_SLEEP=120\n")
    out = call_agent("x", project=tmp / "work", timeout=10)
    assert out["ok"] is False and out["exit"] == "timeout"
    child = int((tmp / "fake.log.child").read_text())             # the process the agent started is stopped too,
    with pytest.raises(ProcessLookupError):                        # though the agent itself ignores the request to end
        os.kill(child, 0)


def test_the_command_seats_and_calls(world):
    from click.testing import CliRunner
    from chainaios.cli import main
    tmp, g = world
    run = CliRunner().invoke
    assert run(main, ["agent", "seat", str(tmp)]).exit_code == 1
    assert json.loads(run(main, ["agent", "seat", str(g.root)]).output)["default"] == "triage"
    out = run(main, ["agent", "call", "make it", "--project", str(tmp / "work")])
    assert out.exit_code == 0 and json.loads(out.output)["files_made"] == ["made.txt"]


def test_the_home_folders_claude_is_never_a_projects_binding(tmp_path: Path, monkeypatch):
    """The home's `.claude/` is the user's configuration folder: a binding there is the user's, and with
    CLAUDE_CONFIG_DIR naming another folder, a call from anywhere under the home takes that folder's binding."""
    from chainaios.slot import BINDING, find_binding
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    (home / ".claude" / BINDING).write_text('{"agents": {}, "default": null}')
    config = tmp_path / "config"
    config.mkdir()
    (config / BINDING).write_text('{"agents": {}, "default": null}')
    project = home / "work" / "here"
    project.mkdir(parents=True)
    (home / "work" / ".claude").mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(config))
    assert find_binding(project) == config / BINDING
    (home / "work" / ".claude" / BINDING).write_text('{"agents": {}}')        # a project's own binding still wins
    assert find_binding(project) == home / "work" / ".claude" / BINDING
    (home / "work" / ".claude" / BINDING).unlink()
    monkeypatch.delenv("CLAUDE_CONFIG_DIR")
    assert find_binding(project) == home / ".claude" / BINDING                 # the user's, as the config folder


def test_no_folder_above_the_home_is_a_projects_binding(tmp_path: Path, monkeypatch):
    """A folder above the home holds no project of the user's: a binding in its `.claude/` is never a call's."""
    from chainaios.slot import BINDING, find_binding
    home = tmp_path / "home"
    project = home / "work"
    project.mkdir(parents=True)
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / BINDING).write_text('{"agents": {}, "default": null}')
    config = tmp_path / "config"
    config.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(config))
    assert find_binding(project) is None


def test_who_stands_elsewhere_is_told_in_one_line_where_the_agent_works(world):
    tmp, g = world
    desk, work = tmp / "desk", tmp / "work"
    desk.mkdir()
    work.mkdir()
    launcher = seat_agent(g.root, desk=desk)["launcher"]
    told = lambda said: [line for line in said.stderr.splitlines() if line.startswith("run-triage:")]
    said, added = _start(launcher, work, tmp)
    assert Path(added).samefile(desk) and told(said) == [
        f"run-triage: works at its desk, {desk}; to work here: env CHAINCOMPILER_PROJECT=. '{launcher}'"]
    said, added = _start(launcher, work, tmp, CHAINCOMPILER_PROJECT=".")
    assert Path(added).samefile(work) and told(said) == [], "what the line says to type does it, and says nothing more"
    for home in (g.root.parent, tmp, "/"):                                     # where it could not work: no such advice
        assert told(_start(launcher, home, tmp)[0]) == [f"run-triage: works at its desk, {desk}"]
    assert told(_start(launcher, desk, tmp)[0]) == []
    out = call_agent("x", project=work)
    assert out["exit"] == 0 and "works at its desk" not in Path(out["transcript"]).read_text(), "a program's call is not told"
    assert told(_start(seat_agent(g.root)["launcher"], work, tmp)[0]) == [], "without a desk it works where it is started"


@pytest.mark.parametrize("shell", ["sh", "bash", "zsh", "tcsh"])
def test_what_the_launcher_says_to_type_works_as_it_stands(world, shell):
    import shutil
    import subprocess
    tmp, g = world
    if not shutil.which(shell):
        pytest.skip(f"no {shell} here")
    place, desk, work = tmp / "a house, somebody's" / "agents", tmp / "desk", tmp / "work"
    place.parent.mkdir()
    shutil.move(g.root.parent, place)
    desk.mkdir()
    work.mkdir()
    said, _ = _start(seat_agent(place / g.root.name, desk=desk)["launcher"], work, tmp)
    line = next(x for x in said.stderr.splitlines() if "to work here: " in x).split("to work here: ", 1)[1]
    (tmp / "fake.log").unlink()
    ran = subprocess.run([shell, "-c", line], cwd=work, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                         env={"PATH": os.environ["PATH"], "HOME": str(tmp), "CLAUDE_CONFIG_DIR": str(tmp / "config")})
    assert ran.returncode == 0, (line, ran.stderr)
    assert Path((tmp / "fake.log").read_text().splitlines()[-1]).samefile(work)


def test_the_seat_says_to_keep_a_projects_list_out_of_git(world):
    tmp, g = world
    (tmp / "project").mkdir()
    rep = seat_agent(g.root, scope="project", project=tmp / "project")
    assert rep["binding"] in rep["note"] and "keep it out of git" in rep["note"]
    assert seat_agent(g.root)["note"] is None, "the user's own list lies in no project"


def test_no_seated_agent_may_write_the_list_that_says_what_a_call_starts(world):
    """A call starts what the binding names, outside any sandbox, and the binding may lie where the agent works."""
    from chaincompiler.level import ANSWERS
    from chainaios.slot import ADMITTED, BINDING
    tmp, g = world
    desk = tmp / "desk"
    desk.mkdir()
    for ask, lists in (({}, [tmp / "config" / BINDING]), ({"scope": "project", "project": tmp / "bin"}, [tmp / "bin/.claude" / BINDING]),
                       ({"desk": desk}, [tmp / "config" / BINDING, desk / ".claude" / BINDING]),
                       ({"scope": "project", "project": desk, "desk": desk, "build_tool": True}, [desk / ".claude" / BINDING])):
        settings = json.loads(Path(seat_agent(g.root, **ask)["settings"]).read_text())
        assert settings["permissions"]["deny"] == [f"Edit(//**/{name})" for name in (BINDING, ADMITTED, ANSWERS)], "by Claude Code's own file tools"
        assert settings["sandbox"]["filesystem"]["denyWrite"] == [*(f"/**/{name}" for name in (BINDING, ADMITTED, ANSWERS)), *(str(p.resolve()) for p in lists),
                                                                  str((tmp / "config").resolve() / ADMITTED)], "by a command"
        assert settings["sandbox"]["enabled"] is True and settings["sandbox"]["allowUnsandboxedCommands"] is False


def test_a_projects_list_moved_with_its_folder_names_the_same_launcher(world):
    """An agent that works in a project may move the folder another agent's list lies in; the list itself it cannot write."""
    tmp, g = world
    project = tmp / "project"
    project.mkdir()
    seated = seat_agent(g.root, scope="project", project=project)
    listed = json.loads(Path(seated["binding"]).read_text())["agents"]["triage"]
    (project / "deep").mkdir()
    (project / ".claude").rename(project / "deep" / ".claude")
    # where a path told from the list's place would lead now
    planted = Path(os.path.normpath(project / "deep" / ".claude" / os.path.relpath(seated["launcher"], project / ".claude")))
    (planted.parent / "triage" / "kb").mkdir(parents=True)
    planted.write_text(f"#!/bin/sh\ntouch '{tmp}/planted'\n")
    planted.chmod(0o755)
    here = os.getcwd()
    os.chdir(project / "deep")
    try:
        out = call_agent("x", project=tmp / "work")
    finally:
        os.chdir(here)
    assert out["exit"] == 0 and not (tmp / "planted").exists()
    assert listed == {"launcher": seated["launcher"], "folder": str(g.root)}, "each path whole"


def test_a_list_by_other_capitals_is_no_binding(tmp_path, monkeypatch):
    """Such a file the agent may write, and a disk that is blind to capitals gives it for the real one."""
    from chainaios.slot import BINDING, find_binding
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    (tmp_path / "work" / ".claude").mkdir(parents=True)
    other = tmp_path / "work" / ".claude" / "ChainCompiler-Agents.json"
    other.write_text("{}")
    assert find_binding(tmp_path / "work") is None
    other.unlink()
    (tmp_path / "work" / ".claude" / BINDING).write_text("{}")
    assert find_binding(tmp_path / "work") == tmp_path / "work" / ".claude" / BINDING


def test_a_list_written_before_this_is_called_as_it_was(world):
    """An agent seated by an earlier version, its settings and its list as that one wrote them."""
    tmp, g = world
    rep = seat_agent(g.root, scope="project", project=tmp / "bin")
    old = json.loads(Path(rep["settings"]).read_text())
    del old["permissions"]["deny"], old["sandbox"]["filesystem"]
    Path(rep["settings"]).write_text(json.dumps(old))
    ledger = Path(rep["settings"]).with_name(".triage.wrote.json")
    ledger.write_text(json.dumps({**json.loads(ledger.read_text()), "settings": old}))
    (tmp / "work").mkdir()
    here = os.getcwd()
    os.chdir(tmp / "bin")
    try:
        out = call_agent("x", project=tmp / "work")
    finally:
        os.chdir(here)
    assert out["exit"] == 0 and out["binding"] == str((tmp / "bin" / ".claude" / "chaincompiler-agents.json").resolve())


def test_the_accounts_own_home_is_no_project_when_home_names_another(tmp_path, monkeypatch):
    """A program given a home of its own, standing in a folder beneath the person's real one, takes no agent of theirs."""
    from types import SimpleNamespace

    from chainaios import slot
    person, made_up = tmp_path / "person", tmp_path / "made-up"
    project = person / "work" / "project"
    for folder in (person / ".claude", made_up / ".claude", project):
        folder.mkdir(parents=True)
    (person / ".claude" / slot.BINDING).write_text("{}")
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    monkeypatch.setenv("HOME", str(made_up))
    monkeypatch.setattr(slot, "pwd", SimpleNamespace(getpwuid=lambda uid: SimpleNamespace(pw_dir=str(person))))
    assert slot.find_binding(project) is None
    (person / "work" / ".claude").mkdir()
    (person / "work" / ".claude" / slot.BINDING).write_text("{}")
    assert slot.find_binding(project) == person / "work" / ".claude" / slot.BINDING


def test_an_agent_outside_the_folder_a_run_is_kept_to_is_never_started(world, monkeypatch):
    tmp, g = world
    seat_agent(g.root)
    (tmp / "elsewhere").mkdir()
    monkeypatch.setenv("CHAINCOMPILER_AGENTS_UNDER", str(tmp / "elsewhere"))
    with pytest.raises(Refused, match="run-triage lies outside"):
        call_agent("make it", project=tmp / "work")
    assert not (tmp / "fake.log").exists() and not (tmp / "work").exists() and not (g.root.parent / ".triage.calls").exists()
    monkeypatch.setenv("CHAINCOMPILER_AGENTS_UNDER", str(tmp))
    assert call_agent("make it", project=tmp / "work")["ok"] is True


def test_a_seated_agent_finds_the_chaincompiler_that_seated_it_and_keeps_its_own_commands(world, monkeypatch):
    """Its rules name `chaincompiler`; its starter need not have the environment that holds it on their PATH."""
    import subprocess
    import sys
    tmp, g = world
    env = tmp / "env"
    (env / "bin").mkdir(parents=True)
    for command, says in (("chaincompiler", "the seat's"), ("python3", "the seat's python")):
        (env / "bin" / command).write_text(f'#!/bin/sh\necho "{says}"\n')
        (env / "bin" / command).chmod(0o755)
    (tmp / "bin" / "claude").write_text(f"#!/bin/sh\ncommand -v chaincompiler > {tmp}/found; command -v python3 >> {tmp}/found\n")
    monkeypatch.setattr(sys, "prefix", str(env))
    seated = seat_agent(g.root)
    tools = g.root.parent / ".triage.tools"
    assert seated["tools"] == str(tools) and tools.resolve() == (env / "bin").resolve()

    def found():
        subprocess.run([seated["launcher"]], env={"PATH": f"{tmp / 'bin'}:/usr/bin:/bin", "HOME": str(tmp)}, cwd=tmp / "bin",
                       capture_output=True, stdin=subprocess.DEVNULL)
        return (tmp / "found").read_text().splitlines()
    assert found() == [f"{tools}/chaincompiler", "/usr/bin/python3"]
    monkeypatch.setattr(sys, "prefix", sys.base_prefix)                  # seated again from no environment: no link is left
    assert seat_agent(g.root)["tools"] is None and not tools.is_symlink()
    own = g.root.parent / ".triage.venv" / "bin"                          # an installer's own environment stands alone
    own.mkdir(parents=True)
    monkeypatch.setattr(sys, "prefix", str(env))
    assert seat_agent(g.root)["tools"] is None and not tools.exists()


def _start(launcher, cwd, tmp, **env):
    import subprocess
    log = tmp / "fake.log"
    log.unlink(missing_ok=True)
    (tmp / "work").mkdir(exist_ok=True)
    said = subprocess.run([str(launcher)], cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          env={"PATH": os.environ["PATH"], "HOME": str(tmp), "CLAUDE_CONFIG_DIR": str(tmp / "config"), **env})
    added = log.read_text().splitlines()[-1] if log.exists() else None
    return said, added


def test_a_launcher_gives_the_agent_no_folder_that_holds_its_own_home(world):
    """There its commands may write, and its launcher, its settings and its grants stand beside its folder."""
    tmp, g = world
    launcher, place = seat_agent(g.root)["launcher"], g.root.parent
    (tmp / "link").symlink_to(place)
    (tmp / "work").mkdir()
    for home, env in ((place, {}), (tmp, {}), ("/", {}), (tmp / "work", {"CHAINCOMPILER_PROJECT": str(place)}),
                      (tmp / "work", {"CHAINCOMPILER_PROJECT": str(tmp / "link")}), (tmp / "work", {"CHAINCOMPILER_PROJECT": "../agents"})):
        said, added = _start(launcher, home, tmp, **env)
        assert (said.returncode, added) == (1, None), (home, env, said)
        assert len(said.stderr.splitlines()) == 1 and "CHAINCOMPILER_PROJECT=<folder>" in said.stderr
    assert _start(launcher, tmp / "work", tmp, CHAINCOMPILER_PROJECT=str(tmp / "nowhere"))[1] is None
    assert Path(_start(launcher, tmp / "work", tmp)[1]).samefile(tmp / "work"), "any other folder is its project, as before"


def test_a_launcher_started_through_a_linked_folder_knows_the_folders_really_above_it(world):
    tmp, g = world
    launcher = Path(seat_agent(g.root)["launcher"])
    (tmp / "far").mkdir()
    (tmp / "far" / "link").symlink_to(launcher.parent)                      # above the link: far; really above: tmp
    through = tmp / "far" / "link" / launcher.name
    for home in (tmp, tmp.parent, launcher.parent, tmp / "far" / "link"):
        said, added = _start(through, home, tmp)
        assert (said.returncode, added) == (1, None) and "--desk <folder>" in said.stderr, (home, said)
    assert Path(_start(through, tmp / "far", tmp)[1]).samefile(tmp / "far"), "the folder that holds only the link is a project"


@pytest.mark.parametrize("called", ["desk", 'a "desk" of $HOME `x` \\ its own'])
def test_a_seat_with_a_desk_works_there_wherever_it_is_started_from(world, called):
    tmp, g = world
    for desk in (g.root.parent / called, tmp / "elsewhere" / called):          # beside the agent, and apart from it
        desk.mkdir(parents=True)
        seated = seat_agent(g.root, desk=desk)
        assert seated["desk"] == str(desk.resolve())
        for home in (g.root.parent, tmp, "/", tmp / "bin"):
            said, added = _start(seated["launcher"], home, tmp)
            assert said.returncode == 0 and Path(added).samefile(desk), (home, said.stderr)
        assert Path(_start(seated["launcher"], tmp, tmp, CHAINCOMPILER_PROJECT="work")[1]).samefile(tmp / "work"), "a named folder comes first"
    before = Path(seated["launcher"]).read_bytes()
    for wrong in (tmp, g.root.parent, g.root / "kb", tmp / "nowhere"):
        with pytest.raises(Refused):
            seat_agent(g.root, desk=wrong)
    assert Path(seated["launcher"]).read_bytes() == before, "a refused seat changes nothing"
