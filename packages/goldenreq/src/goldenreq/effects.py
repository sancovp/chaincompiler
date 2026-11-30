"""effects.py — the promotion effects, dispatched ONLY on an accepted verdict.

`dispatch` routes an accepted request to its effect by `kind`. An effect is the
thing the gauge was NOT allowed to do itself; here it runs because a handler
accepted. Each returns an `outcome` dict that verdict.py stores in the record.

Each of the four has a real target: `chain-golden` the agent's own KB note, `pack-grade-bump` the next grade
(a pure result personapack applies), `rule-adopt` rulecatcher's adopt path on the store the request names, and
`template-promote` the canonical set, a folder of skill folders with its index. An effect that cannot reach its
target raises, and `accept` then records nothing: the request stays pending.
"""
from __future__ import annotations

from pathlib import Path

# the personapack activation_grade ladder, BEST → WORST.
# Mirror of personapack.entry.GRADES (kept as a literal so goldenreq stays
# dependency-free; a drift here is caught by the pack-grade-bump test).
PACK_GRADES: tuple[str, ...] = ("tested-with-receipt", "proven-in-forge", "seed")


def dispatch(request: dict, *, by: str, **kwargs) -> dict:
    """Route an ACCEPTED request to its promotion effect. Returns the outcome dict."""
    kind = request.get("kind")
    if kind == "chain-golden":
        return mark_chain_golden(request, by=by, **kwargs)
    if kind == "pack-grade-bump":
        new_grade = bump_pack_grade(request.get("requested_promotion") or _current_from(request))
        return {"effect": "pack-grade-bump", "new_grade": new_grade,
                "note": "pure result — personapack applies it to the PackEntry"}
    if kind == "rule-adopt":
        return adopt_rule(request, by=by, **kwargs)
    if kind == "template-promote":
        return promote_template(request, by=by, **kwargs)
    raise ValueError(f"no effect for kind {request.get('kind')!r}")


def _current_from(request: dict) -> str:
    # if requested_promotion wasn't a grade, fall back to the weakest rung
    return "seed"


# ── chain-golden: append an ACCEPTED-BY marker into the GBA KB note ──────────
def mark_chain_golden(request: dict, *, by: str, **_) -> dict:
    """Write the golden marker into the GBA KB.

    `candidate_id` is the path to the graded KB note (a `kb/<topic>.md`, headed
    with a `glyphs:` grade line — see chainaios bandit.kb_instructions). We
    APPEND an ACCEPTED-BY line; we NEVER rewrite the agent's own notes. The
    marker is what turns "the gauge claims 🏆🏆" into "a handler certified it
    golden" — the thing self-folding used to do without authority.
    """
    note = Path(request["candidate_id"])
    if not note.exists():
        raise FileNotFoundError(f"KB note not found: {note}")
    marker = (f"\nACCEPTED-BY: {by} — goldenized on request {request['request_id']} "
              f"(promotion: {request.get('requested_promotion')}); "
              f"evidence: {', '.join(request.get('evidence', [])) or 'none'}. 🏆🏆 → golden\n")
    with open(note, "a", encoding="utf-8") as f:
        f.write(marker)
    return {"effect": "chain-golden", "kb_note": str(note), "marker": marker.strip()}


# ── pack-grade-bump: a PURE function personapack applies itself ──────────────
def bump_pack_grade(current_grade: str) -> str:
    """Return the next-higher personapack `activation_grade`, or the same grade
    if already at the top. PURE — personapack constructs the new PackEntry with it.

    Ladder (best→worst): tested-with-receipt > proven-in-forge > seed.
    A bump moves ONE rung toward tested-with-receipt.
    """
    if current_grade not in PACK_GRADES:
        raise ValueError(f"grade {current_grade!r} not in {PACK_GRADES}")
    i = PACK_GRADES.index(current_grade)
    return PACK_GRADES[max(0, i - 1)]


