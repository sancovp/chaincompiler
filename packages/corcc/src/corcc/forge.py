"""CORCC — the CoR Compiler-Compiler. Composes ACCC for the inner template.

A CoR IS A spoken, paragraphical AC that makes a decision. Like every *CC, CORCC
is a SYNTAX compiler — it catches the CoR notation's grammar, LINTS it (so the
model never writes malformed CoR), compiles it to a markdown file, and packages
that as `<name>/SKILL.md`. It judges no content.

A forged persona carries one chain notation rendered two ways:
- inner : an attention chain (ACCC) — the silent "how to think" template
- outer : the spoken CoR paragraph that converges on a DECISION

The chain's grammar (forged via ACCC) is what `lint` checks. A clean lint = the
model is writing valid CoR (persona intact); violations = it drifted out of the
syntax (melting).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, Optional, Tuple


from accc import Language as ACLanguage
from accc import attention_block, forge as ac_forge
from accc import gate as ac_gate
from chaincompiler import write_skill   # made FROM CC (CC re-exports APE's write_skill)
from chaincompiler.syntax import ChainOfReasoning, Field, Legend, Piece, Text, register_syntax, rune_legend
from chaincompiler.syntax import Persona as PersonaTemplate   # APE's one persona template; `Persona` below is corcc's

from .notation import PersonaSpec
from .paragraph import cor_template, must_say_directive

SKILL_INTRO = ("This is a **chain of reasoning (CoR)** — a SPOKEN, paragraphical reasoning chain "
               "that ends in a DECISION. Say it as a paragraph; keep the moves in order.")
PRIME_SYNTAX_NOTE = "\n".join([
    "## Syntax",
    "Write the CoR in the chain notation above; it is linted — if it is malformed, "
    "fix it before continuing (a malformed CoR = the persona is melting).",
])


def cor_chain(spec: PersonaSpec) -> str:
    """The reasoning-move sequence as a Dense Rune-Chain (the shared chain). A rune chain holds at least one focus and
    a held focus, so a persona of fewer than two moves is refused here, naming it, before any parser meets its chain."""
    if len(spec.moves) < 2:
        raise ValueError(f"persona {spec.name!r} has {len(spec.moves)} move(s): a chain of reasoning needs at least "
                         "two, its foci and its held move")
    foci = " ⇒ ".join(f"[{m.name}]" for m in spec.moves[:-1])
    return f"{foci} ⇒ |{spec.held.name}|"


def skill_cor_text(spec: PersonaSpec) -> str:
    """The skill's chain-of-reasoning section: the chain, the paragraph to say, the inner attention chain."""
    return "\n".join([
        "## CoR (custom syntax)",
        "```rune",
        cor_chain(spec),
        "```",
        "",
        "## Say it as a paragraph, in order",
        must_say_directive(spec),
        cor_template(spec),
        "",
        "## Inner attention chain (use silently to generate the above)",
        attention_block(spec.name, cor_chain(spec)),
    ])


def prime_head(spec: PersonaSpec) -> str:
    return f'# PRIME — persona "{spec.name}"' + (f"\n({spec.blurb})" if spec.blurb else "")


def prime_cor_text(spec: PersonaSpec) -> str:
    """The prime's chain-of-reasoning section: the inner attention chain, then the paragraph to say."""
    return "\n".join([
        "## Inner attention chain (use silently; a template for this section / your thinking)",
        attention_block(spec.name, cor_chain(spec)),
        "",
        "## Outer chain-of-reasoning (you MUST say this, as a paragraph ending in a decision)",
        must_say_directive(spec),
        cor_template(spec),
    ])


def prime_text(spec: PersonaSpec) -> str:
    """The prime's sections as one text, the form a persona that holds several chains of reasoning carries each in
    (personacc's skill)."""
    return "\n\n".join([prime_head(spec), prime_cor_text(spec), PRIME_SYNTAX_NOTE])


