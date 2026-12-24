"""The constructors pin a chain's vocabulary by default and gate it against its own language (DESIGN.md §3)."""
from __future__ import annotations

from pathlib import Path

import pytest

import accc
from chaincompiler.forge import Language
from chainaios.bandit import roll_up_algebra
from chainaios.construct import construct_language

CHAIN = "[Symptom] ⇒ [Repro] ⇒ [Hypothesis] ⇒ |Localize|"
OTHER_WORDS = "[Zebra] ⇒ [Quasar] ⇒ [Marmalade] ⇒ |Xylophone|"        # the same shape, none of the vocabulary
CORPORA = Path(__file__).resolve().parents[2] / "accc" / "examples"


def _violations(db: str, scope: str, chain: str) -> list:
    """What the language's own strict gate says of a chain — the gate a strictly forged language carries."""
    return accc.gate(Language(name=scope.split(":", 1)[1], scope=scope, db=db, rule_count=0, strict=True), chain)[0]


def _roll_up(tmp_path, **kw):
    db = str(tmp_path / "cc.db")
    roll_up_algebra("debug", [CHAIN], db=db, skills_dir=str(tmp_path / "skills"), out_dir=str(tmp_path / "out"),
                    persona_root=str(tmp_path / "personas"), **kw)
    return db


def test_a_rolled_up_chain_is_its_own_language_by_default(tmp_path):
    db = _roll_up(tmp_path)
    assert _violations(db, "ac:debug-attention", CHAIN) == []
    assert _violations(db, "ac:debug-attention", OTHER_WORDS), "the language admits a chain in other words"


def test_a_chain_its_own_gate_refuses_is_not_packaged(tmp_path, monkeypatch):
    from chainaios import bandit
    monkeypatch.setattr(bandit.accc, "gate", lambda language, chain: (["a planted violation"], []))
    with pytest.raises(ValueError, match="does not pass its own gate"):
        bandit._forge_gated("debug-attention", CHAIN, db=str(tmp_path / "cc.db"))


def test_a_name_minted_again_with_another_chain_gets_the_new_chains_language(tmp_path):
    from chainaios.gba import make_gba
    first, second = "[Scan] ⇒ [Scan] ⇒ [Scan] ⇒ [Scan] ⇒ |Scan|", "[Scan] ⇒ [Plan] ⇒ [Plan] ⇒ [Scan] ⇒ |Plan|"
    for chain in (first, second):                          # the agent made again: the same names, into the store that
        make_gba("d", tmp_path / "d", atoms=[chain])       # holds the first
    db = str(tmp_path / ".d.src" / ".cc.db")
    assert _violations(db, "ac:d-attention", second) == []
    assert _violations(db, "ac:d-attention", OTHER_WORDS)


def test_shape_only_is_still_there_when_asked_for(tmp_path):
    db = _roll_up(tmp_path, strict=False)
    shape_only = Language(name="debug-attention", scope="ac:debug-attention", db=db, rule_count=0, strict=False)
    assert accc.gate(shape_only, OTHER_WORDS)[0] == []


def test_a_strict_language_of_several_chains_admits_each_and_refuses_other_words(tmp_path):
    lines = [ln.strip() for ln in (CORPORA / "adam-curtis-narration-style.ac").read_text().splitlines() if ln.strip()]
    strict = accc.forge("curtis", lines, db=str(tmp_path / "s.db"), strict=True)
    assert all(accc.gate(strict, ln)[0] == [] for ln in lines)
    refused = accc.gate(strict, "[Zebra] ⇒ [Quasar] ⇒ |Xylophone|")[0]
    assert {v.token for v in refused if hasattr(v, "token")} >= {"Zebra", "Quasar", "Xylophone"}
    shape = accc.forge("curtis-shape", lines, db=str(tmp_path / "p.db"))               # the library door's default
    assert accc.gate(shape, "[Zebra] ⇒ [Quasar] ⇒ |Xylophone|")[0] == []


def test_construct_language_pins_the_vocabulary_too(tmp_path):
    db = str(tmp_path / "cc.db")
    construct_language("debug", ac_chain=CHAIN, db=db, skills_dir=str(tmp_path / "skills"),
                       out_dir=str(tmp_path / "out"))
    assert _violations(db, "ac:debug-attention", OTHER_WORDS)


@pytest.mark.parametrize("corpus", sorted(CORPORA.glob("*.ac")), ids=lambda p: p.stem)
def test_no_committed_chain_is_refused_by_the_language_made_from_it(corpus, tmp_path):
    from chainaios.bandit import _forge_gated
    lines = [ln.strip() for ln in corpus.read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    assert lines
    for i, line in enumerate(lines):
        _forge_gated(f"{corpus.stem}-{i}", line, db=str(tmp_path / "cc.db"))       # raises when its own gate refuses it
