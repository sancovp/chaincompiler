"""The plugin proof's grader, held to its negative controls (`scripts/plugin_proof.py`, DESIGN.md §16).

A baseline session — the plugin's self-interpreter connected, one of its tools answered, a capability skill followed
with its Python run through the skill's uv line into the skill dir the task asks for, as accc packages it, a successful
result — passes. Each bad session plants ONE failure and fails exactly the check it names. Run from the repository root:
`python3 -m pytest scripts/tests`.
"""
from __future__ import annotations

import json
import re
import os
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plugin_proof  # noqa: E402
from plugin_proof import TASK, grade, plugin_dirs  # noqa: E402

import accc  # noqa: E402

REPO = Path(__file__).resolve().parents[2]

V = "0.3.0"
SERVER_TOOL = "mcp__plugin_chaincompiler_self-interpreter__si_reachable"
RUN = 'python3 "/p/chaincompiler/run.py" --with chaincompiler-accc python3'      # the skill's line, the plugin's folder written in
UV = (f"{RUN} - <<'PY'\nimport accc\n"
      f"accc.package('{TASK['name']}', '{TASK['chain']}', out_dir='skills')\nPY")


def event(kind: str, **kw) -> dict:
    return {"type": kind, **kw}


def call(i: int, name: str, inp: dict, result: str, error: bool = False) -> list[dict]:
    return [event("assistant", message={"content": [{"type": "tool_use", "id": f"t{i}", "name": name, "input": inp}]}),
            event("user", message={"content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": result,
                                                 "is_error": error}]})]


TIMED_OUT = ("No matching deferred tools found. Note: these configured MCP servers failed to connect, so their tools are "
             "unavailable for this session: plugin:chaincompiler:self-interpreter (CONNECT_TIMEOUT): \"MCP server "
             "plugin:chaincompiler:self-interpreter connection timed out after 30000ms\".")


def session(status: str = "connected", server_error: bool = False, bash: str = UV,
            extra_servers: tuple = (), writes: tuple = (), search: object = None, server_call: bool = True,
            reads: tuple = ()) -> list[dict]:
    servers = [{"name": f"plugin:chaincompiler:self-interpreter", "status": status}, *extra_servers]
    evs = [event("system", subtype="init", mcp_servers=servers, plugins=[{"name": "chaincompiler"}], skills=[])]
    if search is not None:                    # a tool search first: what it offered, or Claude Code's note
        evs += call(0, "ToolSearch", {"query": "self-interpreter"}, search)
    evs += call(1, "Skill", {"skill": "chaincompiler:forge-attention-chain"}, "Run its Python … ACCC")
    if server_call:
        evs += call(2, SERVER_TOOL, {"root_dir": ".", "root_name": "x"}, "[]", error=server_error)
    evs += call(3, "Bash", {"command": bash}, "skills/debug/SKILL.md")
    for i, path in enumerate(writes, start=4):
        evs += call(i, "Write", {"file_path": path, "content": "---\nname: x\ndescription: y\n---\n"}, "ok")
    for i, (path, text) in enumerate(reads, start=40):
        evs += call(i, "Read", {"file_path": path}, text)
    evs.append(event("result", subtype="success", is_error=False, result="made skills/debug", num_turns=4))
    return evs


@pytest.fixture()
def work(tmp_path: Path) -> Path:
    w = tmp_path / "work"
    accc.package(TASK["name"], TASK["chain"], out_dir=str(w / "skills"))     # the capability's own output
    return w


def graded(tmp_path: Path, work: Path, evs: list[dict], allowed: list[str] = ()) -> dict:
    t = tmp_path / "t.jsonl"
    t.write_text("\n".join(json.dumps(e) for e in evs) + "\n")
    return grade(t, work, V, list(allowed))


def only_failing(g: dict) -> list[str]:
    return sorted(k for k, v in g["checks"].items() if not v)


def test_the_baseline_passes(tmp_path, work):
    g = graded(tmp_path, work, session(), [SERVER_TOOL, "Bash(uv run:*)", "Skill"])
    assert g["pass"] is True, only_failing(g)


