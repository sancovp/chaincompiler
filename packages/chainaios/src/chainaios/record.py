"""record.py — the record of every AIOS made on this machine (DESIGN.md §14).

The navigator works over it, so a caller never has to know a tree's folder beforehand. `make_gba` writes an entry
when it makes an agent, and `Aios.make` and `Aios.adopt` when they make or adopt one; an entry whose folder no longer
carries its manifest — `aios.json`, or a GBA's `gba.json` — is left out of what a read returns, and out of the file
the next time the record is written. The record is one
JSON file in the user's Claude Code configuration folder (`CLAUDE_CONFIG_DIR`, else the home's `.claude`), or wherever
`CHAINCOMPILER_AIOS_RECORD` names; inside a test run it is a scratch file.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

MANIFESTS = ("aios.json", "gba.json")


def is_aios(root: str | Path) -> bool:
    """Whether a folder carries an AIOS's manifest: `aios.json` (made or adopted) or a GBA's `gba.json`."""
    return any((Path(root) / m).is_file() for m in MANIFESTS)


def record_path() -> Path:
    named = os.environ.get("CHAINCOMPILER_AIOS_RECORD")
    if named:
        return Path(named)
    if "PYTEST_CURRENT_TEST" in os.environ:        # a test run never writes the user's own record
        import tempfile
        return Path(tempfile.gettempdir()) / f"chaincompiler-aioses-test-{os.getppid()}.json"
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "chaincompiler-aioses.json"


def _load(path: Path) -> list[dict]:
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(rows, list):       # a record another program wrote is read as data: anything that is not a
        return []                        # list of rows naming a folder is left out, and every field is text
    return [{"name": str(r.get("name") or Path(r["root"]).name), "domain": str(r.get("domain") or ""), "root": r["root"]}
            for r in rows if isinstance(r, dict) and isinstance(r.get("root"), str) and r["root"]]


def record_aios(root: str | Path, *, domain: str, name: str | None = None, path: Path | None = None) -> dict:
    """Add (or update, by folder) the entry of one AIOS, leaving out every row whose folder no longer holds its
    manifest. Returns the entry. An agent is named by its domain — what
    it was made to be — and by its folder's name only when it has no domain: a folder is where it was put, and an
    agent made at `<project>/agent` is not named `agent`."""
    path = path or record_path()
    root = Path(root).resolve()
    entry = {"name": name or domain or root.name, "domain": domain, "root": str(root)}
    # a row whose folder no longer holds its manifest leaves the record with this write: a removed agent is gone
    rows = [r for r in _load(path) if r["root"] != entry["root"] and is_aios(r["root"])] + [entry]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sorted(rows, key=lambda r: r["name"]), indent=2) + "\n", encoding="utf-8")
    return entry


MADE = "made-agents.json"       # a seated agent's own record, in its `kb/`: what it made, until a run's end carries it out


def carry(source: str | Path, *, path: Path | None = None) -> list[dict]:
    """Carry the rows of another record file into the user's record: every agent `source` names whose folder still
    holds its manifest. A seated agent's commands write only in its folder and the project, so what it makes is
    recorded in its own `kb/`; its launcher and its call, which run outside its sandbox, carry those rows out when
    the run ends. Returns the rows carried; a `source` that is missing or unreadable carries none."""
    rows = [r for r in _load(Path(source)) if Path(r["root"]).is_absolute() and is_aios(r["root"])]
    return [record_aios(r["root"], domain=r["domain"], name=r["name"], path=path) for r in rows]


def list_aioses(query: str | None = None, *, path: Path | None = None) -> list[dict]:
    """The AIOSes the record holds whose folder still carries its manifest, by name; `query` filters."""
    rows = [r for r in _load(path or record_path()) if is_aios(r["root"])]
    if query:
        q = query.lower()
        rows = [r for r in rows if q in r["name"].lower() or q in str(r.get("domain", "")).lower()]
    return sorted(rows, key=lambda r: r["name"])
