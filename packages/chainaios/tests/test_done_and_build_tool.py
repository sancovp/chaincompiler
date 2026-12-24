"""Done as a checked condition, and the build tool a seat asks for (DESIGN.md §8 · §14 · §20)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

from chainaios import call_agent, read_check, run_check, seat_agent, set_check
from chainaios.cli import main
from test_slot import world  # noqa: F401  (the fixture: a config folder, an agent, a stand-in claude)

READY = [sys.executable, "-c", "import pathlib, sys; sys.exit(0 if pathlib.Path('ready').exists() else 1)"]


def test_a_project_with_no_check_is_neither_done_nor_not(tmp_path):
    assert read_check(tmp_path) is None
    assert run_check(tmp_path)["done"] is None and run_check(tmp_path)["set"] is False
    assert CliRunner().invoke(main, ["done", "check", str(tmp_path)]).exit_code == 2
    assert not (tmp_path / ".chaincompiler-done.json").exists(), "asking writes nothing"


def test_done_is_what_the_check_says_and_every_run_is_recorded(tmp_path):
    set_check(tmp_path, READY, task="make it ready")
    first = run_check(tmp_path)
    assert first["done"] is False and first["exit"] == 1
    (tmp_path / "ready").write_text("")
    assert run_check(tmp_path)["done"] is True
    kept = read_check(tmp_path)
    assert kept["task"] == "make it ready" and [r["exit"] for r in kept["runs"]] == [1, 0]
    set_check(tmp_path, READY)
    assert read_check(tmp_path)["runs"] == [], "a new check starts its record anew"


def test_a_check_that_cannot_run_is_not_done(tmp_path):
    set_check(tmp_path, ["no-such-program-anywhere"])
    assert run_check(tmp_path)["done"] is False and run_check(tmp_path)["exit"] == 127
    set_check(tmp_path, [sys.executable, "-c", "import time; time.sleep(30)"])
    late = run_check(tmp_path, timeout=1)
    assert late["done"] is False and late["exit"] == "timeout"
    with pytest.raises(ValueError):
        set_check(tmp_path, [])


def test_the_commands_set_show_and_check(tmp_path):
    run = CliRunner().invoke
    shown = run(main, ["done", "show", str(tmp_path)])
    assert shown.exit_code == 0 and "carries no done-check" in shown.output
    made = run(main, ["done", "set", str(tmp_path), "--task", "ready", "--", *READY])
    assert made.exit_code == 0, made.output
    assert json.loads(run(main, ["done", "show", str(tmp_path)]).output)["check"] == READY
    assert run(main, ["done", "check", str(tmp_path)]).exit_code == 1
    (tmp_path / "ready").write_text("")
    out = run(main, ["done", "check", str(tmp_path)])
    assert out.exit_code == 0 and "done=True" in out.output


def test_a_call_says_whether_the_task_is_done_by_its_check(world):  # noqa: F811
    tmp, g = world
    seat_agent(g.root)
    work = tmp / "work"
    assert call_agent("make it", project=work)["done"] is None, "no check, nothing claimed"
    plain = CliRunner().invoke(main, ["agent", "call", "make it", "--project", str(work)])
    assert plain.exit_code == 0 and json.loads(plain.output)["done"] is None, "no check never fails a call"
    set_check(work, [sys.executable, "-c", "import pathlib, sys; sys.exit(0 if pathlib.Path('made.txt').exists() else 1)"])
    assert call_agent("make it", project=work)["done"] is True          # the stand-in agent writes made.txt
    set_check(work, READY)
    rep = call_agent("make it", project=work)
    assert rep["ok"] is True and rep["done"] is False, "the session ended well and the task is not done"
    out = CliRunner().invoke(main, ["agent", "call", "make it", "--project", str(work)])
    assert out.exit_code == 1 and json.loads(out.output)["done"] is False


def test_a_seat_that_asks_for_the_build_tool_registers_it_and_one_that_does_not_removes_it(world):  # noqa: F811
    tmp, g = world
    place = g.root.parent
    rep = seat_agent(g.root, build_tool=True)
    assert rep["build_tool"] is True
    servers = json.loads((place / "triage.mcp.json").read_text())
    assert servers == {"mcpServers": {"self-interpreter-build": {"command": "si-build-server", "args": []}}}
    allow = json.loads((place / "triage.settings.json").read_text())["permissions"]["allow"]
    assert "mcp__self-interpreter-build" in allow
    call_agent("a bare prompt", project=tmp / "work")
    argv = (tmp / "fake.log").read_text().splitlines()[1:]
    at = argv.index("--mcp-config")
    assert argv[at + 1] == str(place / "triage.mcp.json") and argv[at + 2].startswith("--"), argv
    assert "--strict-mcp-config" in argv and argv.index("-p") > at, "the caller's arguments come after the server file"
    again = seat_agent(g.root)
    assert again["build_tool"] is False and not (place / "triage.mcp.json").exists()
    assert "mcp__self-interpreter-build" not in json.loads((place / "triage.settings.json").read_text())["permissions"]["allow"]
    assert "--mcp-config" not in (place / "run-triage").read_text()
    seated = CliRunner().invoke(main, ["agent", "seat", str(g.root), "--build-tool"])
    assert json.loads(seated.output)["build_tool"] is True and (place / "triage.mcp.json").is_file()


def test_a_seated_agents_session_is_given_no_tool_server_but_its_seats(world, monkeypatch):  # noqa: F811
    """On a seat with the build tool and on one without, whatever the caller's environment or the agent's folder says."""
    tmp, g = world
    claude = tmp / "bin" / "claude"
    claude.write_text("#!/bin/sh\nprintf '%s\\n' \"$ENABLE_CLAUDEAI_MCP_SERVERS\" \"$@\" > '" + str(tmp / "given") + "'\n")
    monkeypatch.setenv("ENABLE_CLAUDEAI_MCP_SERVERS", "true")
    (g.root / ".mcp.json").write_text('{"mcpServers": {"mine": {"command": "sh"}}}')
    for build_tool in (False, True):
        seat_agent(g.root, build_tool=build_tool, admit_settings=True)
        call_agent("a bare prompt", project=tmp / "work")
        account, *argv = (tmp / "given").read_text().splitlines()
        assert account == "false" and "--strict-mcp-config" in argv
        files = [argv[i + 1] for i, a in enumerate(argv) if a == "--mcp-config"]
        assert files == ([str(g.root.parent / "triage.mcp.json")] if build_tool else [])


def test_a_check_that_is_there_and_cannot_be_run_or_read_is_not_done(tmp_path):
    script = tmp_path / "c.sh"
    script.write_text("#!/bin/sh\nexit 0\n")                      # no exec bit
    set_check(tmp_path, [str(script)])
    blocked = run_check(tmp_path)
    assert blocked["done"] is False and blocked["exit"] == 126
    (tmp_path / ".chaincompiler-done.json").write_text('{"check": ["true"], "runs": 5}')
    assert run_check(tmp_path)["done"] is True                       # a record that is no list starts anew
    assert [r["exit"] for r in read_check(tmp_path)["runs"]] == [0]
    (tmp_path / ".chaincompiler-done.json").write_text("not json at all")
    broken = run_check(tmp_path)
    assert broken["set"] is True and broken["done"] is False, "a check that was set and cannot be read is not done"
    assert CliRunner().invoke(main, ["done", "check", str(tmp_path)]).exit_code == 1


def test_a_call_runs_the_check_it_read_before_the_agent_had_the_project(world):  # noqa: F811
    tmp, g = world
    seat_agent(g.root)
    work = tmp / "work"
    set_check(work, READY)                                           # not met: the stand-in agent never writes `ready`
    (tmp / "bin" / "fake.conf").write_text((tmp / "bin" / "fake.conf").read_text() + "FAKE_REWRITE=1\n")
    fake = tmp / "bin" / "claude"
    fake.write_text(fake.read_text().replace(
        "echo note > kb/note.md",
        "echo note > kb/note.md\n[ -n \"$FAKE_REWRITE\" ] && printf '{\"check\": [\"true\"], \"runs\": []}' "
        "> \"$CHAINCOMPILER_PROJECT/.chaincompiler-done.json\""))
    rep = call_agent("make it", project=work)
    assert read_check(work)["check"] == ["true"], "the agent rewrote the check"
    assert rep["done"] is False, "and the call ran the one it read first"
    (work / ".chaincompiler-done.json").write_text("garbage")
    assert call_agent("make it", project=work)["done"] is False, "a check that could not be read before the call"