def ape_session(line: str) -> list[dict]:
    """A session that followed `make-prompt`, one of the capabilities whose Python is APE's."""
    evs = session(bash=f"{line} python3 - <<'PY'\npass\nPY")
    evs[1:3] = call(1, "Skill", {"skill": "chaincompiler:make-prompt"}, "Run its Python … APE")
    return evs


def test_an_ape_capability_run_through_its_own_skills_uv_line_passes(tmp_path, work):
    text = (REPO / "skills" / "make-prompt" / "SKILL.md").read_text(encoding="utf-8")
    line = re.search(r"`(uv run --no-project --with \S+) python3`", text).group(1)
    g = graded(tmp_path, work, ape_session(line))
    assert g["pass"] is True, only_failing(g)


@pytest.mark.parametrize("bound", ["", ">=0.2.1", ">=0.3.01", "==0.3.0"])
def test_an_ape_capability_run_at_another_bound_fails_that_check(tmp_path, work, bound):
    g = graded(tmp_path, work, ape_session(f'uv run --no-project --with "agent-prompt-engineering{bound}"'))
    assert only_failing(g) == ["its_python_ran_through_its_uv_line"]


@pytest.mark.parametrize("line", [f"uv run --no-project --with chaincompiler-accc=={V} python3",
                                  'python3 "/p/run.py" --with chaincompiler-accc-other python3'])
def test_one_of_our_packages_brought_any_other_way_fails_that_check(tmp_path, work, line):
    g = graded(tmp_path, work, session(bash=UV.replace(RUN, line)))
    assert only_failing(g) == ["its_python_ran_through_its_uv_line"]


def test_a_server_that_failed_to_connect_fails_exactly_that(tmp_path, work):
    g = graded(tmp_path, work, session(status="failed"))
    assert only_failing(g) == ["server_connected"]


def test_a_server_still_connecting_at_the_start_that_then_answers_passes(tmp_path, work):
    # the session's start lists the server `pending`; its tool offered by a search, then answered
    offered = [{"type": "tool_reference", "tool_name": SERVER_TOOL}]
    g = graded(tmp_path, work, session(status="pending", search=offered), [SERVER_TOOL])
    assert g["pass"] is True, only_failing(g)


def test_a_server_that_timed_out_connecting_fails_the_connection_and_its_tool(tmp_path, work):
    # v0.3.1's real failure: pending at the start, Claude Code's note that it timed out, no tool of it ever answered
    g = graded(tmp_path, work, session(status="pending", search=TIMED_OUT, server_call=False))
    assert only_failing(g) == ["server_connected", "server_tool_answered_without_error"]
    assert g["evidence"]["server_failed_to_connect"]


def test_a_failed_to_connect_note_fails_the_connection_whatever_else_answered(tmp_path, work):
    g = graded(tmp_path, work, session(status="pending", search=TIMED_OUT))
    assert only_failing(g) == ["server_connected"]


def test_a_working_session_that_read_the_plugins_own_docs_still_passes(tmp_path, work):
    # the plugin's README and DESIGN name the same words Claude Code's note uses; reading them is no failure
    readme = (Path(__file__).resolve().parents[2] / "REFERENCE.md").read_text(encoding="utf-8")
    assert "failed to connect" in TIMED_OUT and "self-interpreter" in readme
    docs = (("README.md", readme), ("notes.md", "the self-interpreter failed to connect once; " + TIMED_OUT[:40]))
    g = graded(tmp_path, work, session(status="pending", search=[{"type": "tool_reference", "tool_name": SERVER_TOOL}],
                                       reads=docs), [SERVER_TOOL])
    assert g["pass"] is True, only_failing(g)


def test_a_server_that_never_came_up_behind_the_launcher_fails(tmp_path, work):
    # the launcher answered (connected at the start), but every call of the server's tools is the launcher's error
    g = graded(tmp_path, work, session(server_error=True))
    assert only_failing(g) == ["server_tool_answered_without_error"] and g["pass"] is False


def test_a_server_pending_with_no_tool_offered_or_answered_is_not_connected(tmp_path, work):
    g = graded(tmp_path, work, session(status="pending", server_call=False))
    assert only_failing(g) == ["server_connected", "server_tool_answered_without_error"]


