"""The usage log — the observe half of keeping a skill tree (DESIGN.md §15 · §16).

The plugin's usage hook (`hooks/log_skill_use.py`) appends one line per skill a session opens. This module reads
that log: how often each skill was used, when last, and — against the skills a tree holds — which were never used.
With the reports queue (`reports.py`) it is what whoever improves a tree works from.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path


def usage_path() -> Path:
    """Where the usage hook writes: the file `CHAINCOMPILER_SKILL_USAGE` names, else `skill-usage.jsonl` in Claude
    Code's own configuration folder, as `CLAUDE_CONFIG_DIR` or the home gives it. The hook writes to the same named file,
    and else to the configuration folder its session's transcript is in, which is this one unless the session was
    started with another."""
    named = os.environ.get("CHAINCOMPILER_SKILL_USAGE")
    if named:
        return Path(named)
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "skill-usage.jsonl"


def read_usage(path: str | Path | None = None) -> list[dict]:
    """Every line of the log that is a use of a skill; a line that is not one is left out."""
    path = Path(path) if path is not None else usage_path()
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and isinstance(row.get("skill"), str) and row["skill"]:
            rows.append(row)
    return rows


def _bare(skill: str) -> str:
    """A skill's own name: a plugin's skill is used as `<plugin>:<skill>`, and a tree's node is `<coord>-<name>`.
    A tree's coordinates start at its root, `0`, so only a `0`, `0.1`, `0.1.2` prefix is a coordinate: a skill
    named `2024-review` keeps its name."""
    name = skill.rsplit(":", 1)[-1]
    return _COORD.sub("", name) or name


_COORD = re.compile(r"^0(?:\.\d+)*-")


def usage_counts(path: str | Path | None = None) -> list[dict]:
    """One row per skill, most used first: its name, how often it was used, in how many sessions, and when last."""
    by: dict[str, dict] = {}
    for row in read_usage(path):
        entry = by.setdefault(_bare(row["skill"]), {"skill": _bare(row["skill"]), "uses": 0, "sessions": set(),
                                                    "last": ""})
        entry["uses"] += 1
        if row.get("session"):
            entry["sessions"].add(row["session"])
        entry["last"] = max(entry["last"], str(row.get("at") or ""))
    return sorted(({**e, "sessions": len(e["sessions"])} for e in by.values()),
                  key=lambda e: (-e["uses"], e["skill"]))


def skills_under(root: str | Path) -> list[str]:
    """The name of every skill a folder holds — each `SKILL.md`'s folder, a tree's coordinate left off."""
    return sorted({_bare(p.parent.name) for p in Path(root).rglob("SKILL.md")})


def never_used(root: str | Path, path: str | Path | None = None) -> list[str]:
    """The skills under `root` the log holds no use of — what a tree carries and nobody opens."""
    used = {e["skill"] for e in usage_counts(path)}
    return [s for s in skills_under(root) if s not in used]
