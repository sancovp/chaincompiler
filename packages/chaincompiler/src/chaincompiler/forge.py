"""forge.py — the generic compiler-compiler core (the "forge a language" move).

This is the machine the *CC are *made FROM* (DESIGN.md §2: ACCC/CORCC/SCCC import CC). A forged
language = a rulecatcher SCOPE holding a ratified grammar; `forge` mints one, `gate_language` enforces it,
`grammar` reads it back, `package_skill` wraps a compiled body as a publishable `<name>/SKILL.md`. Each
*CC calls these with its own chain-kind prefix + render/parse and adds nothing to the mechanism.

CC imports only DOWN (APE + rulecatcher); it never imports the *CC.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from prompt_engineering import grammar_lines, learn

from .skillpack import write_skill
from prompt_engineering.grammar import gate as _gate
from rulecatcher.db import clear_scope, connect, fetch_artifacts, list_rules

_WORD = re.compile(r"[^\W\d_][\w-]*")       # a word of a chain: a focus, a held term, a step's name


@dataclass
class Language:
    """A forged language: a rulecatcher scope holding a ratified grammar. `strict` says its vocabulary is pinned:
    its gate refuses a word its examples do not hold."""
    name: str
    scope: str
    db: str
    rule_count: int
    strict: bool = False


@dataclass
class ForeignWord:
    """A word of a candidate chain that a strict language's examples do not hold."""
    token: str
    kind: str = "IDENTIFIER"
    verdict: str = "syntax_break"

    @property
    def message(self) -> str:
        return f"'{self.token}' is not a word of this language"


def vocabulary(language: Language) -> set[str]:
    """Every word of the examples a language was forged from — what a strict language's gate admits."""
    with connect(language.db) as cx:
        return {w for a in fetch_artifacts(cx, scope=language.scope) for w in _WORD.findall(a.content)}


def forge(kind: str, name: str, examples: list[str], *, db: str, strict: bool = False,
          replace: bool = False) -> Language:
    """Mint a `kind` language for `name` from example chains (scope = `<kind>:<name>`).

    strict=False → learn the SHAPE only (next_kind): any vocabulary is allowed.
    strict=True  → also pin the vocabulary: the token rules rulecatcher can learn (next_token), and every word of
                   the examples — the gate refuses a chain of the right shape in other words.
    replace=True → the language is made of these examples alone: what the scope learned before is cleared first.
                   Without it a forge adds to the scope, so a name forged again grows the language it already has.
    """
    scope = f"{kind}:{name}"
    rule_types = ("next_kind", "next_token") if strict else ("next_kind",)
    with connect(db) as cx:
        if replace:
            clear_scope(cx, scope)
        adopted = learn(cx, examples, scope=scope, rule_types=rule_types, label=f"forge:{name}")
    return Language(name=name, scope=scope, db=db, rule_count=len(adopted), strict=strict)


def gate_language(language: Language, candidate: str) -> tuple[list, list]:
    """Lint a candidate chain against a forged language's ratified grammar. A strict language also refuses every
    word its examples do not hold: rulecatcher learns a token rule only where a token recurs, so on a small corpus
    its rules pin none of the vocabulary, and the words are checked here against the examples themselves."""
    with connect(language.db) as cx:
        violations, fixes = _gate(cx, candidate, scope=language.scope, strict=language.strict)
    if language.strict:
        known = vocabulary(language)
        violations = list(violations) + [ForeignWord(w) for w in dict.fromkeys(_WORD.findall(candidate))
                                         if w not in known]
    return violations, fixes


def grammar(language: Language) -> list[str]:
    """The ratified grammar lines of a forged language."""
    with connect(language.db) as cx:
        return grammar_lines(list_rules(cx, "adopted", scope=language.scope))


def package_skill(name: str, body: str, *, out_dir: str, description: str,
                  extra: dict | None = None):
    """Wrap a compiled chain body as a publishable `<name>/SKILL.md` package."""
    return write_skill(name, description, body, out_dir=out_dir, extra=extra)


__all__ = ["Language", "ForeignWord", "forge", "gate_language", "grammar", "package_skill", "vocabulary"]