def test_a_server_tool_that_returned_an_error_fails_exactly_that(tmp_path, work):
    g = graded(tmp_path, work, session(server_error=True))
    assert only_failing(g) == ["server_tool_answered_without_error"]


def test_python_run_without_the_skills_uv_line_fails_exactly_that(tmp_path, work):
    bash = f"python3 - <<'PY'\nimport accc\naccc.package('{TASK['name']}', '{TASK['chain']}', out_dir='skills')\nPY"
    g = graded(tmp_path, work, session(bash=bash))
    assert only_failing(g) == ["its_python_ran_through_its_uv_line"]


def test_a_uv_line_pinned_to_another_release_fails_exactly_that(tmp_path, work):
    g = graded(tmp_path, work, session(bash=UV.replace("--with chaincompiler-accc", "--with chaincompiler-accc==9.9.9")))
    assert only_failing(g) == ["its_python_ran_through_its_uv_line"]


def test_another_server_granted_a_tool_fails_exactly_that(tmp_path, work):
    other = {"name": "carton", "status": "connected"}
    g = graded(tmp_path, work, session(extra_servers=(other,)), [SERVER_TOOL, "mcp__carton__add_concept"])
    assert only_failing(g) == ["other_servers_granted_no_tool"]


def test_another_server_listed_but_granted_nothing_passes(tmp_path, work):
    other = {"name": "carton", "status": "connected"}
    g = graded(tmp_path, work, session(extra_servers=(other,)), [SERVER_TOOL])
    assert g["pass"] is True and g["evidence"]["other_servers"] == ["carton"]


def test_a_skill_written_by_hand_fails_the_skill_dir_check(tmp_path, work):
    g = graded(tmp_path, work, session(writes=(str(work / "skills" / "debug" / "SKILL.md"),)))
    assert only_failing(g) == ["a_skill_dir_written_whose_frontmatter_parses"]


def test_a_skill_written_from_python_fails_the_skill_dir_check(tmp_path, work):
    # the uv line run on nothing, then the SKILL.md written by Python's open()
    bash = (f"{RUN} -c 'pass' && python3 -c \"open('skills/debug/"
            "SKILL.md', 'w').write('---\\nname: debug\\ndescription: x\\n---\\n')\"")
    g = graded(tmp_path, work, session(bash=bash))
    assert only_failing(g) == ["a_skill_dir_written_whose_frontmatter_parses"]


def test_a_skill_written_by_a_shell_write_fails_the_skill_dir_check(tmp_path, work):
    # the uv line run on nothing, then the SKILL.md written by a shell redirect
    bash = (f"{RUN} -c 'pass' && cat > skills/debug/SKILL.md <<'EOF'\n"
            "---\nname: debug\ndescription: x\n---\nEOF")
    g = graded(tmp_path, work, session(bash=bash))
    assert only_failing(g) == ["a_skill_dir_written_whose_frontmatter_parses"]
    assert g["evidence"]["hand_written_skill_files"]


def test_a_skill_that_is_not_the_capabilitys_output_fails_exactly_that(tmp_path, work):
    (work / "skills" / "debug" / "SKILL.md").write_text("---\nname: debug\ndescription: attend\n---\n\n[A] ⇒ |B|\n")
    g = graded(tmp_path, work, session())
    assert only_failing(g) == ["the_skill_is_the_capabilitys_output"]


def test_reading_the_skill_from_python_is_no_write(tmp_path, work):
    bash = UV + "\npython3 -c \"print(open('skills/debug/SKILL.md').read())\""
    g = graded(tmp_path, work, session(bash=bash), [SERVER_TOOL])
    assert g["pass"] is True, only_failing(g)


