"""The marketplace as a git repo: registry.json + a contribution gate.

The registry is DATA (pointers), never code we run. A contribution is a PR that
ADDS entries — and the gate enforces the locked policy:

  - new entries must land `unverified` (promotion is maintainer-only)
  - contributions may not change another entry's trust, remove others' entries,
    rename/re-parent the registry, or change anything of it but its entries
  - an entry a maintainer promoted keeps every field it was promoted with: its trust
    was given to what it pointed at, so what it points at is the maintainer's to change
  - every entry carries provenance
  - nothing a contribution adds or changes holds a secret

`promote()` is the separate, maintainer-only step that flips trust upward. This
is "validate → queue → gated promote" — no auto-merge of agent-loadable content.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import datetime as _dt
import json
import re
from pathlib import Path
from typing import Any

# what a registry lists: the kinds it has always taken, a federated child marketplace (`registry`), and the five
# kinds an instance of ChainCompiler makes — an AIOS, a skillchain, a chain of reasoning, an attention chain, a syntax
KINDS = ("skill", "tree", "exchange", "mcp", "registry", "aios", "skillchain", "cor", "ac", "syntax")
MADE_KINDS = ("aios", "skillchain", "cor", "ac", "syntax")
TRUST = ("unverified", "verified", "featured")
_REQUIRED = ("name", "kind", "repo")
# a credential by the shape its issuer gives it: what it is called → how it is written
SECRETS = {
    "a GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})",
    "an API key": r"\bsk-[A-Za-z0-9_-]{20,}|\b[rs]k_[A-Za-z0-9_]{16,}|\bAIza[A-Za-z0-9_-]{30,}",
    "an AWS access key": r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "a Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "a PyPI token": r"\bpypi-[A-Za-z0-9_-]{40,}",
    "an npm token": r"\bnpm_[A-Za-z0-9]{30,}",
    "a Hugging Face token": r"\bhf_[A-Za-z0-9]{30,}",
    "a private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "a login inside an address": r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]+@",
}


@dataclass
class Entry:
    name: str
    kind: str
    repo: str
    manifest: str = ""
    version: str = "0.1.0"
    trust: str = "unverified"
    provenance: dict = field(default_factory=dict)


def load_registry(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _by_name(data: dict) -> dict[str, dict]:
    return {e["name"]: e for e in data.get("entries", [])}


def validate_registry(data: dict, *, kinds: tuple[str, ...] = KINDS) -> list[str]:
    """Schema check on a registry document. `kinds` are the kinds an entry may be of: a layer that lists its own gives them."""
    errs: list[str] = []
    if not isinstance(data.get("name"), str) or not data["name"].strip():
        errs.append("registry: missing string `name`")
    if "parent" not in data:
        errs.append("registry: missing `parent` (use null at the root)")
    if not isinstance(data.get("entries"), list):
        errs.append("registry: `entries` must be a list")
        return errs
    seen: set[str] = set()
    for i, e in enumerate(data["entries"]):
        tag = e.get("name", f"#{i}")
        for f in _REQUIRED:
            if not e.get(f) or isinstance(e[f], str) and not e[f].strip():
                errs.append(f"entry {tag}: missing `{f}`")
        if e.get("kind") not in kinds:
            errs.append(f"entry {tag}: kind must be one of {tuple(kinds)}")
        if e.get("trust", "unverified") not in TRUST:
            errs.append(f"entry {tag}: trust must be one of {TRUST}")
        if e.get("name") in seen:
            errs.append(f"entry {tag}: duplicate name")
        seen.add(e.get("name"))
    return errs


# a field that names a credential, whatever the shape of what it holds
SECRET_FIELD = re.compile(r"(?:^|[_-])(?:password|passwd|secret|token|api_?key|access_?key|private_?key)(?:$|[_-])", re.I)


def secrets_in(value: Any) -> list[str]:
    """What each secret found anywhere in `value` is — a string, or a list or mapping of them, keys included — by its
    name in `SECRETS`, never the secret itself; and each field that names a credential and holds something. A secret of
    a shape neither knows passes, so whoever accepts an entry still reads it."""
    if isinstance(value, dict):
        named = [f"a field that names a credential, `{k}`" for k, v in value.items() if v and SECRET_FIELD.search(str(k))]
        return sorted({*named, *(what for pair in value.items() for x in pair for what in secrets_in(x))})
    if isinstance(value, (list, tuple)):
        return sorted({what for part in value for what in secrets_in(part)})
    return [what for what, shape in SECRETS.items() if re.search(shape, str(value))]


def validate_contribution(base: dict, head: dict, *, actor: str | None = None,
                          kinds: tuple[str, ...] = KINDS) -> list[str]:
    """Gate a PR's registry change. Empty list = a valid (queued, unverified) contribution. `kinds` as `validate_registry`
    takes them."""
    errs = validate_registry(head, kinds=kinds)
    if errs:
        return errs
    if head.get("name") != base.get("name"):
        errs.append("contribution may not rename the registry")
    if head.get("parent") != base.get("parent"):
        errs.append("contribution may not change the registry parent")
    for key in sorted((head.keys() | base.keys()) - {"name", "parent", "entries"}):
        if head.get(key) != base.get(key):
            errs.append(f"contribution changes `{key}`: it may add entries and nothing else of the registry")
            errs += [f"`{key}` holds {what}: take it out and revoke it" for what in secrets_in(head.get(key))]
    b, h = _by_name(base), _by_name(head)
    for name in h.keys() - b.keys():                      # ADDED
        e = h[name]
        if e.get("trust", "unverified") != "unverified":
            errs.append(f"new entry {name!r} must be `unverified` (promotion is maintainer-only)")
        if not (e.get("provenance") or {}).get("by"):
            errs.append(f"new entry {name!r} must carry provenance.by")
    for name in b.keys() - h.keys():                      # REMOVED
        errs.append(f"contribution removes existing entry {name!r} (maintainer-only)")
    for name in b.keys() & h.keys():                      # MODIFIED
        if h[name].get("trust") != b[name].get("trust"):
            errs.append(f"contribution changes trust of {name!r} (maintainer-only — use promote)")
        elif h[name] != b[name] and b[name].get("trust", "unverified") != "unverified":
            errs.append(f"contribution changes {name!r}, which is `{b[name]['trust']}`: its trust was given to what it "
                        f"held then (maintainer-only)")
    for name, e in h.items():
        if e != b.get(name):
            errs += [f"entry {name!r} holds {what}: take it out and revoke it" for what in secrets_in(e)]
    return errs


def promote(path: str | Path, name: str, *, to: str = "verified", by: str | None = None,
            now: str | None = None) -> Entry:
    """Maintainer-only: flip an entry's trust. Direct (not via PR)."""
    if to not in TRUST:
        raise ValueError(f"trust must be one of {TRUST}")
    from .onewriter import one_writer, write_whole      # here, since the gate runs from this file alone
    p = Path(path)
    with one_writer(p):
        data = load_registry(p)
        for e in data.get("entries", []):
            if e["name"] == name:
                e["trust"] = to
                e.setdefault("provenance", {})["promoted_by"] = by or "maintainer"
                e["provenance"]["promoted_at"] = now or _dt.datetime.now().isoformat(timespec="seconds")
                write_whole(p, data)
                return Entry(**{k: e.get(k) for k in ("name", "kind", "repo", "manifest", "version", "trust", "provenance")})
    raise KeyError(f"no entry named {name!r}")


