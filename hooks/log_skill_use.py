#!/usr/bin/env python3
"""The usage hook: one line per skill a session opens, appended to the usage log (DESIGN.md §16, Skill OS).

Claude Code runs this after every use of the Skill tool (hooks.json, `PostToolUse`, matcher `Skill`) and gives it the
event as JSON on standard input. It needs the standard library alone, so it starts at once and costs a session
nothing; `ccmarket usage` reads what it writes. The log is `skill-usage.jsonl` in Claude Code's own configuration
folder, or the file `CHAINCOMPILER_SKILL_USAGE` names. Claude Code gives a hook no variable naming that folder, so it
is read from the event: the folder that holds the `projects/` folder the session's transcript is in; then
`CLAUDE_CONFIG_DIR`, then the home's `.claude`. It never
fails the tool call it follows: whatever goes wrong, it exits 0 and writes nothing.
"""
from __future__ import annotations

import datetime
import json
import os
import sys
from pathlib import Path


def config_dir(event: dict) -> Path:
    """Claude Code's configuration folder for the session the event came from."""
    transcript = event.get("transcript_path")
    if isinstance(transcript, str) and transcript and Path(transcript).expanduser().is_absolute():
        for folder in Path(transcript).expanduser().parents:
            if folder.name == "projects":
                return folder.parent
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def usage_path(event: dict | None = None) -> Path:
    named = os.environ.get("CHAINCOMPILER_SKILL_USAGE")
    if named:
        return Path(named)
    return config_dir(event or {}) / "skill-usage.jsonl"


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
        event = json.loads(sys.stdin.read() or "{}")
        line = row(event)
        if line is not None:
            path = usage_path(event)
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(line, sort_keys=True) + "\n")
    except Exception:           # a usage log is never worth a failed tool call
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
