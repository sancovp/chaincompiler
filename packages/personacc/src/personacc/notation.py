"""PersonaCC notation — the PersonaBundle: what a persona actually IS.

THE RATIFIED DEFINITION (the author):

    a persona = a specific set of DESCRIPTION BLOCKS
              + a set of ACs (attention chains)
              + at least one CoR that USES them.

PersonaCC is the SYNTAX compiler for that bundle. Its source language is the 2023
SDNA-template block grammar: a persona prompt is a stack of `[KIND] … [/KIND]`
DESCRIPTION BLOCKS (role, description, approach, wrapper, invocation-terms, …)
wrapped around a reasoning core. Here that core is made rigorous: the reasoning
core is one-or-more `corcc.PersonaSpec` CoRs, each grounded in a set of `accc`
attention chains.

Two atoms compose UP into a bundle:
  - `Block`         — one description block. `kind` is a free string; NEW block
                      kinds are legal by design (the template-template rule: the
                      block grammar is extensible, not a closed enum).
  - `PersonaBundle` — the whole persona: blocks + ACs + ≥1 CoR + a blurb.

Note on the type below CORCC's `PersonaSpec`: that type is really the *COR SPEC*
(a half-persona — the spoken reasoning move-chain only). PersonaCC does NOT rename
it; it builds the FULL persona ABOVE it, adding the description blocks and the
attention chains the CoR is meant to use.
"""
from __future__ import annotations

from dataclasses import dataclass

from chaincompiler.syntax import grade  # APE's registry of languages, routed through CC
from corcc.forge import cor_chain
from corcc.notation import Move, PersonaSpec  # NOTE: really the COR SPEC (half-persona). Do not rename.


@dataclass(frozen=True)
class Block:
    """One description block of a persona prompt (an SDNA-template block).

    TYPE ⊥ SYNTAX (the author's law): a block is really a triple — (type-`kind`, `lang`,
    `body` string). The TYPE (what the block IS, e.g. "wrapper") is orthogonal to the
    SYNTAX it is rendered in; the same block type renders differently in different
    chain LANGUAGES (one uses only `⇒`, another `-> * + =` in sequence). The `body`
    string is one RENDER of the canonical typed content in a chosen language.

    - `kind` is a FREE STRING (e.g. "role", "description", "approach", "wrapper",
      "invocation_terms" — or anything new). New kinds are legal by design; the
      block grammar is a template-template, so it never closes over a fixed enum.
    - `lang` names the language the `body` is written in. "rune" (the default) is the
      Dense Rune-Chain, the language APE's registry holds built in. Other languages are
      lintable only once a gate is registered for them in APE's registry
      (`forge.register_lang_gate`, which registers through APE's `register_language`).
    - `body` is the block's string (a chain in `lang`, or — soup-grade — prose).
    """
    kind: str
    body: str
    lang: str = "rune"

    def __post_init__(self) -> None:
        if not self.kind or not self.kind.strip():
            raise ValueError("Block.kind must be a non-empty string")

    @property
    def is_chain(self) -> bool:
        """True iff this block's body is written in its own `lang`, as APE's registry of languages grades it: a rune
        body when it parses as a rune chain, a body in another registered language always (its gate decides whether
        it keeps to it), a body in a language registered nowhere never. The gate itself (the melt-gauge) runs in
        `forge.lint_blocks`."""
        return grade(self.body, self.lang) == "chain"

    @property
    def grade(self) -> str:
        """The syntaxification grade of this block:

        - "chain" — the body is real chain syntax in its `lang` (code-grade; melt-gaugeable).
        - "prose" — free natural language / an unlintable language (soup-grade; TOLERATED
          for migration only).

        This is the TOTAL-SYNTAXIFICATION gauge at the block level: every persona block
        should eventually grade "chain" (one notation all the way down); NL is licensed
        only as a component the syntax admits, never as a free-standing block.
        """
        return "chain" if self.is_chain else "prose"


@dataclass(frozen=True)
class PersonaBundle:
    """A persona: DESCRIPTION BLOCKS + ACs + ≥1 CoR that uses them.

    - `name`   : the persona's name (also the SKILL.md slug).
    - `blocks` : the description blocks (may be empty for a degenerate persona
                 whose identity is carried entirely by its CoR — e.g. the seeds).
    - `acs`    : attention-chain strings in the shared Dense-Rune notation
                 (`[Focus] ⇒ [Focus] ⇒ |Held|`), each parseable by `accc`.
    - `cors`   : one or more `corcc.PersonaSpec` CoRs. ≥1 is REQUIRED — a persona
                 with no reasoning core is not a persona.
    - `blurb`  : one-line description.
    """
    name: str
    blocks: tuple[Block, ...]
    acs: tuple[str, ...]
    cors: tuple[PersonaSpec, ...]
    blurb: str = ""

    def __post_init__(self) -> None:
        if not self.cors:
            raise ValueError(
                f"PersonaBundle {self.name!r} needs ≥1 CoR — a persona = description "
                "blocks + ACs + at least one CoR that uses them (the ratified definition)."
            )

    def block_kinds(self) -> tuple[str, ...]:
        return tuple(b.kind for b in self.blocks)


def bundle_of(spec: dict) -> PersonaBundle:
    """The persona a file states (`cli.py`): `name`, `blurb`, `moves` and `blocks`, and `chains`, its attention chains —
    without them, the one chain of its own moves. `ValueError` saying what is missing or cannot be read."""
    try:
        name, moves = spec["name"], tuple(Move(m["name"], tuple(m.get("cues", ()))) for m in spec["moves"])
        cor = PersonaSpec(name=name, blurb=spec.get("blurb", ""), moves=moves)
        blocks = tuple(Block(kind=b["kind"], body=b["body"], lang=b.get("lang", "prose")) for b in spec.get("blocks", ()))
        return PersonaBundle(name=name, blurb=cor.blurb, blocks=blocks, cors=(cor,),
                             acs=tuple(spec.get("chains") or [cor_chain(cor)]))
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError(f"this is no persona's file: it needs a `name` and `moves`, each with a `name`, and of each of its "
                         f"`blocks` a `kind` and a `body` ({type(exc).__name__}: {exc})") from exc
