"""syntax.py — the persona template every persona text ChainCompiler writes renders through (DESIGN.md §6).

APE holds the template, `Persona`, its registry of persona syntaxes and its registry of languages; the packages above
take them from here, so the base is the one package that imports APE. A persona syntax ChainCompiler declares is a
subclass of `Persona` registered with `register_syntax`: its sections in order, each a typed field, the language its
persona is written in (`LANGUAGE`) and that language's legend in a section of its own, `legend`. A persona text is
made by filling the syntax and rendering it, and read back through the same syntax to the sections it was made from.

    Field                  how a syntax declares a section with a default, as APE's template does
    rune_legend()          the key of the rune chain, the language ChainCompiler's personas are written in
    declared(package)      the syntaxes a package of ChainCompiler declares
    is_persona_text(text)  whether a text was rendered through a persona syntax (it holds the `modes` markers)
    register_block(cls)    APE's block registry, which a block a syntax declares joins, so a persona's declarative spec
                           (`Persona.spec()`) builds it again
"""
from __future__ import annotations

from typing import Dict, List, Type

from prompt_engineering.blocks import Text, register_block
from prompt_engineering.cognition import AttentionChain, ChainOfReasoning, chain_notation, parse_chain
from prompt_engineering.languages import LANGUAGES, gate_body, grade, register_language
# `Field` is the one APE's template declares a defaulted section with, taken from it, so a syntax declared here
# declares its sections as the template does and no package above names the model library under it
from prompt_engineering.persona_syntax import (MODE_INSTRUCTION, SYNTAXES, Field, KindedBlock, Legend, Modes, Persona, Piece,
                                               Pieces, read_persona, register_syntax, render_persona)

# the rune chain's notation, each mark with what it means: the legend every rune persona carries
RUNE_LEGEND: Dict[str, str] = {
    "[Focus]": "a move, attended to in the order the chain gives",
    "⇒": "then: the next move follows the one before it",
    "|Held|": "the held move, where the chain converges",
}


def rune_legend() -> Legend:
    """The key of the rune chain, a section of every persona written in it."""
    return Legend(terms=dict(RUNE_LEGEND))


def declared(package: str) -> List[Type[Persona]]:
    """Every persona syntax registered in APE by a module of `package` (its import name)."""
    return [cls for cls in SYNTAXES.values() if cls.__module__.split(".")[0] == package]


def is_persona_text(text: str) -> bool:
    """Whether a text was rendered through a persona syntax with APE's default markers: every syntax carries `modes`,
    so its opening and closing markers both stand in the text."""
    opening, closing = (m.format(section="modes") for m in Persona.MARKERS)
    return opening in text and closing in text


__all__ = ["Persona", "Field", "KindedBlock", "Legend", "Modes", "Piece", "Pieces", "Text", "AttentionChain", "ChainOfReasoning",
           "MODE_INSTRUCTION", "LANGUAGES", "SYNTAXES", "register_syntax", "render_persona", "read_persona",
           "register_language", "grade", "gate_body", "parse_chain", "chain_notation", "RUNE_LEGEND", "rune_legend",
           "declared", "is_persona_text", "register_block"]