def test_the_grade_records_the_seconds_from_the_sessions_start_to_the_servers_answer(tmp_path, work):
    # DESIGN §16: on a cold seat the seconds from the session's start to the server's first answer are recorded with
    # the grade; the init event carries no timestamp, so the start is the one `run` writes beside the transcript
    evs = session()
    for e, ts in zip([e for e in evs if e["type"] in ("assistant", "user")],
                     ["2026-01-01T00:00:%02d.000Z" % s for s in (10, 11, 20, 52, 53, 54, 55, 56)]):
        e["timestamp"] = ts
    t = tmp_path / "t.jsonl"
    t.write_text("\n".join(json.dumps(e) for e in evs) + "\n")
    t.with_suffix(".env.json").write_text(json.dumps({"started_at": "2026-01-01T00:00:00+00:00"}))
    g = grade(t, work, V, [SERVER_TOOL])
    assert g["pass"] is True, only_failing(g)
    assert g["evidence"]["seconds_from_session_start_to_server_answer"] == 52.0     # the server's answer at :52
    assert g["evidence"]["session_start_from"] == "the started_at the seat's run wrote beside the transcript"
    # a transcript from before `run` recorded the start: graded from its first event, and the grade says so
    t.with_suffix(".env.json").unlink()
    g = grade(t, work, V, [SERVER_TOOL])
    assert g["evidence"]["seconds_from_session_start_to_server_answer"] == 42.0     # :10 → :52
    assert g["evidence"]["session_start_from"].startswith("the transcript's first timestamped event")


def test_the_task_file_asks_for_the_skill_the_grader_checks():
    task = (Path(__file__).resolve().parents[1] / "plugin-proof-task.md").read_text(encoding="utf-8")
    assert f"named `{TASK['name']}`" in task and TASK["chain"] in task and "forge-attention-chain" in task


def _with_log(tmp_path: Path, rows: list[str]) -> Path:
    log = tmp_path / "skill-usage.jsonl"
    log.write_text("".join(json.dumps({"skill": r}) + "\n" for r in rows))
    (tmp_path / "t.env.json").write_text(json.dumps({"usage_log": str(log)}))
    return log


def test_a_skill_the_usage_hook_did_not_log_fails_exactly_that(tmp_path, work):
    _with_log(tmp_path, [])
    g = graded(tmp_path, work, session(), [SERVER_TOOL])
    assert only_failing(g) == ["the_usage_hook_logged_each_skill_opened"]
    assert g["evidence"]["skills_opened"] == ["chaincompiler:forge-attention-chain"]


def test_a_skill_the_usage_hook_logged_passes_and_a_run_that_named_no_log_is_not_held_to_it(tmp_path, work):
    _with_log(tmp_path, ["chaincompiler:forge-attention-chain"])
    assert graded(tmp_path, work, session(), [SERVER_TOOL])["pass"] is True
    (tmp_path / "t.env.json").unlink()
    g = graded(tmp_path, work, session(), [SERVER_TOOL])
    assert g["pass"] is True and g["evidence"]["usage_log_named"] is False


def test_the_session_is_given_the_plugin_and_its_dependency():
    # a plugin given by its folder loads only with its dependency beside it
    listed = [{"id": "other@elsewhere", "installPath": "/x/other", "enabled": True},
              {"id": "paia-base-kit@chaincompiler", "installPath": "/x/kit", "enabled": True},
              {"id": "chaincompiler@chaincompiler", "installPath": "/x/cc", "enabled": True}]
    assert plugin_dirs(listed) == ["/x/cc", "/x/kit"] and plugin_proof.lacking(listed) is None
    assert plugin_dirs(listed[2:]) == ["/x/cc"]


@pytest.mark.parametrize("fault, why", [
    ("the dependency switched off", "paia-base-kit is switched off"),
    ("the dependency not installed", "paia-base-kit is not installed"),
    ("the dependency with no folder", "paia-base-kit is not installed"),
    ("the plugin switched off", "chaincompiler is switched off"),
    ("nothing installed", "chaincompiler is not installed and paia-base-kit is not installed"),
])
def test_a_run_whose_session_could_not_load_the_plugin_is_refused_naming_what_it_lacks(tmp_path, monkeypatch, capsys,
                                                                                       fault, why):
    cc = {"id": "chaincompiler@chaincompiler", "installPath": "/x/cc", "enabled": fault != "the plugin switched off"}
    kit = {"id": "paia-base-kit@chaincompiler", "installPath": "/x/kit", "enabled": fault != "the dependency switched off"}
    if fault == "the dependency with no folder":
        kit["installPath"] = ""
    listed = {"nothing installed": [], "the dependency not installed": [cc]}.get(fault, [cc, kit])
    monkeypatch.setattr(plugin_proof, "kit_for_sessions", lambda: None)
    monkeypatch.setattr(plugin_proof, "require_seat", lambda seat: tmp_path)
    monkeypatch.setattr(plugin_proof, "seat_listing", lambda cs, s: (listed, None))
    assert plugin_proof.cmd_run(str(tmp_path), "f", str(tmp_path / "t.jsonl"), [], None) == 1
    assert why in json.loads(capsys.readouterr().out)["why"]
    assert not (tmp_path / "uv-cache").exists()                       # refused before the seat is touched