def search(path: str | Path, query: str | None = None, *, min_trust: str = "unverified") -> list[dict]:
    """Consumer view with a trust floor. Raises `ValueError` for a floor that is no trust level."""
    if min_trust not in TRUST:
        raise ValueError(f"trust must be one of {TRUST}")
    floor = TRUST.index(min_trust)
    rows = [e for e in load_registry(path).get("entries", []) if TRUST.index(e.get("trust", "unverified")) >= floor]
    if query:
        q = query.lower()
        rows = [e for e in rows if q in e["name"].lower() or any(q in t.lower() for t in e.get("tags", []))]
    return rows


def new_registry(name: str, parent: str | None = None) -> dict:
    """An empty registry document."""
    return {"name": name, "parent": parent, "entries": []}


# ── the contribution gate, whole, on the standard library alone ─────────────────────────────────────────────────────
def at_ref(ref: str, path: Path) -> dict | None:
    """The registry document at `path` as the git ref `ref` holds it; None when the ref holds none."""
    import subprocess
    path = Path(path)
    top = subprocess.run(["git", "-C", str(path.resolve().parent), "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True)
    if top.returncode != 0:
        return None
    rel = path.resolve().relative_to(Path(top.stdout.strip()).resolve()).as_posix()
    shown = subprocess.run(["git", "-C", top.stdout.strip(), "show", f"{ref}:{rel}"], capture_output=True, text=True)
    if shown.returncode != 0:
        return None
    try:
        return json.loads(shown.stdout)
    except ValueError:
        return None


def gate(path: Path, base_ref: str) -> tuple[list[str], int]:
    """The contribution gate: the pull request's registry at `path`, read as data, against the one `base_ref` holds
    (none there: an empty registry of the same name). Returns the refusals and the count of entries it adds."""
    head = load_registry(Path(path))
    base = at_ref(base_ref, Path(path)) or {"name": head.get("name"), "parent": head.get("parent"), "entries": []}
    added = len({e["name"] for e in head.get("entries", [])} - {e["name"] for e in base.get("entries", [])})
    return validate_contribution(base, head), added


def _main(argv: list[str]) -> int:
    """`python3 registry.py validate-registry [PATH] [--base REF]` — the gate run from this file alone, so
    `contribute.yml` runs the base branch's copy with no install and nothing but the standard library."""
    import argparse
    ap = argparse.ArgumentParser(prog="registry.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate-registry")
    v.add_argument("path", nargs="?", default="registry.json")
    v.add_argument("--base", default="origin/main")
    a = ap.parse_args(argv)
    errs, added = gate(Path(a.path), a.base)
    if errs:
        print("✗ contribution rejected:")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"✓ contribution OK — {added} new entry(ies) queued as `unverified` (awaiting maintainer promotion).")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(_main(sys.argv[1:]))