@register_syntax
class CorSkillSyntax(PersonaTemplate):
    """corcc's chain-of-reasoning skill: what a CoR is, then the CoR itself — APE's chain-of-reasoning type, rendered
    as the chain, the paragraph to say and the inner attention chain — in the rune chain, its legend carried."""
    SYNTAX: ClassVar[str] = "corcc_skill"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("intro", "cor", "legend", "modes", "extra")
    LANGUAGE: ClassVar[str] = "rune"

    intro: Piece = Field(default_factory=lambda: Text(text=SKILL_INTRO))
    cor: ChainOfReasoning
    legend: Legend = Field(default_factory=rune_legend)

    def format_cor(self, cor: ChainOfReasoning) -> str:
        return skill_cor_text(PersonaSpec.from_cor(cor))


@register_syntax
class CorPrimeSyntax(PersonaTemplate):
    """corcc's re-injectable prime: its head, the CoR as the inner attention chain and the paragraph to say, the
    syntax note, in the rune chain, its legend carried."""
    SYNTAX: ClassVar[str] = "corcc_prime"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("head", "cor", "syntax", "legend", "modes", "extra")
    LANGUAGE: ClassVar[str] = "rune"

    cor: ChainOfReasoning
    head: Optional[Piece] = None
    syntax: Piece = Field(default_factory=lambda: Text(text=PRIME_SYNTAX_NOTE))
    legend: Legend = Field(default_factory=rune_legend)

    def format_head(self, head) -> str:
        return head.render() if head is not None else prime_head(PersonaSpec.from_cor(self.cor))

    def format_cor(self, cor: ChainOfReasoning) -> str:
        return prime_cor_text(PersonaSpec.from_cor(cor))


@dataclass
class Persona:
    spec: PersonaSpec
    inner: ACLanguage      # the attention-chain language (from ACCC); also the lint grammar
    db: str

    @property
    def name(self) -> str:
        return self.spec.name


def forge_persona(spec: PersonaSpec, *, db: str) -> Persona:
    """Mint a persona: forge the chain grammar via ACCC (ACCC → CORCC composition)."""
    inner = ac_forge(spec.name, [cor_chain(spec)], db=db)
    return Persona(spec=spec, inner=inner, db=db)


def inner_template(persona: Persona) -> str:
    """INNER attention chain — a template for a section / thinking. Not spoken."""
    return attention_block(persona.name, cor_chain(persona.spec))


def outer_template(persona: Persona) -> str:
    """OUTER CoR — the spoken paragraph skeleton that converges on a decision."""
    return cor_template(persona.spec)


def lint(persona: Persona, cor_text: str) -> tuple[list, list]:
    """Syntax-lint a CoR written in the persona's chain notation.

    This is the only check CORCC makes: is the CoR well-formed? A clean result
    means the model is still writing valid CoR (persona intact); violations mean
    it drifted out of the custom syntax ("melting"). No content is judged.
    """
    return ac_gate(persona.inner, cor_text)


def package(persona: Persona, *, out_dir: str, description: str | None = None):
    """Compile the CoR to a publishable `<name>/SKILL.md` package, its body rendered through `CorSkillSyntax`."""
    spec = persona.spec
    # the default carries the persona's blurb as it is: write_skill writes a description as a YAML scalar,
    # quoted and escaped wherever plain text would not parse back to itself
    desc = description or (
        f"Chain-of-reasoning (spoken, ends in a decision) — {spec.blurb}."
        if spec.blurb else "Chain-of-reasoning — spoken reasoning that ends in a decision."
    )
    body = CorSkillSyntax(cor=spec.as_cor()).render()
    return write_skill(spec.name, desc, body, out_dir=out_dir, extra={"kind": "chain-of-reasoning"})


def prime(persona: Persona) -> str:
    """The re-injectable prime, rendered through `CorPrimeSyntax`."""
    return CorPrimeSyntax(cor=persona.spec.as_cor()).render()
