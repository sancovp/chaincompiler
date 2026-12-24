"""The base's two seams to what is beneath it: honeyc's compile, and APE's grammar gate.

`compile_chain` wraps honeyc (parse, normalize, render), so a compiler above asks the base for a chain's lenses and
never reaches for the engine. `learn`, `gate`, `grammar_lines` and `foreign_tokens` are APE's
(`prompt_engineering.grammar`, their one home), given again here so that every compiler above takes them from the base.
"""
from __future__ import annotations

from honeyc.normalize import normalize
from honeyc.parser import parse_text
from honeyc.render import render

# the rulecatcher seam now lives in the base (DOWN edge):
from prompt_engineering.grammar import (
    ForeignToken,
    foreign_tokens,
    gate,
    grammar_lines,
    learn,
)


def compile_chain(chain: str) -> dict:
    """Compile a chain through HoneyC into semantic lenses."""
    program = parse_text(chain)
    return {
        "readable": render(program, "readable"),
        "triples": render(program, "triples"),
        "prose": render(program, "prose"),
        "statements": normalize(program),
    }


__all__ = ["compile_chain", "learn", "gate", "grammar_lines", "foreign_tokens", "ForeignToken"]
