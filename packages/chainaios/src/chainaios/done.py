"""Done is a checked condition, never a felt convergence (DESIGN.md §8).

A task handed to agents — one agent, or several siblings routing work to each other — is finished when a check
passes against what was made: a test exits 0, a search finds the artifact, an agent checks closed. Which agent runs
next is judgment; the stop is the check. The check is one command, kept with the project it is about in
`.chaincompiler-done.json`, set by whoever hands out the task and run by anyone: an agent while it works, and the
agent slot's call once the agent has ended. Standard library only.
"""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

FILE = ".chaincompiler-done.json"
KEPT_RUNS = 50


def set_check(project: str | Path, command: list[str], *, task: str = "") -> dict:
    """Record the command whose exit 0 means the task in `project` is done. It replaces a check set before and
    starts its record of runs anew. Raises `ValueError` for an empty command."""
    command = [str(part) for part in command]
    if not command or not command[0].strip():
        raise ValueError("a done-check is a command: give at least its program")
    project = Path(project).expanduser().resolve()
    project.mkdir(parents=True, exist_ok=True)
    kept = {"task": task, "check": command, "runs": []}
    (project / FILE).write_text(json.dumps(kept, indent=2) + "\n", encoding="utf-8")
    return kept


def read_check(project: str | Path) -> dict | None:
    """The done-check `project` carries, or None when it carries none or one that cannot be read."""
    path = Path(project).expanduser() / FILE
    try:
        kept = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return kept if isinstance(kept, dict) and isinstance(kept.get("check"), list) and kept["check"] else None


def run_check(project: str | Path, *, timeout: int = 600, check: list[str] | None = None, task: str = "") -> dict:
    """Run the project's done-check in the project's folder and say whether the task is done: `done` is True on
    exit 0, False on any other end — a non-zero exit, a program that is not there or cannot be run, a run past
    `timeout`, a check file that is there and cannot be read — and None when the project carries no check. `check`
    is the command to run in place of the one the file holds now: a caller that read the check before handing the
    project to an agent runs the one it read, whatever the agent left in the file; `task` is the line it read with it.
    Every run is added to the check's own record, the last fifty kept, with its command where that is not the one the
    file holds. A file that is gone is written again as the check that ran; a file that is there and cannot be read is
    left as it stands."""
    project = Path(project).expanduser().resolve()
    kept = read_check(project)
    if kept is None and check is None:
        if (project / FILE).exists():          # a check was set, and what is there now says nothing
            return {"set": True, "done": False, "exit": None, "check": None,
                    "output": f"{FILE} cannot be read as a done-check"}
        return {"set": False, "done": None, "exit": None, "output": "", "check": None}
    command = [str(part) for part in (check if check is not None else kept["check"])]
    unreadable = kept is None and (project / FILE).exists()
    kept = kept or {"task": task, "check": command, "runs": []}
    try:
        ran = subprocess.run(command, cwd=project, capture_output=True, text=True, timeout=timeout,
                             stdin=subprocess.DEVNULL)
        code, output = ran.returncode, (ran.stdout + ran.stderr)[-2000:]
    except FileNotFoundError as exc:
        code, output = 127, str(exc)
    except OSError as exc:                     # there, and not runnable
        code, output = 126, str(exc)
    except subprocess.TimeoutExpired:
        code, output = "timeout", f"the check ran past {timeout} seconds"
    runs = kept.get("runs") if isinstance(kept.get("runs"), list) else []
    kept["runs"] = runs[-(KEPT_RUNS - 1):] + [
        {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "exit": code,
         **({} if command == kept["check"] else {"check": command})}]
    try:
        if not unreadable:
            (project / FILE).write_text(json.dumps(kept, indent=2) + "\n", encoding="utf-8")
    except OSError:                       # a record that cannot be written never changes the answer
        pass
    return {"set": True, "done": code == 0, "exit": code, "output": output, "check": command,
            "task": kept.get("task", "")}
