"""record.py — the record of every AIOS made on this machine (DESIGN.md §14).

The navigator works over it, so a caller never has to know a tree's folder beforehand. `make_gba` writes an entry
when it makes an agent, and `Aios.make` and `Aios.adopt` when they make or adopt one; an entry whose folder no longer
carries its manifest — `aios.json`, or a GBA's `gba.json` — is left out of what a read returns, and out of the file
the next time the record is written. The record is one
JSON file in the user's Claude Code configuration folder (`CLAUDE_CONFIG_DIR`, else the home's `.claude`), or wherever
`CHAINCOMPILER_AIOS_RECORD` names; inside a test run it is a scratch file.

Several programs write it at once — every make, each seated agent's launcher, each call — so a write is one writer's
from its read to its end (a lock on the file's folder) and lands whole (a new file put in the old one's place), by the market package's
`onewriter`, and what the
file holds that this module does not read is never lost by a write.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path

from ccmarket.onewriter import one_writer, write_whole

MANIFESTS = ("aios.json", "gba.json")


def is_aios(root: str | Path) -> bool:
    """Whether a folder carries an AIOS's manifest: `aios.json` (made or adopted) or a GBA's `gba.json`."""
    return any((Path(root) / m).is_file() for m in MANIFESTS)


def read_manifest(path: Path) -> dict:
    """An agent's manifest, as the mapping it is; `OSError` naming the file when it holds none."""
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise OSError(f"{path} cannot be read as a manifest: {exc}") from exc
    if not isinstance(manifest, dict):
        raise OSError(f"{path} is no manifest: it holds no mapping")
    return manifest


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
    # a record another program wrote is read as data: anything that is not a list of rows naming a folder is left out
    return [row for row in map(_row, rows) if row] if isinstance(rows, list) else []


def unread(path: str | Path) -> str | None:
    """Why a record file that is there cannot be read as one, or None when it can, or is not there."""
    try:
        rows = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as exc:
        return f"{path} cannot be read: {exc}"
    return None if isinstance(rows, list) else f"{path} is no record: it holds no list of rows"


def _row(r) -> dict | None:
    """One row as this module reads it, every field text — its `at` only where it has one — or None for anything that
    names no folder."""
    if not (isinstance(r, dict) and isinstance(r.get("root"), str) and r["root"]):
        return None
    return {"name": str(r.get("name") or Path(r["root"]).name), "domain": str(r.get("domain") or ""), "root": r["root"],
            **({"at": str(r["at"])} if r.get("at") else {})}


def _held(path: Path) -> list:
    """The rows the file holds, as they stand, for a write to keep. A file that is there and is no list of rows is put
    aside beside itself, `<its name>.unread`, never written over: what it held may be a person's to mend."""
    try:
        text = path.read_bytes()
    except FileNotFoundError:
        return []
    if not text.strip():
        return []
    try:
        rows = json.loads(text)
    except ValueError:
        rows = None
    if isinstance(rows, list):
        return rows
    aside, n = path.with_name(f"{path.name}.unread"), 1
    while aside.exists():
        n += 1
        aside = path.with_name(f"{path.name}.unread-{n}")
    os.replace(path, aside)
    return []


def record_aios(root: str | Path, *, domain: str, name: str | None = None, path: Path | None = None,
                at: str | None = None) -> dict:
    """Add (or update, by folder) the entry of one AIOS, leaving out every row whose folder no longer holds its
    manifest. Returns the entry. An agent is named by its domain — what
    it was made to be — and by its folder's name only when it has no domain: a folder is where it was put, and an
    agent made at `<project>/agent` is not named `agent`. `at` is when it was made or adopted, now unless given; an
    agent made again at its folder has a new one. What its own row held besides stays, and every other row as it
    stands, one this module cannot read among them."""
    path = Path(os.path.realpath(path or record_path()))           # a record kept behind a link is written behind it
    root = Path(root).resolve()
    at = datetime.now(timezone.utc).isoformat() if at is None else at
    entry = {"name": name or domain or root.name, "domain": domain, "root": str(root), **({"at": at} if at else {})}
    with one_writer(path):
        read, others, own = [], [], {}
        for held in _held(path):
            row = _row(held)
            if row is None:
                others.append(held)
            elif row["root"] == entry["root"]:
                own = held
            elif is_aios(row["root"]):                                      # a removed agent leaves with this write
                read.append(held)
        read.append({**own, **entry})
        write_whole(path, sorted(read, key=lambda r: _row(r)["name"]) + others)
    return entry


MADE = "made-agents.json"       # a seated agent's own record, in its `kb/`: what it made, until a run's end carries it out


def carry(source: str | Path, *, path: Path | None = None) -> list[dict]:
    """Carry the rows of another record file into the user's record: every agent `source` names whose folder still
    holds its manifest. A seated agent's commands write only in its folder and the project, so what it makes is
    recorded in its own `kb/`; its launcher and its call, which run outside its sandbox, carry those rows out when
    the run ends. Returns the rows carried; a `source` that is missing or unreadable carries none."""
    rows = [r for r in _load(Path(source)) if Path(r["root"]).is_absolute() and is_aios(r["root"])]
    return [record_aios(r["root"], domain=r["domain"], name=r["name"], path=path, at=r.get("at", "")) for r in rows]


def list_aioses(query: str | None = None, *, path: Path | None = None) -> list[dict]:
    """The AIOSes the record holds whose folder still carries its manifest, by name; `query` filters."""
    rows = [r for r in _load(path or record_path()) if is_aios(r["root"])]
    if query:
        q = query.lower()
        rows = [r for r in rows if q in r["name"].lower() or q in str(r.get("domain", "")).lower()]
    return sorted(rows, key=lambda r: r["name"])
