"""Compile an attention chain into a usable attention-directing prompt block.

This is the AC-specific lens (HoneyC gives generic triples/prose; this turns an
AC into the actual block you inject to direct a model's attention).
"""
from __future__ import annotations

from chaincompiler.forge import chains
from honeyc.ast_nodes import Bounded, Chain, Entity, Glyph, Symbol, TypeAnn
from honeyc.parser import ParseError, parse_text

FOCUS = "write a focus, `[Focus]` or `|Held|`, as one word of letters A to Z, digits and `_`, no digit first"


def _label(term: object) -> str:
    if isinstance(term, Bounded):
        return _label(term.term)
    if isinstance(term, TypeAnn):
        return _label(term.term)
    if isinstance(term, Entity):
        return term.id
    if isinstance(term, Symbol):
        return term.name
    if isinstance(term, Glyph):
        return term.name or term.id
    raise ValueError(f"it holds a term that is no word: {FOCUS}")


def when_it_comes(whole: str, chain: str) -> str:
    """The line of a chain that is a part of a bigger one, `whole`: like any skill's it says when it is wanted, when that chain comes to it."""
    foci, held = parse_ac(chain)
    return f"WHEN {whole} comes to this step: {', '.join(foci)}" + (f", to {held}" if held else "")


def parse_ac(ac: str) -> tuple[list[str], str | None]:
    """Return (ordered foci, held focus) for an attention chain, read as the gate reads it: a comment beside it is none
    of it. Raises `ValueError`, in one line, for any other text: one the grammar does not read, one with something in it
    no arrow joins to the rest, one that holds several chains, since a block would say only the first, one with two held
    terms, for the same reason, and one with a term that is no word: a group, a transform, a placeholder."""
    read = []
    for text in chains(ac):
        try:
            statements = parse_text(text).statements
        except ParseError as exc:
            raise ValueError(f"not an attention chain: {exc}; {FOCUS}") from exc
        if len(statements) != 1 or not isinstance(statements[0], Chain):
            raise ValueError(f"not an attention chain: {text!r} is not terms joined, each to the next, by an arrow")
        read.append(statements[0])
    if not read:
        raise ValueError(f"not an attention chain: {ac!r}")
    if len(read) > 1:
        raise ValueError(f"not an attention chain but {len(read)}, and one is compiled at a time: {ac!r}")
    chain = read[0]
    try:
        foci = [_label(t) for t in chain.terms if not isinstance(t, Bounded)]
        held = [_label(t) for t in chain.terms if isinstance(t, Bounded)]
    except ValueError as exc:
        raise ValueError(f"not an attention chain: {ac!r}: {exc}") from exc
    if len(held) > 1:
        raise ValueError(f"not an attention chain: {ac!r} holds {len(held)} held terms, {', '.join(held)}, and it "
                         "converges on one")
    return foci, (held[0] if held else None)


def attention_block(name: str, ac: str) -> str:
    """The injectable prompt block that directs attention along the chain."""
    foci, held = parse_ac(ac)
    lines = [f"# Attention chain — {name}", "Attend, in order:"]
    lines += [f"  {i}. {focus}" for i, focus in enumerate(foci, 1)]
    if held:
        lines.append(f"Hold: {held}  ← converge attention here, then act")
    return "\n".join(lines)
