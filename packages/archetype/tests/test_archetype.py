"""Tests for the Archetype Compiler — the spec's MVP test list (§7) + the ✦new ones."""
from __future__ import annotations

import json
import re
import tempfile

import pytest
from click.testing import CliRunner

import archetype as arc


# ── the preserved MVP tests ──────────────────────────────────────────────────
def test_hero_becomes_guardian():
    a = arc.compile_archetype("Hero")
    assert a.becoming == "Guardian"


def test_shadow_opposes_persona():
    a = arc.compile_archetype("Hero")
    assert a.shadow and a.shadow != a.persona
    assert (a.shadow, "DENIED_INVERSE_OF", a.persona) in arc.triples(a)


def test_self_integrates_both():
    a = arc.compile_archetype("Hero")
    assert (a.self_, "INTEGRATES", a.persona) in arc.triples(a)
    assert (a.self_, "INTEGRATES", a.shadow) in arc.triples(a)
    assert arc.is_valid(a)


def test_recursive_depth():
    chain = arc.compile_chain(["Hero", "Guardian", "King", "Steward", "Sage"])
    assert [m.name for m in chain] == ["Hero", "Guardian", "King", "Steward", "Sage"]
    # each Becoming points at the next link (the chain type-lifts forward)
    assert [m.becoming for m in chain[:-1]] == ["Guardian", "King", "Steward", "Sage"]


def test_purified_self_fails():
    # a Self that is just the Persona (bypasses the Shadow) must be a C2 violation
    bad = arc.compile_archetype("Hero", with_odyssey=False, self_="Rescuer / champion",
                                persona="Rescuer / champion")
    v = arc.validate(bad)
    assert any(x.startswith("C2") for x in v)


# ── ✦new tests (the Odyssey refactor) ────────────────────────────────────────
def test_odyssey_is_plural():
    a = arc.compile_archetype("Hero")
    # a real Odyssey is a SUCCESSION (call-out + encounters + post-return), not 1 HJ
    assert len(a.odyssey) >= 2
    assert arc.is_valid(a)


def test_odyssey_accrues_pantheon_edges():
    a = arc.compile_archetype("Hero")
    web = arc.aut_web(a.odyssey)
    assert len(web) >= 1
    # visiting the full pantheon ⇒ quines it (orbit-closure, discrete check)
    full = arc.compile_archetype("Hero")  # default depth = all others
    assert arc.quines(full.odyssey, arc.CYCLE, "Hero")


def test_post_return_hj_present():
    a = arc.compile_archetype("Hero")
    assert any(hj.post_return for hj in a.odyssey), "C6b: an Odyssey returns AND fights again"


# ── emit + parse + skill-dir (the one type) ──────────────────────────────────
def test_emit_lenses():
    a = arc.compile_archetype("King")
    assert "MERGE" in arc.cypher(a)
    assert "becomes(" in arc.prolog(a)
    assert json.loads(arc.to_json(a))["name"] == "King"


def test_parse_dsl():
    src = 'archetype Hero { substrate:"AI" domain:"startup" }\nchain Path { Hero => Guardian => King }'
    stmts = arc.parse(src)
    kinds = {s.kind for s in stmts}
    assert kinds == {"archetype", "chain"}
    hero = [s for s in stmts if s.kind == "archetype"][0]
    assert hero.knobs["substrate"] == "AI"
    path = [s for s in stmts if s.kind == "chain"][0]
    assert path.steps == ["Hero", "Guardian", "King"]


def test_emit_skill_is_the_one_type():
    a = arc.compile_archetype("Hero")
    out = tempfile.mkdtemp(prefix="arc_skill_")
    p = arc.emit_skill(a, out_dir=out, pantheon=arc.CYCLE)
    assert p.exists() and p.name == "SKILL.md"
    assert "Becoming" in p.read_text()


def test_the_skill_is_a_lens_like_the_others(tmp_path):
    a = arc.compile_archetype("Hero")
    p = arc.emit(a, "skill", out_dir=tmp_path)
    assert p == arc.emit_skill(a, out_dir=tmp_path) and p.name == "SKILL.md"
    with pytest.raises(ValueError, match="out_dir"):
        arc.emit(a, "skill")


