"""The plugin's usage hook: one line per skill opened, never a failed tool call (DESIGN.md §16)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / "hooks" / "log_skill_use.py"


def _run(event: str, log: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(HOOK)], input=event, capture_output=True, text=True,
                          env={"CHAINCOMPILER_SKILL_USAGE": str(log), "PATH": "/usr/bin:/bin"})


def test_a_skill_use_is_one_line_of_the_log(tmp_path):
    log = tmp_path / "deep" / "usage.jsonl"
    event = {"tool_name": "Skill", "tool_input": {"skill": "chaincompiler:forge-cor"}, "session_id": "s1",
             "cwd": "/somewhere"}
    assert _run(json.dumps(event), log).returncode == 0
    assert _run(json.dumps(event), log).returncode == 0
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    assert [(r["skill"], r["session"]) for r in rows] == [("chaincompiler:forge-cor", "s1")] * 2
    assert all(r["at"] for r in rows)


def test_anything_else_writes_nothing_and_still_exits_zero(tmp_path):
    log = tmp_path / "usage.jsonl"
    for event in ("not json at all", "", json.dumps({"tool_name": "Read", "tool_input": {"file_path": "x"}}),
                  json.dumps({"tool_name": "Skill", "tool_input": {}}), json.dumps([1, 2])):
        done = _run(event, log)
        assert done.returncode == 0 and done.stdout == ""
    assert not log.exists()


def test_the_hook_is_registered_after_the_skill_tool_and_needs_only_the_standard_library():
    registered = json.loads((ROOT / "hooks" / "hooks.json").read_text())["hooks"]["PostToolUse"]
    assert [h["matcher"] for h in registered] == ["Skill"]
    command = registered[0]["hooks"][0]["command"]
    assert "${CLAUDE_PLUGIN_ROOT}/hooks/log_skill_use.py" in command
    assert command.startswith("uv run "), "the hook runs through uv, the plugin's one prerequisite"
    assert command.rstrip().endswith("|| true"), "a machine where the hook cannot run must fail no tool call"
    imported = {line.split()[1].split(".")[0] for line in HOOK.read_text().splitlines()
                if line.startswith(("import ", "from "))}
    assert imported <= {"__future__", "datetime", "json", "os", "sys", "pathlib"}


def test_what_the_hook_writes_is_what_ccmarket_reads(tmp_path):
    from ccmarket.usage import usage_counts
    log = tmp_path / "usage.jsonl"
    _run(json.dumps({"tool_name": "Skill", "tool_input": {"skill": "chaincompiler:forge-cor"}, "session_id": "s"}), log)
    assert [(c["skill"], c["uses"]) for c in usage_counts(log)] == [("forge-cor", 1)]
