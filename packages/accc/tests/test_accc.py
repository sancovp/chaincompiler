"""ACCC tests: forging distinct languages, compiling, and gating."""
from __future__ import annotations

from pathlib import Path

from accc import attention_block, forge, gate, parse_ac
from accc.notation import DEBUG_AC, GENERIC_AC


def test_parse_ac_extracts_foci_and_held():
    foci, held = parse_ac("[NameTheSymptom] ⇒ [ReproduceIt] ⇒ [GuessTheCause] ⇒ |LocateTheFault|")
    assert foci == ["NameTheSymptom", "ReproduceIt", "GuessTheCause"]
    assert held == "LocateTheFault"


def test_attention_block_renders_ordered_foci():
    block = attention_block("debug", "[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|")
    assert "1. NameTheSymptom" in block
    assert "2. ReproduceIt" in block
    assert "Hold: LocateTheFault" in block


def test_forge_two_distinct_languages(tmp_path: Path):
    db = str(tmp_path / "ac.db")
    generic = forge("generic", GENERIC_AC, db=db)
    debug = forge("debug", DEBUG_AC, db=db, strict=True)
    assert generic.scope != debug.scope
    assert generic.rule_count > 0 and debug.rule_count > 0


def test_strict_debug_language_gates_off_domain_chain(tmp_path: Path):
    db = str(tmp_path / "ac.db")
    debug = forge("debug", DEBUG_AC, db=db, strict=True)
    # valid debug chain passes
    ok, _ = gate(debug, "[NameTheSymptom] ⇒ [ReproduceIt] ⇒ [ReadTheDiff] ⇒ |LocateTheFault|")
    assert ok == []
    # off-domain planning chain is rejected by the pinned vocabulary
    bad, _ = gate(debug, "[StateTheGoal] ⇒ [ListTheConstraints] ⇒ [WeighTheEvidence] ⇒ |ChooseThePlan|")
    assert bad, "strict debug language should reject off-domain foci"


def test_shape_only_language_accepts_any_vocabulary(tmp_path: Path):
    db = str(tmp_path / "ac.db")
    generic = forge("generic", GENERIC_AC, db=db)  # shape only
    # a novel-vocabulary chain of the same SHAPE should pass
    ok, _ = gate(generic, "[Aim] ⇒ [Limits] ⇒ [Facts] ⇒ |Sketch|")
    assert ok == []


def test_default_description_yields_parseable_frontmatter(tmp_path: Path):
    """Every *CC default description gives SKILL.md frontmatter that parses back to itself."""
    import yaml

    from accc import package

    path = package("yamlcheck", "[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|", out_dir=str(tmp_path))
    front = path.read_text(encoding="utf-8").split("---")[1]
    meta = yaml.safe_load(front)  # raises on the ': ' defect
    assert meta["name"] == "yamlcheck"
    assert meta["kind"] == "attention-chain"
    assert ": " not in meta["description"]