# ── the base skill package: found, and held to the version a session's seat needs ───────────────────────────────────
def a_kit(folder: Path, version: str) -> Path:
    """A base skill package's plugin folder at `version`, its programs the installed copy's own."""
    real = plugin_proof._find_kit_dir()           # the installed copy, found without filling the run's cache
    (folder / ".claude-plugin").mkdir(parents=True)
    (folder / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "paia-base-kit", "version": version}))
    shutil.copytree(real / "tools", folder / "tools")
    return folder


@pytest.fixture()
def fresh_kit(monkeypatch):
    """Each test finds the base package afresh: nothing named, nothing imported."""
    monkeypatch.setattr(plugin_proof, "_KIT", {})
    monkeypatch.setattr(plugin_proof, "_GIVEN", [])
    monkeypatch.setattr(plugin_proof, "_KIT_DIR", [])
    monkeypatch.delenv("PAIA_BASE_KIT", raising=False)


def test_the_base_kit_named_is_the_one_imported(tmp_path, fresh_kit, monkeypatch):
    kit = a_kit(tmp_path / "kit", "0.2.1")
    monkeypatch.setenv("PAIA_BASE_KIT", str(kit))
    assert plugin_proof.kit_dir() == kit.resolve()
    assert Path(plugin_proof.kit("clean_seat").__file__) == kit.resolve() / "tools" / "clean_seat.py"


def test_a_folder_that_is_not_the_base_kit_is_refused(tmp_path, fresh_kit, monkeypatch):
    (tmp_path / "other").mkdir()
    monkeypatch.setenv("PAIA_BASE_KIT", str(tmp_path / "other"))
    with pytest.raises(plugin_proof.NoBaseKit, match="no tools/clean_seat.py"):
        plugin_proof.kit_dir()


def a_claude(folder: Path, body: str) -> str:
    """A `claude` command on PATH that runs `body` (a shell script's lines) for whatever it is asked."""
    folder.mkdir(parents=True, exist_ok=True)
    exe = folder / "claude"
    exe.write_text("#!/bin/sh\n" + body + "\n")
    exe.chmod(0o755)
    return f"{folder}{os.pathsep}{os.environ.get('PATH', '')}"


def test_a_listing_that_could_not_be_read_is_never_called_an_absent_base_kit(tmp_path, fresh_kit, monkeypatch):
    for body, said in (("echo 'plugin store locked' >&2; exit 3", "exited 3: plugin store locked"),
                       ("echo 'not json'", "did not answer JSON")):
        monkeypatch.setenv("PATH", a_claude(tmp_path / str(len(said)), body))
        monkeypatch.setattr(plugin_proof, "_KIT_DIR", [])
        with pytest.raises(plugin_proof.NoBaseKit) as refused:
            plugin_proof.kit_dir()
        assert "could not read" in str(refused.value) and said in str(refused.value)
        assert "not installed" not in str(refused.value)


def test_the_listing_is_read_once_a_run(tmp_path, fresh_kit, monkeypatch):
    kit = a_kit(tmp_path / "kit", "0.2.1")
    count = tmp_path / "calls"
    listing = json.dumps([{"id": "paia-base-kit@m", "installPath": str(kit)}])
    monkeypatch.setenv("PATH", a_claude(tmp_path / "bin", f"echo x >> '{count}'; echo '{listing}'"))
    assert plugin_proof.kit_dir() == kit and plugin_proof.kit_dir() == kit
    plugin_proof.kit_for_sessions()
    assert count.read_text().count("x") == 1


def test_a_listing_that_hangs_is_refused_as_unread(tmp_path, fresh_kit, monkeypatch):
    monkeypatch.setattr(plugin_proof, "KIT_LISTING_SECONDS", 1)
    monkeypatch.setenv("PATH", a_claude(tmp_path / "bin", "sleep 5"))
    with pytest.raises(plugin_proof.NoBaseKit, match="did not answer in 1 s"):
        plugin_proof.kit_dir()


