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
    (own / "settings.local.json").write_text("not json")
    with pytest.raises(Refused, match=r"settings\.json \(enabledPlugins, hooks\).*settings\.local\.json \(\(not read\)\)"):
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
    (own / "skills" / "work").symlink_to(tmp)                             # nor is a linked skill walked
    (own / "skills" / "linked").symlink_to(elsewhere.parent)
    with pytest.raises(Refused, match=r"skills/linked/\.claude-plugin/plugin\.json"):
        seat_agent(g.root)
    (own / "skills" / "linked").unlink()
    (own / "settings.json").write_text("{}")
    (own / "settings.local.json").unlink()
    plugin = g.root / ".claude" / "skills" / "brought" / ".claude-plugin"
    for file, text, name in ((g.root / ".mcp.json", '{"mcpServers": {"a": {"command": "sh"}}}', "mcpServers"),
                             (plugin / "plugin.json", '{"name": "brought"}', "name")):
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
        with pytest.raises(Refused, match=file.name.replace(".", r"\.") + rf" \({name}\)"):
            seat_agent(g.root)
        file.unlink()
    assert (g.root / "work").is_dir() and (own / "skills" / "work" / "elsewhere").is_dir()
    assert seat_agent(g.root)["own_settings"] == {}, "an empty file brings nothing, nor does what another link leads to"


def test_a_session_is_given_the_tools_named_here_and_no_hook_runs_but_an_admitted_folders(world):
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
    assert "disableAllHooks" not in settings()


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


def test_a_project_binding_is_relative_and_found_from_the_hosts_folder(world, monkeypatch):
    tmp, g = world
    host = tmp / "host"
    host.mkdir()
    rep = seat_agent(g.root, scope="project", project=host)
    binding = json.loads(Path(rep["binding"]).read_text())
    assert not os.path.isabs(binding["agents"]["triage"]["launcher"])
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
