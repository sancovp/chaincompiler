"""Publishing to a registry — the one list a marketplace is.

`publish()` adds or updates an entry of a registry document (`registry.json`: a name, a parent, entries), the same
document the contribution gate checks and the federation walk reads: there is no second, local list. A published entry
lands `unverified` with its provenance; marked `public`, it fires the `notify` hook, where a hosted service plugs in.
This module holds no network code of its own.
"""
from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path
from typing import Callable

from .onewriter import one_writer, write_whole
from .registry import KINDS, load_registry, new_registry
from .registry import search as _search


def publish(registry: str | Path, name: str, path: str | Path, *, kind: str = "skill", public: bool = False,
            version: str = "0.1.0", tags: list[str] | None = None, repo: str | None = None, by: str = "author",
            notify: Callable[[dict], None] | None = None, now: str | None = None,
            registry_name: str | None = None, kinds: tuple[str, ...] = KINDS) -> dict:
    """Add (or update, by name) an entry in the registry at `registry`, making the document when it is absent. A
    republished entry keeps the trust it had: only `promote` raises it. It keeps its `repo` too, unless that was no
    more than the path it was published at: then it moves with the new path. Fires `notify` when the entry is public.
    `kinds` are the kinds an entry may be of, ChainCompiler's own unless a layer gives its own."""
    if kind not in kinds:
        raise ValueError(f"kind must be one of {tuple(kinds)}, got {kind!r}")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("an entry needs a name")
    registry = Path(registry)
    at = now or _dt.datetime.now().isoformat(timespec="seconds")
    with one_writer(registry):
        data = (load_registry(registry) if registry.is_file()
                else new_registry(registry_name or registry.resolve().parent.name))
        old = next((e for e in data["entries"] if e.get("name") == name), {})
        kept = old.get("repo") if old.get("repo") != old.get("manifest") else None
        entry = {"name": name, "kind": kind, "repo": repo or kept or str(Path(path)),
                 "manifest": str(Path(path)), "version": version, "trust": old.get("trust", "unverified"),
                 "public": public, "tags": list(tags or []),
                 "provenance": {**old.get("provenance", {}), "by": old.get("provenance", {}).get("by", by),
                                "published_at": at}}
        data["entries"] = [e for e in data["entries"] if e.get("name") != name] + [entry]
        write_whole(registry, data)
    if public and notify is not None:
        notify(entry)
    return entry


def search(registry: str | Path, query: str | None = None, *, public_only: bool = False,
           min_trust: str = "unverified") -> list[dict]:
    """The entries of a registry whose name or tags hold `query`, at or above a trust floor."""
    if not Path(registry).is_file():
        return []
    rows = _search(registry, query, min_trust=min_trust)
    return [r for r in rows if r.get("public")] if public_only else rows


def log_notify(log_path: str | Path) -> Callable[[dict], None]:
    """A local stand-in for a hosted notifier: append each public publish to a log."""
    def _notify(entry: dict) -> None:
        p = Path(log_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
    return _notify