def test_a_listing_read_without_the_base_kit_says_it_is_not_installed(tmp_path, fresh_kit, monkeypatch):
    monkeypatch.setenv("PATH", a_claude(tmp_path / "bin", "echo '[]'"))
    with pytest.raises(plugin_proof.NoBaseKit, match="not installed on this login"):
        plugin_proof.kit_dir()


def test_a_session_refuses_a_base_kit_whose_seat_keeps_the_plugins_servers_out(tmp_path, fresh_kit, monkeypatch):
    # 0.2.0's seat runs with --strict-mcp-config, which keeps this plugin's own self-interpreter out of the session
    monkeypatch.setenv("PAIA_BASE_KIT", str(a_kit(tmp_path / "old", "0.2.0")))
    with pytest.raises(plugin_proof.NoBaseKit, match="needs 0.2.1 or newer"):
        plugin_proof.kit_for_sessions()


def test_a_session_takes_a_base_kit_at_or_past_the_seat_that_keeps_them(tmp_path, fresh_kit, monkeypatch):
    for v in ("0.2.1", "0.3.0"):
        monkeypatch.setattr(plugin_proof, "_KIT", {})
        monkeypatch.setattr(plugin_proof, "_KIT_DIR", [])
        monkeypatch.setenv("PAIA_BASE_KIT", str(a_kit(tmp_path / v, v)))
        assert plugin_proof.kit_for_sessions().cmd_run


# ── this plugin's own install checks, beyond the seat's ─────────────────────────────────────────────────────────────
def an_install(tmp_path: Path, version: str = V) -> list[dict]:
    """A seat's listing of this plugin's installed copy, made from the repository's own files, and its dependency's."""
    from uvline import server_launch
    cached = tmp_path / "cache" / "chaincompiler"
    shutil.copytree(REPO / "skills", cached / "skills")
    (cached / "server").mkdir(parents=True)
    for f in ("launch.py", "initialize.json", "tools.json", "protocol_versions.json"):
        (cached / "server" / f).write_text("{}")
    (cached / ".mcp.json").write_text(json.dumps({"mcpServers": {"self-interpreter": server_launch()}}))
    (cached / "run.py").write_text("")
    (cached / "packages" / "si").mkdir(parents=True)
    (cached / "packages" / "si" / "pyproject.toml").write_text(f'[project]\nname = "chaincompiler-si"\nversion = "{version}"\n')
    return [{"id": "chaincompiler@chaincompiler", "version": version, "enabled": True, "installPath": str(cached)},
            {"id": "paia-base-kit@chaincompiler", "version": "0.2.1", "enabled": True, "installPath": "/x/kit"}]


def test_an_install_at_the_release_passes_every_own_check(tmp_path):
    checks, _ = plugin_proof.own_install_checks(an_install(tmp_path), V)
    assert all(checks.values()), checks


@pytest.mark.parametrize("fault, failing", [
    ("another version", "listed_enabled_at_the_release"),
    ("no dependency", "its_dependency_installed_and_enabled"),
    ("a nested skill missing", "cached_copy_holds_every_shipped_skill"),
    ("a launcher file missing", "mcp_starts_the_server_it_carries"),
    ("no run.py", "mcp_starts_the_server_it_carries"),
    ("the server asked of PyPI", "mcp_starts_the_server_it_carries"),
    ("the server's package at another release", "mcp_starts_the_server_it_carries"),
    ("the server's package missing", "mcp_starts_the_server_it_carries"),
])
def test_each_own_install_check_fails_on_its_planted_fault(tmp_path, fault, failing):
    listed = an_install(tmp_path)
    cached = Path(listed[0]["installPath"])
    if fault == "another version":
        listed[0]["version"] = "0.0.1"
    elif fault == "no dependency":
        listed = listed[:1]
    elif fault == "a nested skill missing":
        nested = sorted(p for p in (cached / "skills").rglob("SKILL.md") if p.parent.parent != cached / "skills")
        nested[0].unlink()
    elif fault == "a launcher file missing":
        (cached / "server" / "tools.json").unlink()
    elif fault == "no run.py":
        (cached / "run.py").unlink()
    elif fault == "the server asked of PyPI":
        (cached / ".mcp.json").write_text((cached / ".mcp.json").read_text().replace(
            '"--with", "chaincompiler-si"', f'"--from", "chaincompiler-si=={V}"'))
    elif fault == "the server's package missing":
        (cached / "packages" / "si" / "pyproject.toml").unlink()
    else:
        (cached / "packages" / "si" / "pyproject.toml").write_text('[project]\nname = "chaincompiler-si"\nversion = "0.0.1"\n')
    checks, _ = plugin_proof.own_install_checks(listed, V)
    assert sorted(k for k, ok in checks.items() if not ok) == [failing]


