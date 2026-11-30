"""A merged snapshot import leaves a rule's status and its history in agreement (DESIGN.md §3)."""
from __future__ import annotations

import json

from rulecatcher.db import connect, upsert_candidate_rule
from rulecatcher.models import CandidateRule
from rulecatcher.snapshot import UNDATED, export_scope_snapshot, import_scope_snapshot

PREFIX = ("[", "A", "]")


def _rule(status: str, scope: str) -> CandidateRule:
    return CandidateRule(rule_type="next_kind", prefix=PREFIX, expected_token="OPERATOR", support=3, total=3,
                         confidence=1.0, evidences=(), status=status, scope=scope)


def _snapshot(decisions: list[dict], status: str = "adopted") -> dict:
    return {"format": "rulecatcher-scope-v1", "scope": "theirs", "artifacts": [], "observed_transitions": [],
            "rules": [{"rule_type": "next_kind", "prefix": list(PREFIX), "expected_token": "OPERATOR", "support": 3,
                       "total": 3, "confidence": 1.0, "status": status, "evidence": []}],
            "decisions": decisions}


def _decision(new: str, at: str | None, previous: str = "pending") -> dict:
    d = {"rule_type": "next_kind", "prefix": list(PREFIX), "expected_token": "OPERATOR", "previous_status": previous,
         "new_status": new, "automatic": False, "actor": "them", "source": None, "reason": None}
    if at is not None:
        d["created_at"] = at
    return d


def _status(cx, scope: str = "mine") -> str:
    return cx.execute("SELECT status FROM candidate_rules WHERE scope = ?", (scope,)).fetchone()["status"]


def _history(cx, scope: str = "mine") -> list[str]:
    return [r["new_status"] for r in cx.execute(
        "SELECT new_status FROM rule_decisions WHERE scope = ? ORDER BY created_at, id", (scope,))]


def test_a_rule_adopted_in_the_snapshot_and_pending_in_the_target_is_adopted_after_a_merge(tmp_path):
    with connect(str(tmp_path / "rc.db")) as cx:
        upsert_candidate_rule(cx, _rule("pending", "mine"))
        import_scope_snapshot(cx, _snapshot([_decision("adopted", "2026-01-02 00:00:00")]), target_scope="mine")
        assert _history(cx) == ["adopted"]
        assert _status(cx) == "adopted", "the history says adopted while the status says pending"


def test_the_latest_decision_wins_whichever_side_made_it(tmp_path):
    with connect(str(tmp_path / "rc.db")) as cx:
        upsert_candidate_rule(cx, _rule("pending", "mine"))
        import_scope_snapshot(cx, _snapshot([_decision("adopted", "2026-01-02 00:00:00")]), target_scope="mine")
        # the target then rejects it, later; an older snapshot merged afterwards must not bring `adopted` back
        import_scope_snapshot(cx, _snapshot([_decision("rejected", "2026-03-01 00:00:00", "adopted")], "rejected"),
                              target_scope="mine")
        import_scope_snapshot(cx, _snapshot([_decision("adopted", "2026-01-02 00:00:00")]), target_scope="mine")
        assert _history(cx) == ["adopted", "rejected"]
        assert _status(cx) == "rejected"


def test_a_rule_nothing_ever_decided_keeps_the_targets_status(tmp_path):
    with connect(str(tmp_path / "rc.db")) as cx:
        upsert_candidate_rule(cx, _rule("pending", "mine"))
        import_scope_snapshot(cx, _snapshot([], status="adopted"), target_scope="mine")
        assert _status(cx) == "pending"


def test_an_undated_decision_imports_once_and_is_the_oldest(tmp_path):
    with connect(str(tmp_path / "rc.db")) as cx:
        upsert_candidate_rule(cx, _rule("pending", "mine"))
        snap = _snapshot([_decision("adopted", None)])
        import_scope_snapshot(cx, snap, target_scope="mine")
        import_scope_snapshot(cx, snap, target_scope="mine")
        stamps = [r["created_at"] for r in cx.execute("SELECT created_at FROM rule_decisions WHERE scope = 'mine'")]
        assert stamps == [UNDATED]
        assert _status(cx) == "adopted"
        # and an export of it round-trips through json with the stamp it was given
        assert json.loads(json.dumps(export_scope_snapshot(cx, scope="mine")))["decisions"][0]["created_at"] == UNDATED
