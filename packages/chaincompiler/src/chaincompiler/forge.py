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


@dataclass
class Misplaced:
    """A place of a candidate chain where its shape is not its language's: a term or an arrow, or the chain's end."""
    token: str
    message: str
    kind: str = "SHAPE"
    verdict: str = "orthogonal"


# what a chain is made of, whatever is written inside it and with or without a space between: an arrow or a relation; a
# focus; a held term; any other run of characters, a term with no brackets
_ARROW = r"-[^\W\d]\w*->|<[^\W\d]\w*[->]|[-=]+>|<[-=]+|[⇒⇔⇢↦→⟶⟼⇐←↔]"
_PART = re.compile(rf"(?P<arrow>{_ARROW})|(?P<focus>\[[^\[\]|⇒⇔⇢↦→⟶⟼]*[^\s\[\]|⇒⇔⇢↦→⟶⟼][^\[\]|⇒⇔⇢↦→⟶⟼]*\](?::\w+)?)"
                   rf"|(?P<held>\|[^|⇒⇔⇢↦→⟶⟼]*[^\s|⇒⇔⇢↦→⟶⟼][^|⇒⇔⇢↦→⟶⟼]*\|)|(?P<bare>(?:(?!{_ARROW})[^\s\[|])+|[\[|])")
_COMMENT = re.compile(r"^\s*#.*$|\s#\s.*$", re.S)
_SAID = {"focus": "a focus, `[Focus]`", "held": "a held term, `|Held|`", "bare": "a term with no brackets"}


def _chains(text: str) -> list[list[tuple[str, str, int]]]:
    """The chains `text` holds, each as its parts: the kind, the text and the start of each. How a chain is laid out is
    no part of it: an empty line, a `#` comment line and a comment after a chain are none of its text, and a line that
    ends on an arrow, or one that opens on an arrow, is one chain with the line right beside it — never past an empty or
    a comment line, which end a chain, so one cut off at its arrow is not completed by the next."""
    out: list[list[tuple[str, str, int]]] = []
    at, beside = 0, False
    for line in text.splitlines(keepends=True):
        said = _COMMENT.sub("", line)
        if said.strip():
            parts = [(m.lastgroup, m.group(0), at + m.start()) for m in _PART.finditer(said)]
            if beside and (out[-1][-1][0] == "arrow" or parts[0][0] == "arrow"):
                out[-1] += parts
            else:
                out.append(parts)
        beside = bool(said.strip())
        at += len(line)
    return out


def chains(text: str) -> list[str]:
    """The chains `text` holds, each on one line with one space between its parts."""
    return [" ".join(part for _, part, _ in parts) for parts in _chains(text)]


def _take_turns(parts: list[tuple[str, str, int]]) -> bool:
    """Whether a chain is terms joined by arrows: the two taking turns, a term at each end."""
    return len(parts) > 2 and bool(len(parts) % 2) and all((kind == "arrow") == bool(i % 2) for i, (kind, _, _) in enumerate(parts))


def one_chain(text: str) -> list[str]:
    """The terms of the one chain `text` is, a term alone being the shortest. Raises `ValueError`, in one line, for a
    text that is more than one, or whose terms are not joined, each to the next, by an arrow."""
    read = _chains(text)
    if len(read) != 1 or not (_take_turns(read[0]) or (len(read[0]) == 1 and read[0][0][0] != "arrow")):
        raise ValueError(f"{text!r} is not one chain, its terms joined each to the next by an arrow")
    return [part for kind, part, _ in read[0] if kind != "arrow"]


def laid_out(examples: list[str]) -> list[str]:
    """Examples as their chains, where every one is terms joined by arrows, so that a language learns nothing of how
    they were laid out; examples of any other notation as they are."""
    read = [parts for example in examples for parts in _chains(example)]
    if read and all(_take_turns(parts) for parts in read):
        return [chain for example in examples for chain in chains(example)]
    return examples


def _shape(language: Language, of_chains: bool) -> list[list[tuple[str, str, int]]]:
    """The examples a language's shape is read from. A language `of_chains` was made to be one of terms joined by
    arrows, so an example that is not is a broken one, and none of its shape is learned from it; of any other language
    nothing says so but its examples, and one that is not is what the notation allows: it has no such shape."""
    with connect(language.db) as cx:
        examples = [parts for a in fetch_artifacts(cx, scope=language.scope) for parts in _chains(a.content)]
    whole = [parts for parts in examples if _take_turns(parts)]
    return whole if of_chains or len(whole) == len(examples) else []


