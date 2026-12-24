"""personacc on APE (DESIGN.md §6, where the persona stands; §21, 0.8.0): a `PersonaBundle` is a persona syntax
declared on APE's template — its description blocks the syntax's kinded blocks, its chains its chain sections — and
reads back to the sections it was made from; personacc's registry of languages is APE's, so a gate registered
through personacc is the one APE runs, a drifting block melts through it and a taken name is refused; every syntax
personacc declares names its language and carries its legend."""
from __future__ import annotations

import pytest
from prompt_engineering.cognition import AttentionChain, ChainOfReasoning
from prompt_engineering.languages import LANGUAGES, PARSES, gate_body

from chaincompiler.syntax import declared, rune_legend
from corcc import Move, PersonaSpec
from personacc import (Block, PersonaBundle, PersonaBundleSyntax, RoleBlockSyntax, forge_bundle, lint, lint_blocks,
                       package, register_lang_gate, role_block, uses_them)

COR = PersonaSpec(name="Guard", blurb="hold the line", moves=(
    Move("Scan", ("I scan", "looking over")), Move("Judge", ("so I judge",)), Move("Hold", ("I hold",))))
BUNDLE = PersonaBundle(
    name="Guardian", blurb="a guardian of the gate",
    blocks=(Block("role", "You guard the gate."), Block("approach", "[Scan] ⇒ [Judge] ⇒ |Hold|")),
    acs=("[Scan] ⇒ [Judge] ⇒ |Hold|", "[Look] ⇒ |See|"), cors=(COR,))


def test_a_bundle_renders_through_its_syntax_and_reads_back_to_the_sections_it_was_made_from():
    persona = PersonaBundleSyntax.from_bundle(BUNDLE)
    assert [b.kind for b in persona.blocks] == ["role", "approach"]
    assert all(isinstance(ac, AttentionChain) for ac in persona.acs)
    assert all(isinstance(c, ChainOfReasoning) for c in persona.cors)
    back = PersonaBundleSyntax.read(persona.render())
    assert back == persona.parts()
    assert [kind for kind, _ in back["blocks"]] == ["role", "approach"]
    assert "You guard the gate." in back["blocks"][0][1]
    for ac in BUNDLE.acs:
        assert ac in back["acs"]
    assert '# PRIME — persona "Guard"' in back["cors"]


def test_a_block_of_any_kind_renders_headed_by_its_kind_whatever_its_marker():
    # a kind is any string (notation's `Block`): one naming a section of either syntax, one APE's marker names would
    # refuse, one shaped like a made marker — each renders through both doors, headed by the kind given, and reads back
    kinds = ["legend", "modes", "intro", "header", "my approach", "block-x", "role"]
    bundle = PersonaBundle(name="Any", blurb="any kind", blocks=tuple(Block(k, f"body of {k}") for k in kinds),
                           acs=(), cors=(COR,))
    persona = PersonaBundleSyntax.from_bundle(bundle)
    text = persona.render()
    back = PersonaBundleSyntax.read(text)
    assert back == persona.parts()
    marks = [kind for kind, _ in back["blocks"]]
    assert len(set(marks)) == len(kinds) and marks[-1] == "role"            # one marker each; a plain kind its own
    for k, (_, body) in zip(kinds, back["blocks"]):
        assert body.startswith(f"## {k.replace('_', ' ').title()}\n") and f"body of {k}" in body
    role = role_block(bundle)
    assert RoleBlockSyntax.read(role)["blocks"] == [[m, b] for m, b in back["blocks"]]


def test_both_syntaxes_built_again_from_their_declarative_spec_render_the_same():
    # APE's template states it for every syntax: the persona's spec, built again, renders the same text — so a
    # description block, a kind of personacc's own, is in APE's block registry and comes back headed by its kind
    bundle = PersonaBundle(name="Any", blurb="any kind", blocks=(Block("legend", "a legend"), Block("my way", "go")),
                           acs=BUNDLE.acs, cors=(COR,))
    persona = PersonaBundleSyntax.from_bundle(bundle)
    again = PersonaBundleSyntax(**persona.spec())
    assert again.render() == persona.render() and [b.title for b in again.blocks] == ["legend", "my way"]
    role = RoleBlockSyntax.read(role_block(bundle))
    made = RoleBlockSyntax(header=role["header"], blocks=persona.blocks)
    assert RoleBlockSyntax(**made.spec()).render() == made.render()


def test_a_gate_registered_through_personacc_is_the_one_apes_registry_runs():
    name = "arrowlang-0-8-0"
    try:
        register_lang_gate(name, lambda body: [] if "->" in body else ["missing ->"])
        assert name in LANGUAGES
        assert gate_body("a -> b", name) == [] and gate_body("a b", name) == ["missing ->"]
        drifting = PersonaBundle(name="X", blocks=(Block("wrapper", "a b", lang=name),), acs=(), cors=(COR,))
        issues, _ = lint_blocks(drifting)
        assert issues == [f"block 'wrapper' (lang={name}) MELTS the gate: missing ->"]
        with pytest.raises(ValueError, match="registered already"):
            register_lang_gate(name, lambda body: [])
    finally:
        LANGUAGES.pop(name, None)
        PARSES.pop(name, None)


def test_a_block_drifting_out_of_its_language_melts_through_apes_gate():
    drifting = PersonaBundle(name="Drift", blocks=(Block("approach", "[Scan] then ⇒ [Judge] ⇒ |Hold|"),),
                             acs=(), cors=(COR,))
    issues, _ = lint_blocks(drifting)
    assert len(issues) == 1 and "MELTS the gate" in issues[0] and "rune skeleton" in issues[0]
    melts = PersonaBundleSyntax.from_bundle(drifting).check()["melts"]
    assert len(melts) == 1 and "block 'approach' (rune)" in melts[0]


def test_a_bundle_whose_cor_has_one_move_is_refused_at_every_door_that_makes_its_chain(tmp_path):
    lone = PersonaBundle(name="Alone", blurb="one move", blocks=(Block("role", "You hold."),), acs=(),
                         cors=(PersonaSpec(name="Lone", moves=(Move("Hold", ("I hold",)),)),))
    doors = {
        "lint": lambda: lint(lone),
        "uses_them": lambda: uses_them(lone),
        "forge_bundle": lambda: forge_bundle(lone, db=str(tmp_path / "f.db")),
        "package": lambda: package(lone, str(tmp_path / "skills"), db=str(tmp_path / "p.db")),
        "the bundle syntax": lambda: PersonaBundleSyntax.from_bundle(lone).render(),
    }
    for name, make in doors.items():
        with pytest.raises(ValueError, match="'Lone' has 1 move"):
            make()
            pytest.fail(f"{name} made a chain from a CoR of one move")
    assert not (tmp_path / "skills").exists()


def test_every_syntax_personacc_declares_names_its_language_and_carries_its_legend():
    assert {s.SYNTAX for s in declared("personacc")} == {"personacc_bundle", "personacc_role"}
    legend = rune_legend().render()
    for syntax in declared("personacc"):
        assert syntax.LANGUAGE in LANGUAGES and "legend" in syntax.SECTIONS
    assert PersonaBundleSyntax.read(PersonaBundleSyntax.from_bundle(BUNDLE).render())["legend"] == legend
    role = role_block(BUNDLE)
    assert RoleBlockSyntax.read(role)["legend"] == legend
    assert RoleBlockSyntax.read(role)["header"] == "# Guardian\n\na guardian of the gate"
