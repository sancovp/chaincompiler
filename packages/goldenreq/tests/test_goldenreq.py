"""goldenreq — the acceptance gate. Nothing self-promotes; only an accepted
verdict fires an effect; the verdict record mirrors base/acceptance's schema."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import goldenreq
from goldenreq import effects
from goldenreq.queue import resolve_verdicts_path


def _q(tmp_path) -> Path:
    return tmp_path / "goldenreq_queue.jsonl"


# ── file → list → accept → effect (chain-golden marker lands in a GBA KB) ────
def test_file_list_accept_chain_golden_marker_lands(tmp_path):
    q = _q(tmp_path)
    # a real GBA KB note, headed with a glyphs grade line (chainaios kb_instructions shape)
    kb = tmp_path / "kb"; kb.mkdir()
    note = kb / "rollback-chain.md"
    original = "glyphs: 🏆🏆\n\n# rollback chain\n\nConstructed chain that earned 🏆 twice.\n"
    note.write_text(original)

    rid = goldenreq.file_request(
        "chain-golden", str(note),
        evidence=[str(note), "round-7 reward log"],
        requested_promotion="golden", requester="triage-bandit", queue_path=q)
    assert rid.startswith("gr-")

    pending = goldenreq.list_pending(q)
    assert len(pending) == 1 and pending[0]["request_id"] == rid
    assert pending[0]["status"] == "pending"

    verdict = goldenreq.accept(rid, "human:alice", "chain proved out twice", queue_path=q)

    # the promotion effect actually ran: marker APPENDED, original NOT rewritten
    body = note.read_text()
    assert body.startswith(original)                     # agent's note untouched
    assert "ACCEPTED-BY: human:alice" in body
    assert "🏆🏆 → golden" in body
    assert verdict["handler"]["verdict"] == "accept"
    assert verdict["outcome"]["effect"] == "chain-golden"

    # once ruled, it leaves the pending inbox
    assert goldenreq.list_pending(q) == []


# ── reject → no effect + reason recorded as a hard negative ──────────────────
def test_reject_records_reason_and_fires_no_effect(tmp_path):
    q = _q(tmp_path)
    kb = tmp_path / "kb"; kb.mkdir()
    note = kb / "flaky-chain.md"
    original = "glyphs: 🏆\n\n# flaky chain\n"
    note.write_text(original)

    rid = goldenreq.file_request("chain-golden", str(note), evidence=[str(note)],
                                 requested_promotion="golden", requester="triage-bandit",
                                 queue_path=q)
    verdict = goldenreq.reject(rid, "human:alice", "only one 🏆, evidence thin", queue_path=q)

    assert verdict["handler"]["verdict"] == "reject"
    assert verdict["handler"]["reasons"] == ["only one 🏆, evidence thin"]
    assert verdict["outcome"] is None
    assert note.read_text() == original                  # NO effect ran
    assert goldenreq.list_pending(q) == []               # ruled → out of inbox


def test_reject_requires_a_reason(tmp_path):
    q = _q(tmp_path)
    rid = goldenreq.file_request("chain-golden", "/x", evidence=[], requested_promotion="golden",
                                 requester="b", queue_path=q)
    with pytest.raises(ValueError):
        goldenreq.reject(rid, "human:alice", "", queue_path=q)


def test_no_double_ruling(tmp_path):
    q = _q(tmp_path)
    note = tmp_path / "n.md"; note.write_text("glyphs: 🏆🏆\n")
    rid = goldenreq.file_request("chain-golden", str(note), evidence=[], requested_promotion="golden",
                                 requester="b", queue_path=q)
    goldenreq.accept(rid, "human:alice", queue_path=q)
    with pytest.raises(ValueError):
        goldenreq.reject(rid, "human:alice", "changed my mind", queue_path=q)


# ── verdict records match the documented base/acceptance field mapping ───────
def test_verdict_record_mirrors_base_acceptance_schema(tmp_path):
    q = _q(tmp_path)
    note = tmp_path / "n.md"; note.write_text("glyphs: 🏆🏆\n")
    rid = goldenreq.file_request(
        "chain-golden", str(note), evidence=["ev-a", "ev-b"],
        requested_promotion="golden", requester="triage-bandit", queue_path=q)
    v = goldenreq.accept(rid, "alice", "ok", queue_path=q)  # bare name → coerced to human:

    # the exact keys base/acceptance.schema.Verdict defines
    assert set(v) == {"id", "ts", "domain", "artifact_ref", "context_ref",
                      "gauge", "handler", "outcome"}
    assert v["id"].startswith("vd-")
    assert v["domain"] == "goldenize"                       # base lists this domain
    assert v["artifact_ref"] == str(note)                   # ← request.candidate_id
    assert v["context_ref"] == rid                          # ← request.request_id
    # gauge = the internal claim (never authority)
    assert set(v["gauge"]) == {"source", "score", "reasons"}
    assert v["gauge"]["source"] == "triage-bandit"          # ← request.requester
    assert v["gauge"]["score"] == "golden"                  # ← request.requested_promotion
    assert v["gauge"]["reasons"] == ["ev-a", "ev-b"]        # ← request.evidence
    # handler = the external authority; actor matches base's ^(human|model):.+$
    assert set(v["handler"]) == {"verdict", "actor", "reasons", "edits_made"}
    assert v["handler"]["actor"] == "human:alice"
    assert v["handler"]["verdict"] in {"accept", "reject"}
    assert v["handler"]["edits_made"] is None

    # it round-trips as a JSONL corpus line (drop-in for the base reader)
    vpath = resolve_verdicts_path(q)
    line = vpath.read_text().splitlines()[-1]
    assert json.loads(line)["id"] == v["id"]


# ── pack-grade-bump is a pure ladder step ────────────────────────────────────
def test_bump_pack_grade_is_pure_and_matches_personapack_ladder():
    # ladder best→worst: tested-with-receipt > proven-in-forge > seed
    assert effects.bump_pack_grade("seed") == "proven-in-forge"
    assert effects.bump_pack_grade("proven-in-forge") == "tested-with-receipt"
    assert effects.bump_pack_grade("tested-with-receipt") == "tested-with-receipt"  # capped at top
    with pytest.raises(ValueError):
        effects.bump_pack_grade("made-up")
    # drift guard: our literal ladder equals personapack's GRADES
    from personapack.entry import GRADES
    assert effects.PACK_GRADES == GRADES


def test_pack_grade_bump_via_accept(tmp_path):
    q = _q(tmp_path)
    rid = goldenreq.file_request("pack-grade-bump", "some-persona", evidence=["gba-receipt"],
                                 requested_promotion="proven-in-forge", requester="personapack",
                                 queue_path=q)
    v = goldenreq.accept(rid, "human:alice", queue_path=q, effect_kwargs={"held": "seed"})
    assert v["outcome"]["effect"] == "pack-grade-bump"
    assert v["outcome"]["new_grade"] == "proven-in-forge"            # the grade asked for, never the one above it


@pytest.mark.parametrize("asked, held", [
    ("tested-with-receipt", "seed"), ("proven-in-forge", "proven-in-forge"), ("proven-in-forge", "tested-with-receipt"),
    ("tested-with-receipt", "tested-with-receipt"), ("proven-in-forge", None), ("proven-in-forge", "gold"),
    ("seed", "seed"), ("pack-grade-bump", "seed"), ("", "seed")])
def test_a_grade_that_is_not_the_one_step_above_the_held_one_is_refused_and_stays_pending(tmp_path, asked, held):
    q = _q(tmp_path)
    rid = goldenreq.file_request("pack-grade-bump", "some-persona", evidence=[], requested_promotion=asked,
                                 requester="personapack", queue_path=q)
    with pytest.raises(ValueError, match="pack-grade-bump"):
        goldenreq.accept(rid, "human:alice", queue_path=q, effect_kwargs={"held": held})
    assert [r["request_id"] for r in goldenreq.list_pending(q)] == [rid]


def test_the_command_files_a_grade_bump_only_with_a_grade_and_grants_that_one(tmp_path, capsys):
    from goldenreq.cli import main
    q = ["--queue", str(_q(tmp_path))]
    ask = [*q, "file", "pack-grade-bump", "some-persona", "--requester", "personapack"]
    assert main(ask) == 1 and "--promotion" in capsys.readouterr().err
    assert main([*ask, "--promotion", "seed"]) == 1 and not goldenreq.list_pending(_q(tmp_path))
    capsys.readouterr()
    assert main([*ask, "--promotion", "proven-in-forge"]) == 0
    rid = capsys.readouterr().out.strip()
    assert main([*q, "accept", rid, "--by", "human:alice"]) == 1 and "--held" in capsys.readouterr().err
    assert main([*q, "accept", rid, "--by", "human:alice", "--held", "seed"]) == 0
    assert '"new_grade": "proven-in-forge"' in capsys.readouterr().out


# ── an effect with no target to reach raises, and rules nothing ───────────────
def test_an_effect_that_cannot_reach_its_target_leaves_the_request_pending(tmp_path):
    q = _q(tmp_path)
    for kind, error in (("rule-adopt", ValueError), ("template-promote", FileNotFoundError)):
        rid = goldenreq.file_request(kind, "cand", evidence=[], requested_promotion="adopt",
                                     requester="g", queue_path=q)
        with pytest.raises(error):
            goldenreq.accept(rid, "human:alice", queue_path=q)
        # the failed effect left the request PENDING (no half-promotion, no verdict)
        assert any(r["request_id"] == rid for r in goldenreq.list_pending(q))


def test_an_accepted_rule_adopt_adopts_the_rule_in_rulecatchers_store(tmp_path):
    rulecatcher_db = pytest.importorskip("rulecatcher.db")
    from rulecatcher.models import CandidateRule
    store = tmp_path / "rc.db"
    with rulecatcher_db.connect(str(store)) as cx:
        rule_id = rulecatcher_db.upsert_candidate_rule(cx, CandidateRule(
            rule_type="next_kind", prefix=("[", "A", "]"), expected_token="OPERATOR", support=3, total=3,
            confidence=1.0, evidences=(), status="pending", scope="ac:test"))
    q = _q(tmp_path)
    rid = goldenreq.file_request("rule-adopt", f"{store}#{rule_id}", evidence=["3 of 3"],
                                 requested_promotion="adopted", requester="gauge", queue_path=q)
    v = goldenreq.accept(rid, "human:alice", queue_path=q)
    assert v["outcome"]["rules"] == [{"id": rule_id, "was": "pending", "now": "adopted"}]
    with rulecatcher_db.connect(str(store)) as cx:
        assert cx.execute("SELECT status FROM candidate_rules WHERE id = ?", (rule_id,)).fetchone()["status"] == "adopted"
        decision = cx.execute("SELECT actor, source, new_status FROM rule_decisions WHERE rule_id = ?",
                              (rule_id,)).fetchone()
        assert (decision["actor"], decision["source"], decision["new_status"]) == ("human:alice", "goldenreq", "adopted")
    # a request naming a rule the store does not hold adopts nothing and stays pending
    rid2 = goldenreq.file_request("rule-adopt", f"{store}#{rule_id},9999", evidence=[],
                                  requested_promotion="adopted", requester="gauge", queue_path=q)
    with pytest.raises(ValueError):
        goldenreq.accept(rid2, "human:alice", queue_path=q)
    assert any(r["request_id"] == rid2 for r in goldenreq.list_pending(q))


def test_an_accepted_template_promote_copies_the_candidate_into_the_canonical_set(tmp_path):
    import json
    candidate = tmp_path / "candidates" / "triage-attention"
    candidate.mkdir(parents=True)
    (candidate / "SKILL.md").write_text("---\nname: triage-attention\ndescription: x\n---\n\nbody\n")
    canonical = tmp_path / "canonical"
    q = _q(tmp_path)
    rid = goldenreq.file_request("template-promote", str(candidate), evidence=["kb/a.md"],
                                 requested_promotion="canonical", requester="gauge", queue_path=q)
    v = goldenreq.accept(rid, "human:alice", queue_path=q, effect_kwargs={"canonical": str(canonical)})
    assert (canonical / "triage-attention" / "SKILL.md").read_bytes() == (candidate / "SKILL.md").read_bytes()
    assert v["outcome"]["canonical"] == str(canonical / "triage-attention")
    index = json.loads((canonical / "canonical.json").read_text())
    assert [(r["name"], r["accepted_by"], r["request_id"]) for r in index] == [("triage-attention", "human:alice", rid)]
    # another candidate under the same name is refused, the canonical one left as it was
    (candidate / "SKILL.md").write_text("---\nname: triage-attention\ndescription: x\n---\n\nother body\n")
    rid2 = goldenreq.file_request("template-promote", str(candidate), evidence=[],
                                  requested_promotion="canonical", requester="gauge", queue_path=q)
    with pytest.raises(ValueError):
        goldenreq.accept(rid2, "human:alice", queue_path=q, effect_kwargs={"canonical": str(canonical)})
    assert "other body" not in (canonical / "triage-attention" / "SKILL.md").read_text()
    # and with no canonical set named, nothing is promoted
    with pytest.raises(ValueError):
        goldenreq.accept(rid2, "human:alice", queue_path=q)


def test_the_command_line_hands_the_canonical_set_to_the_effect(tmp_path, monkeypatch):
    from goldenreq.cli import main
    candidate = tmp_path / "candidates" / "triage-attention"
    candidate.mkdir(parents=True)
    (candidate / "SKILL.md").write_text("---\nname: triage-attention\ndescription: x\n---\n\nbody\n")
    q = _q(tmp_path)

    def promote(where: list[str]) -> int:
        rid = goldenreq.file_request("template-promote", str(candidate), evidence=[],
                                     requested_promotion="canonical", requester="gauge", queue_path=q)
        return main(["--queue", str(q), "accept", rid, "--by", "human:alice", *where])

    by_flag, by_env = tmp_path / "by-flag", tmp_path / "by-env"
    assert promote(["--canonical", str(by_flag)]) == 0
    assert (by_flag / "triage-attention" / "SKILL.md").is_file()
    monkeypatch.setenv("GOLDENREQ_CANONICAL", str(by_env))
    assert promote([]) == 0
    assert (by_env / "triage-attention" / "SKILL.md").is_file()


# ── the chainaios bandit.py rule text no longer self-promotes (grep test) ────
def test_bandit_rule_text_files_a_request_not_self_fold():
    bandit = (Path(__file__).resolve().parents[2] / "chainaios" / "src" / "chainaios" / "bandit.py")
    text = bandit.read_text()
    assert "FILE A GOLDENIZATION REQUEST" in text
    assert "never self-fold to golden" in text
    assert "promotion" in text and "accepted verdict" in text
    # the old self-certifying instruction is gone
    assert "fold it into a golden chain" not in text


def test_the_command_line_files_a_request_a_handler_then_rules_on(tmp_path, capsys):
    from goldenreq.cli import main
    q = _q(tmp_path)
    agent = tmp_path / "agent"; agent.mkdir()
    (agent / "gba.json").write_text(json.dumps({"domain": "triage", "name": "triage", "children": []}))
    assert main(["--queue", str(q), "file", "mint-grant", str(agent), "--requester", "triage",
                 "--evidence", "kb/a.md", "--evidence", "kb/b.md"]) == 0
    rid = capsys.readouterr().out.strip()
    pending = goldenreq.list_pending(q)
    assert [(r["request_id"], r["kind"], r["evidence"]) for r in pending] == [(rid, "mint-grant", ["kb/a.md", "kb/b.md"])]
    assert main(["--queue", str(q), "accept", rid, "--by", "triage"]) == 1, "the one who asked cannot accept"
    grant = tmp_path / ".agent.mint-grant.json"
    assert not grant.exists() and goldenreq.list_pending(q)
    assert main(["--queue", str(q), "accept", rid, "--by", "owner"]) == 0
    assert json.loads(grant.read_text()) == {"agent": "agent", "by": "human:owner", "request": rid}
    assert json.loads((agent / "gba.json").read_text()) == {"domain": "triage", "name": "triage", "children": []}
    assert goldenreq.list_pending(q) == []


def test_the_command_line_names_the_agents_folder_whole_and_refuses_a_request_with_no_asker(tmp_path, capsys, monkeypatch):
    from goldenreq.cli import main
    q = _q(tmp_path)
    (tmp_path / "agent").mkdir()
    monkeypatch.chdir(tmp_path)
    assert main(["--queue", str(q), "file", "mint-grant", "agent", "--requester", "triage"]) == 0
    capsys.readouterr()
    assert goldenreq.list_pending(q)[0]["candidate_id"] == str((tmp_path / "agent").resolve())
    for blank in ("", "  ", "human:"):
        assert main(["--queue", str(q), "file", "mint-grant", "agent", "--requester", blank]) == 1
    assert len(goldenreq.list_pending(q)) == 1


def test_a_mint_grant_for_a_folder_that_is_no_agent_stays_pending(tmp_path):
    q = _q(tmp_path)
    rid = goldenreq.file_request("mint-grant", str(tmp_path / "nothing"), [], "mint", "x", queue_path=q)
    with pytest.raises(FileNotFoundError):
        goldenreq.accept(rid, "owner", queue_path=q)
    assert [r["request_id"] for r in goldenreq.list_pending(q)] == [rid]
