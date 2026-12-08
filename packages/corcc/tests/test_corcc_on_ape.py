"""corcc on APE (DESIGN.md §6, where the persona stands; §21, 0.8.0): `PersonaSpec` is APE's one chain-of-reasoning
type, every cue phrase kept, gaining a decision that is the held move when none is given; the skill and the prime
render through syntaxes corcc declares, each naming its language and carrying its legend in a section of its own,
and each text reads back through its syntax to the sections it was made from."""
from __future__ import annotations

from prompt_engineering.cognition import ChainOfReasoning
from prompt_engineering.languages import LANGUAGES

from chaincompiler.syntax import declared, rune_legend
from corcc import BANDIT, CorPrimeSyntax, CorSkillSyntax, Move, PersonaSpec, forge_persona, package, prime

SPEC = PersonaSpec(name="Weigher", blurb="weigh the claim, then decide", moves=(
    Move("Claim", ("the claim is", "what is asserted", "it says")),
    Move("Evidence", ("the evidence", "what supports it")),
    Move("Verdict", ("so the verdict", "therefore", "it holds")),
))


def test_a_persona_spec_is_apes_chain_of_reasoning_type_every_cue_kept():
    cor = SPEC.as_cor()
    assert isinstance(cor, ChainOfReasoning)
    assert cor.moves() == [(m.name, m.cues) for m in SPEC.moves]
    assert cor.blurb == SPEC.blurb and cor.name == SPEC.name
    assert PersonaSpec.from_cor(cor) == SPEC


def test_a_persona_spec_gains_a_decision_the_held_move_when_none_is_given():
    assert SPEC.decision == "Verdict" and SPEC.as_cor().decision == "Verdict"
    decided = PersonaSpec(name=SPEC.name, moves=SPEC.moves, blurb=SPEC.blurb, decision="accept or reject")
    assert decided.as_cor().decision == "accept or reject"
    assert PersonaSpec.from_cor(decided.as_cor()) == decided


def test_every_syntax_corcc_declares_names_its_language_and_carries_its_legend():
    syntaxes = declared("corcc")
    assert {s.SYNTAX for s in syntaxes} == {"corcc_skill", "corcc_prime"}
    legend = rune_legend().render()
    for syntax in syntaxes:
        assert syntax.LANGUAGE in LANGUAGES and "legend" in syntax.SECTIONS
        made = syntax(cor=SPEC.as_cor())
        assert syntax.read(made.render())["legend"] == legend


def test_the_skill_and_the_prime_read_back_to_their_sections(tmp_path):
    persona = forge_persona(BANDIT, db=str(tmp_path / "c.db"))
    skill = package(persona, out_dir=str(tmp_path / "skills"))
    body = skill.read_text(encoding="utf-8").split("---\n", 2)[2]
    assert CorSkillSyntax.read(body.strip()) == CorSkillSyntax(cor=BANDIT.as_cor()).parts()
    assert CorPrimeSyntax.read(prime(persona)) == CorPrimeSyntax(cor=BANDIT.as_cor()).parts()


def test_a_persona_of_one_move_is_refused_naming_why_wherever_its_chain_is_made():
    import pytest
    from corcc import cor_chain, prime_text
    one = PersonaSpec(name="Lone", blurb="one move", moves=(Move("Hold", ("I hold",)),))
    for make in (cor_chain, prime_text):
        with pytest.raises(ValueError, match="'Lone' has 1 move"):
            make(one)
