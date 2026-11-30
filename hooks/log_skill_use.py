#!/usr/bin/env python3
"""The usage hook: one line per skill a session opens, appended to the usage log (DESIGN.md §16, Skill OS).

Claude Code runs this after every use of the Skill tool (hooks.json, `PostToolUse`, matcher `Skill`) and gives it the
event as JSON on standard input. It needs the standard library alone, so it starts at once and costs a session
nothing; `ccmarket usage` reads what it writes. The log is `skill-usage.jsonl` in Claude Code's own configuration
folder (`CLAUDE_CONFIG_DIR`, else the home's `.claude`), or the file `CHAINCOMPILER_SKILL_USAGE` names. It never
fails the tool call it follows: whatever goes wrong, it exits 0 and writes nothing.
"""
from __future__ import annotations

import datetime
import json
import os
import sys
from pathlib import Path


def usage_path() -> Path:
    named = os.environ.get("CHAINCOMPILER_SKILL_USAGE")
    if named:
        return Path(named)
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "skill-usage.jsonl"


def row(event: dict) -> dict | None:
    """The log line of one hook event, or None when the event is no use of a skill."""
    if event.get("tool_name") != "Skill":
        return None
    asked = event.get("tool_input") or {}
    skill = asked.get("skill") or asked.get("command") or asked.get("name")
    if not isinstance(skill, str) or not skill.strip():
        return None
    return {"at": datetime.datetime.now().isoformat(timespec="seconds"), "skill": skill.strip(),
            "session": str(event.get("session_id") or ""), "cwd": str(event.get("cwd") or "")}


def main() -> int:
    try:
        line = row(json.loads(sys.stdin.read() or "{}"))
        if line is not None:
            path = usage_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(line, sort_keys=True) + "\n")
    except Exception:           # a usage log is never worth a failed tool call
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