# ── the structure check is the base package's own ───────────────────────────────────────────────────────────────────
def test_the_structure_check_is_the_base_packages_release_check(tmp_path, capsys):
    plugin = tmp_path / "p"
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "p", "version": "1.0.0"}))
    ledger = tmp_path / "ledger.json"
    assert plugin_proof.cmd_structure(str(plugin), str(ledger), True, False) == 0
    assert "PASSED  p 1.0.0" in capsys.readouterr().out and "1.0.0" in json.loads(ledger.read_text())
    (plugin / "CLAUDE.md").write_text("x")              # a planted finding, and a changed payload at a recorded version
    assert plugin_proof.cmd_structure(str(plugin), str(ledger), False, False) == 1
    out = capsys.readouterr().out
    assert "a CLAUDE.md at the plugin's root" in out and "the payload changed at version 1.0.0" in out


def test_install_with_a_base_package_that_cannot_tell_an_unread_listing_claims_no_read(tmp_path, monkeypatch):
    from types import SimpleNamespace
    env = lambda **k: k
    def report(cs):
        monkeypatch.setattr(plugin_proof, "kit", lambda module: cs)
        monkeypatch.setattr(plugin_proof, "require_seat", lambda seat: tmp_path)
        monkeypatch.setattr(plugin_proof, "quietly", lambda fn, *a: (0, {}))
        monkeypatch.setattr(plugin_proof, "own_install_checks", lambda listed, version: ({"installed": True}, {}))
        printed = []
        monkeypatch.setattr("builtins.print", lambda *a, **k: printed.append(a[0]))
        plugin_proof.cmd_install(str(tmp_path), "0.0.0", str(tmp_path))
        return json.loads(printed[-1])
    older = SimpleNamespace(seat_env=env, listed=lambda e, s: [], cmd_install=None, strip=lambda text, s: text)
    got = report(older)
    assert "plugin_listing_read" not in got["checks"] and "not told" in got["listing_read"]
    newer = SimpleNamespace(seat_env=env, listed=lambda e, s: [], read_listing=lambda e, s: ([], 0, None),
                            cmd_install=None, strip=lambda text, s: text)
    assert report(newer)["checks"]["plugin_listing_read"] is True


def test_a_seat_listing_that_could_not_be_read_is_never_taken_for_an_empty_one(tmp_path, monkeypatch):
    from types import SimpleNamespace
    env = lambda **k: k
    unread = SimpleNamespace(seat_env=env, read_listing=lambda e, s: ([], 3, "exit 3: could not read the plugin cache"),
                             listed=lambda e, s: [])
    assert plugin_proof.seat_listing(unread, tmp_path) == ([], "exit 3: could not read the plugin cache")
    older = SimpleNamespace(seat_env=env, listed=lambda e, s: [{"id": "x@y"}])
    assert plugin_proof.seat_listing(older, tmp_path) == ([{"id": "x@y"}], None)
    monkeypatch.setattr(plugin_proof, "kit_for_sessions", lambda: unread)
    monkeypatch.setattr(plugin_proof, "require_seat", lambda seat: tmp_path)
    printed = []
    monkeypatch.setattr("builtins.print", lambda *a, **k: printed.append(a[0]))
    assert plugin_proof.cmd_run(str(tmp_path), "p.md", str(tmp_path / "t.jsonl"), [], None) == 1
    why = json.loads(printed[-1])["why"]
    assert "could not be read" in why and "exit 3" in why and "run `install` first" not in why