def misplaced(language: Language, candidate: str, *, of_chains: bool = False) -> list[tuple[int | None, Misplaced]]:
    """Every place of a candidate where its shape is not the one its language's examples show, each with where it
    starts, None for an end: two arrows, or two terms, side by side; an arrow opening or ending the chain; a term of a
    kind the examples have in no such place, inside the chain or at its end. How many terms a chain has, and what is
    written in them, is no part of its shape. A rule names one expected thing, so none can say that a focus or a held
    term may follow an arrow. A language whose examples are not terms joined by arrows has no such shape to hold."""
    examples = _shape(language, of_chains)
    if not examples:
        return []
    last = {parts[-1][0] for parts in examples}
    inside = {kind for parts in examples for kind, _, _ in parts[:-1:2]}
    ends = " or ".join(_SAID[k] for k in sorted(last))
    read = _chains(candidate)
    if not read:
        return [(None, Misplaced("", "there is no chain here"))]
    out: list[tuple[int | None, Misplaced]] = []
    for parts in read:
        if len(parts) == 1 and parts[0][0] != "arrow":
            out.append((None, Misplaced(parts[0][1], f"'{parts[0][1]}' alone is no chain: no arrow joins it to another term")))
            continue
        for i, (kind, text, start) in enumerate(parts):
            before = parts[i - 1] if i else None
            if kind == "arrow" and (before is None or before[0] == "arrow"):
                where = "opens the chain" if before is None else f"stands right after '{before[1]}'"
                out.append((start, Misplaced(text, f"'{text}' {where}, where a term belongs")))
            elif kind != "arrow" and before and before[0] != "arrow":
                out.append((start, Misplaced(text, f"'{text}' stands right after '{before[1]}', with no arrow between them")))
            elif kind != "arrow" and i < len(parts) - 1 and inside and kind not in inside:
                out.append((start, Misplaced(text, f"'{text}' stands inside the chain, where the language's examples have "
                                                   f"{' or '.join(_SAID[k] for k in sorted(inside))}")))
        kind, text, start = parts[-1]
        if kind not in last:
            out.append((None, Misplaced(text, f"the chain ends on '{text}', where the language's examples end on {ends}")))
    return out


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
        adopted = learn(cx, laid_out(examples), scope=scope, rule_types=rule_types, label=f"forge:{name}")
    return Language(name=name, scope=scope, db=db, rule_count=len(adopted), strict=strict)


def gate_language(language: Language, candidate: str, *, of_chains: bool = False) -> tuple[list, list]:
    """Lint a candidate chain against a forged language's ratified grammar, and hold its shape to the examples' own:
    rulecatcher learns a rule only where one thing always follows, so what a small corpus shows once, and a place where
    two things may stand, are checked here against the examples themselves (`misplaced`). How a chain is laid out is no
    fault: what the rules refuse in a text and not in its chains written out one to a line is none. A strict language
    also refuses every word its examples do not hold, checked the same way, since a token rule is learned only where a
    token recurs. `of_chains` says the language was made to be one of terms joined by arrows, as every attention chain's
    and skill chain's is, so one broken example among its own does not leave the others with no shape to hold."""
    written = "\n".join(chains(candidate)) if _shape(language, of_chains) else candidate
    with connect(language.db) as cx:
        violations, fixes = _gate(cx, candidate, scope=language.scope, strict=language.strict)
        if violations and written != candidate and not _gate(cx, written, scope=language.scope, strict=language.strict)[0]:
            violations, fixes = [], []
    named = {getattr(v, "start", None) for v in violations if hasattr(v, "found_token")}
    violations = list(violations) + [place for start, place in misplaced(language, candidate, of_chains=of_chains) if start not in named]
    if language.strict:
        known = vocabulary(language)
        violations += [ForeignWord(w) for w in dict.fromkeys(_WORD.findall(written)) if w not in known]
    return violations, fixes


def grammar(language: Language) -> list[str]:
    """The ratified grammar lines of a forged language."""
    with connect(language.db) as cx:
        return grammar_lines(list_rules(cx, "adopted", scope=language.scope))


def says(violation) -> str:
    """A violation of any of the gate's kinds in one line: what stands where, and what the language has there."""
    told = getattr(violation, "message", None)
    if not told and hasattr(violation, "found_token"):
        told = f"expected {violation.expected_token!r}, found {violation.found_token!r}"
    return f"{violation.verdict}: {told or f'{violation.token!r} is foreign to this language'}"


def package_skill(name: str, body: str, *, out_dir: str, description: str,
                  extra: dict | None = None):
    """Wrap a compiled chain body as a publishable `<name>/SKILL.md` package."""
    return write_skill(name, description, body, out_dir=out_dir, extra=extra)


__all__ = ["Language", "ForeignWord", "Misplaced", "chains", "forge", "gate_language", "grammar", "laid_out", "misplaced", "one_chain", "package_skill",
           "says", "vocabulary"]