@pytest.mark.parametrize("name", ["O'Brien", "back\\slash", "ends\\"])
def test_a_name_holding_a_quote_or_a_backslash_stays_one_name_in_both_graph_forms(name):
    a = arc.compile_archetype(name, persona="the king's fool")
    for text in (arc.cypher(a), arc.prolog(a)):
        strings = re.findall(r"'((?:\\.|[^'\\])*)'", text)
        left = re.sub(r"'(?:\\.|[^'\\])*'", "", text)
        assert "'" not in left and "\\" not in left                         # every string closes where it should
        assert {re.sub(r"\\(.)", r"\1", s) for s in strings} >= {name, "the king's fool"}


SOURCE = """
archetype Hero { substrate:"founder building AI" conflict:"inflation" }
chain Path { Hero => Guardian => King }
triangulate Quest { Pilgrim==Persona Exile==Shadow HoldsBoth==Self }
"""


def test_a_source_compiles_every_statement_in_order():
    out = arc.compile_source(SOURCE)
    assert [a.name for a in out] == ["Hero", "Hero", "Guardian", "King", "Quest"]
    assert out[0].knobs["conflict"] == "inflation" and out[0].odyssey
    assert [a.becoming for a in out[1:3]] == ["Guardian", "King"]
    assert (out[4].persona, out[4].shadow, out[4].self_) == ("Pilgrim", "Exile", "HoldsBoth") and out[4].becoming


@pytest.mark.parametrize("text, names", [("nothing here", "no statement"), ("chain Empty { }", "Empty"),
                                         ("triangulate T { P==Persona S==Shadow }", "Self")])
def test_a_source_that_cannot_be_compiled_is_refused_by_name(text, names):
    with pytest.raises(ValueError, match=names):
        arc.compile_source(text)


def test_the_command_runs_a_source_and_writes_a_skill(tmp_path):
    from archetype.cli import main
    (tmp_path / "c.arc").write_text(SOURCE, encoding="utf-8")
    r = CliRunner().invoke(main, ["run", str(tmp_path / "c.arc"), "--emit", "json"])
    assert r.exit_code == 0 and r.output.count('"name"') == 5
    r = CliRunner().invoke(main, ["compile", "Hero", "--emit", "skill", "--out", str(tmp_path / "s")])
    assert r.exit_code == 0 and list((tmp_path / "s").rglob("SKILL.md"))
    (tmp_path / "bad.arc").write_text("nothing", encoding="utf-8")
    r = CliRunner().invoke(main, ["run", str(tmp_path / "bad.arc")])
    assert r.exit_code == 1 and "no statement" in r.output


def test_every_built_in_archetype_is_well_formed_and_a_purified_self_is_still_refused():
    for world, names in ((None, arc.PANTHEON), (arc.CYBERNETIC_CITY, arc.CYBERNETIC_CITY)):
        for name in names:
            assert arc.validate(arc.compile_archetype(name, world=world)) == [], name
    for given in ("Rescuer / champion", "Better champion", "the purified Hero", "the Hero, purified",
                  "keeper of the threshold", "a household tyrant"):   # none holds both
        assert any(v.startswith("C2") for v in arc.validate(arc.compile_archetype("Hero", self_=given))), given


def test_every_archetype_met_has_a_variable_of_its_own_in_the_one_cypher_statement():
    a = arc.compile_archetype("Hero")
    met = list(dict.fromkeys(h.encounter for h in a.odyssey if h.encounter))
    assert len(met) >= 2
    text = arc.cypher(a)
    declared = re.findall(r"\((\w+):Archetype", text)
    assert len(declared) == len(set(declared)) == len(met) + 2           # a graph store refuses one declared twice
    for name in met:
        (var,) = re.findall(rf"\((\w+):Archetype {{name:'{re.escape(name)}'}}\) MERGE \(a\)-\[:AUT_EDGE\]", text)
        assert f"MERGE (a)-[:AUT_EDGE]->({var})" in text