# ── rule-adopt: rulecatcher's own adopt path, on the rules the request names ──
def _rule_target(candidate_id: str, db: str | None) -> tuple[str, list[int]]:
    """Read `<rulecatcher db>#<rule id>[,<rule id>…]` — the candidate a `rule-adopt` request names. `db=`
    names the store when the candidate holds the ids alone."""
    store, _, ids = candidate_id.rpartition("#")
    store = db or store
    try:
        rule_ids = [int(i) for i in ids.split(",") if i.strip()]
    except ValueError:
        rule_ids = []
    if not store or not rule_ids:
        raise ValueError(f"rule-adopt: the candidate {candidate_id!r} names no rules — write it "
                         f"<rulecatcher db>#<rule id>[,<rule id>…], or pass db= with the ids alone")
    return store, rule_ids


def adopt_rule(request: dict, *, by: str, db: str | None = None, **_) -> dict:
    """Adopt the candidate rules through rulecatcher's own adopt path (`rulecatcher.engine.adopt_rules`), so a rule
    that was adopted before for the same prefix is displaced and every change is a decision in the rule's history,
    made by the handler and sourced to this gate. Every rule the request names must exist, or nothing is adopted and
    the request stays pending. rulecatcher is imported here, when an adopt is ruled, so the gate itself needs
    nothing installed (`pip install "goldenreq[rules]"` brings it)."""
    store, rule_ids = _rule_target(str(request["candidate_id"]), db)
    if not Path(store).is_file():
        raise FileNotFoundError(f"rule-adopt: no rulecatcher store at {store}")
    try:
        from rulecatcher.db import connect, fetch_rule
        from rulecatcher.engine import adopt_rules
    except ImportError as e:
        raise ImportError('rule-adopt needs rulecatcher: pip install "goldenreq[rules]"') from e
    with connect(store) as cx:
        rows = {i: fetch_rule(cx, i) for i in rule_ids}
        unknown = [i for i, row in rows.items() if row is None]
        if unknown:
            raise ValueError(f"rule-adopt: {store} holds no rule {unknown}; nothing was adopted")
        before = {i: str(row["status"]) for i, row in rows.items()}
        adopt_rules(cx, rule_ids, actor=by, source="goldenreq",
                    reason=f"goldenization request {request['request_id']}")
        after = {i: str(fetch_rule(cx, i)["status"]) for i in rule_ids}
    return {"effect": "rule-adopt", "store": str(store),
            "rules": [{"id": i, "was": before[i], "now": after[i]} for i in rule_ids]}


# ── template-promote: a candidate skill folder copied into the canonical set ──
CANONICAL_INDEX = "canonical.json"


def promote_template(request: dict, *, by: str, canonical: str | None = None, **_) -> dict:
    """Promote a candidate template — a skill folder holding a `SKILL.md` — into the canonical set: a folder of
    skill folders with one index, `canonical.json`, that says who accepted each and on which request. The candidate
    is copied whole under its own name; a canonical template of that name with other bytes is refused, never
    overwritten, since a promotion adds and a replacement is a new name. `canonical=` names the set, else the
    `GOLDENREQ_CANONICAL` environment variable."""
    import json
    import os
    import shutil
    candidate = Path(str(request["candidate_id"]))
    if not (candidate / "SKILL.md").is_file():
        raise FileNotFoundError(f"template-promote: {candidate} is no skill folder (it holds no SKILL.md)")
    target = canonical or os.environ.get("GOLDENREQ_CANONICAL")
    if not target:
        raise ValueError("template-promote: name the canonical set — canonical=<folder>, or GOLDENREQ_CANONICAL")
    root = Path(target)
    dest = root / candidate.name

    def files(folder: Path) -> dict[str, bytes]:
        return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}

    if dest.exists() and files(dest) != files(candidate):
        raise ValueError(f"template-promote: the canonical set already holds another '{candidate.name}'; "
                         f"promote the candidate under a new name")
    root.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        shutil.copytree(candidate, dest)
    index = root / CANONICAL_INDEX
    rows = json.loads(index.read_text(encoding="utf-8")) if index.is_file() else []
    row = {"name": candidate.name, "accepted_by": by, "request_id": request["request_id"],
           "promotion": request.get("requested_promotion"), "evidence": list(request.get("evidence", []))}
    rows = [r for r in rows if r.get("name") != candidate.name] + [row]
    index.write_text(json.dumps(sorted(rows, key=lambda r: r["name"]), indent=2) + "\n", encoding="utf-8")
    return {"effect": "template-promote", "canonical": str(dest), "index": str(index)}
