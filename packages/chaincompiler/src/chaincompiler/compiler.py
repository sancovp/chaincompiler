"""compiler.py — what every chain compiler shares, as one class filled from one file (DESIGN.md §4, §5).

A chain compiler learns a language from example chains, holds a chain to it, reads the language back, reads a chain into
its parts, and writes them as a skill and as a prime. `ChainCompiler` is those acts over the base's own forge; what a
compiler has of its own — its kind, how its chain is read, how it is written — is its file, `compiler.toml`, whose form is
`design/the-deep-compilers.md`'s. `make_package` writes a compiler as a package beside the ones here, which binds this
class to its file and holds no logic of its own.
"""
from __future__ import annotations

from collections import namedtuple
from dataclasses import dataclass, field, fields
from importlib import invalidate_caches, metadata
from importlib.util import find_spec
import json
import keyword
from pathlib import Path
import re
import shlex
import shutil
import sys
import tempfile
import tomllib
from urllib.parse import urlparse
from urllib.request import url2pathname

from honeyc.ast_nodes import Bounded, Chain, Entity, Glyph, Symbol, TypeAnn
from honeyc.parser import ParseError, parse_text

from .forge import _PART, ForeignWord, Language, Misplaced, chains, gate_language, one_chain, package_skill, says
from .forge import forge as forge_language
from .forge import grammar as grammar_of
from .skillpack import skill_markdown, slugify
from .template import Template

BODY = """{about}

## Chain (custom syntax)
```rune
{chain}
```

## How to use it
{block}"""

PAGE = """{about}

This page is a compiler: it makes {one} out of a chain, and nothing else has to be installed beside `chaincompiler`.

## Make one

Write the chain as the examples below are written, then run, from the folder this page's path is told from:

```bash
chaincompiler compiler use <the path of this page> <name> {example} --out <a folder>
```

It writes `<a folder>/<name>/SKILL.md`. A chain that is not {one} is refused, with what is wrong with it, and nothing is
written: mend the chain and run it again. Never write such a skill by hand.

## How its chain is written

{parts}
{order}{words}
Examples:

{examples}

It must refuse:

{refuses}

## The compiler itself

What the command reads. It is not for you to change.

{fence}toml
{file}{fence}"""

PRIME = """# PRIME — {title} language "{language}"

Write each {title} as a chain of this shape. Every one you write is gated against the language; mend what the gate refuses
before you go on.

## Ratified grammar ({rules} rules)
{grammar}

## An example, compiled
{block}"""

FUNCTIONS = ("forge", "gate", "grammar", "parse", "block", "package", "prime")
TEXTS = {"description": set(), "block": set(), "body": {"block"}, "prime": {"block", "language", "grammar", "rules"}}
VALUES = {"name", "chain", "count", "about", "title"}
MAY_BE_LEFT_OUT = ("order", "one_word", "also")

_NAME = re.compile(r"[a-z][a-z0-9_]*")
_FORM = re.compile(r"\[(?:(?P<mark>[A-Za-z]\w*):)?\*\]|\|\*\||\*")
_TERM = re.compile(r"\[(?:(?P<mark>[A-Za-z]\w*):)?(?P<focus>[^\[\]]*)\]|\|(?P<held>[^|]*)\||(?P<bare>.+)", re.S)
_ARROWS = "⇒⇔⇢↦→⟶⟼"
_SAID = re.compile(rf"\[(?:(?P<mark>[A-Za-z]\w*):)?(?P<focus>[^\[\]|{_ARROWS}\n]*[^\s\[\]|{_ARROWS}][^\[\]|{_ARROWS}\n]*)\]"
                   r"|\|(?P<held>[^|\n]*[^|\s][^|\n]*)\|")


def _word(said: str) -> str:
    """A term's words as one word of the notation: the same words the same one, and other words another."""
    plain = "".join(c if c.isascii() else f"u{ord(c):04x}" if c.isalnum() else " " for c in said)
    return "w_" + "_".join(re.findall(r"[A-Za-z0-9]+", plain))


def _label(term: object) -> str | None:
    """What a term of honeyc's says: its word, or nothing for one that is no word."""
    if isinstance(term, (Bounded, TypeAnn)):
        return _label(term.term)
    if isinstance(term, Entity):
        return term.id
    if isinstance(term, Symbol):
        return term.name
    return (term.name or term.id) if isinstance(term, Glyph) else None


def _forms(written: str | list[str]) -> list[str]:
    return [written] if isinstance(written, str) else list(written)


def _order(text: str, parts: dict) -> re.Pattern:
    """`order` as a pattern over a chain's parts, each written as its name and a semicolon."""
    out = []
    for token in re.findall(r"[A-Za-z_]\w*|\S", text):
        if token in parts:
            out.append(f"(?:{token};)")
        elif token in "+?*()|":
            out.append(token)
        else:
            raise ValueError(f"`order` holds {token!r}, which is no part and none of + ? * ( ) |")
    try:
        return re.compile("".join(out))
    except re.error as exc:
        raise ValueError(f"`order`, {text!r}, cannot be read: {exc}") from None


def _cannot(name: object, wrong: list[str]) -> ValueError:
    return ValueError(f"{name or 'the compiler'} cannot be made from its file:\n  " + "\n  ".join(wrong))


@dataclass
class ChainCompiler:
    """A chain compiler: the acts every one shares, over the base's forge, with one compiler's file filled in. Raises
    `ValueError` naming everything that is wrong with the file at once."""
    name: str
    kind: str
    title: str
    about: str
    parts: dict[str, str | list[str]]
    writes: dict[str, str]
    examples: dict[str, list[str]]
    refuses: list[str]
    order: str = ""
    one_word: bool = False
    also: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        wrong = self._misstated()
        if wrong:
            raise _cannot(self.name, wrong)
        self._single = {part for part, written in self.parts.items() if _forms(written) == ["|*|"]}
        self._of = {form: part for part, written in self.parts.items() for form in _forms(written)}
        self._parsed = namedtuple("Parsed", self.parts)
        self._templates, self._takes = {}, None
        for what, text in {"body": BODY, "prime": PRIME, **self.writes}.items():
            try:
                self._templates[what] = Template(text, VALUES | set(self.parts) | TEXTS[what])
            except ValueError as exc:
                wrong.append(f"writes.{what}: {exc}")
        try:
            self._takes = _order(self.order, self.parts) if self.order else None
        except ValueError as exc:
            wrong.append(str(exc))
        if wrong:
            raise _cannot(self.name, wrong)

    def _misstated(self) -> list[str]:
        """What of the file is of the wrong kind, or names a thing in a way nothing can be made with."""
        wrong = []
        for key in ("name", "kind"):
            said = getattr(self, key)
            if not isinstance(said, str) or not _NAME.fullmatch(said) or keyword.iskeyword(said):
                wrong.append(f"`{key}` is {said!r}: small letters a to z, digits and `_`, a letter first")
        if self.name in sys.stdlib_module_names:
            wrong.append(f"`name` is {self.name!r}, a module of Python's own")
        if not isinstance(self.title, str) or not re.fullmatch(r"\w[\w -]*", self.title):
            wrong.append(f"`title` is {self.title!r}: what one such chain is called, in words")
        if not isinstance(self.about, str) or not self.about.strip():
            wrong.append("`about` says nothing")
        if not isinstance(self.order, str) or not isinstance(self.one_word, bool):
            wrong.append("`order` is a text and `one_word` is true or false")
        tables = {"parts": self.parts, "writes": self.writes, "examples": self.examples, "also": self.also}
        off = [f"`{key}` is no table" for key, table in tables.items() if not isinstance(table, dict)]
        if off:
            return wrong + off
        taken: dict[str, str] = {}
        for part, written in self.parts.items():
            if not part.isidentifier() or keyword.iskeyword(part) or part.startswith("_") or part in (
                    VALUES | TEXTS["prime"] | {"it", "n"}):
                wrong.append(f"a part cannot be called {part!r}: one word, and none of the names a text has already")
            for form in (_forms(written) if isinstance(written, (str, list)) and written else [None]):
                read = _FORM.fullmatch(form) if isinstance(form, str) else None
                if not read:
                    wrong.append(f"the part {part!r} is written {form!r}: write `[*]`, `[word:*]`, `|*|` or `*`")
                elif self.one_word and read["mark"]:
                    wrong.append(f"the part {part!r} is written {form!r}: a marked term is no word of the rune chain, so "
                                 "leave `one_word` out")
                elif form in taken:
                    wrong.append(f"the parts {taken[form]!r} and {part!r} are written alike, {form!r}")
                else:
                    taken[form] = part
        if not self.parts:
            wrong.append("`parts` names no part of the chain")
        wrong += [f"`writes.{key}` is not given" for key in ("description", "block") if not self.writes.get(key)]
        for key, text in self.writes.items():
            if key not in TEXTS or not isinstance(text, str):
                wrong.append(f"`writes.{key}` is no text of a compiler's: there are {', '.join(TEXTS)}")
        for language, given in self.examples.items():
            if not re.fullmatch(r"[A-Za-z][\w-]*", language):
                wrong.append(f"a language cannot be called {language!r}")
            if not isinstance(given, list) or not given or not all(isinstance(c, str) and c.strip() for c in given):
                wrong.append(f"the language {language!r} is no list of example chains")
        if not self.examples:
            wrong.append("`examples` holds no language")
        if not isinstance(self.refuses, list) or not self.refuses or not all(isinstance(c, str) for c in self.refuses):
            wrong.append("`refuses` names no chain the compiler must not take, so nothing would show that it refuses any")
        further = list(self.also.values())
        for own, name in self.also.items():
            if (own not in FUNCTIONS or not isinstance(name, str) or not name.isidentifier() or keyword.iskeyword(name)
                    or name in FUNCTIONS or further.count(name) > 1):
                wrong.append(f"`also.{own}` is {name!r}: a further name, its own, for one of {', '.join(FUNCTIONS)}")
        return wrong

    # ── its file ─────────────────────────────────────────────────────────────────────────────────────────────────
    @classmethod
    def of(cls, spec: dict) -> "ChainCompiler":
        """The compiler a file states; `ValueError` naming what it lacks and what it holds that means nothing."""
        known = [f.name for f in fields(cls)]
        wrong = [f"`{key}` is not given" for key in known if key not in spec and key not in MAY_BE_LEFT_OUT]
        wrong += [f"{key!r} means nothing in a compiler's file" for key in spec if key not in known]
        if wrong:
            raise _cannot(spec.get("name"), wrong)
        return cls(**spec)

    @classmethod
    def load(cls, path: str | Path) -> "ChainCompiler":
        return cls.of(read_spec(path))

    def spec(self) -> dict:
        """What the compiler's file states, a thing left out left out."""
        said = {f.name: getattr(self, f.name) for f in fields(self)}
        return {key: value for key, value in said.items() if key not in MAY_BE_LEFT_OUT or value}

    @property
    def one(self) -> str:
        """One of its chains, in words: `a ritual`, `an attention chain`."""
        return f"{'an' if self.title[0].lower() in 'aeiou' else 'a'} {self.title}"

    # ── what every chain compiler does ───────────────────────────────────────────────────────────────────────────
    def _learned(self, text: str) -> tuple[str, dict[str, str]]:
        """A text as a language learns it, and what each word put in it stands for: a term's words put as one word, and
        its mark as another, so that nothing said in a chain is taken for its grammar. A chain of one-word terms is
        learned as it stands."""
        if self.one_word:
            return text, {}
        stands: dict[str, str] = {}

        def one(m: re.Match) -> str:
            said = (m["held"] if m["held"] is not None else m["focus"]).strip()
            stands[_word(said)] = said
            if m["held"] is not None:
                return f"|{_word(said)}|"
            if m["mark"]:
                stands[f"p_{m['mark']}"] = m["mark"]
            return f"[{'p_' + m['mark'] + ':' if m['mark'] else ''}{_word(said)}]"
        return _SAID.sub(one, text), stands

    def forge(self, name: str, examples: list[str], *, db: str, strict: bool = False, replace: bool = False) -> Language:
        """Mint a language of this kind from example chains; `strict` pins its terms, `replace` forgets what the name learned
        before. Any example is learned from, so a caller can gate a line of a corpus against the others."""
        return forge_language(self.kind, name, [self._learned(e)[0] for e in examples], db=db, strict=strict,
                              replace=replace)

    def gate(self, language: Language, text: str) -> tuple[list, list]:
        """Hold every chain of a text to a language. What the gate calls clean `package` compiles, a chain at a time."""
        learned, stands = self._learned(text)
        violations, fixes = gate_language(language, learned, of_chains=True)
        for word in sorted(stands, key=len, reverse=True):                    # a refusal speaks in the text's own words
            for v in violations:
                if isinstance(v, (ForeignWord, Misplaced)):
                    v.token = v.token.replace(word, stands[word])
                if isinstance(v, Misplaced):
                    v.message = v.message.replace(word, stands[word])
        if not violations or not self.one_word:             # what a person can read of a refusal first, then the rules' own
            unread = []
            for chain in chains(text):
                try:
                    self.parse(chain)
                except ValueError as exc:
                    unread.append(Misplaced(chain, str(exc), verdict="syntax_break"))
            violations = unread + violations
        return violations, fixes

    def grammar(self, language: Language) -> list[str]:
        return grammar_of(language)

    def _terms(self, chain: str) -> list[tuple[str, str]]:
        """Each term of one chain, as the form it is written in and what it says."""
        out = []
        if not self.one_word:
            for term in one_chain(chain):
                m = _TERM.fullmatch(term)
                if m["held"] is not None:
                    form, said = "|*|", m["held"]
                elif m["bare"]:
                    form, said = "*", m["bare"]
                else:
                    form, said = f"[{m['mark'] + ':' if m['mark'] else ''}*]", m["focus"]
                    if form not in self._of and m["mark"] and "[*]" in self._of:       # no part's mark: some of the words
                        form, said = "[*]", f"{m['mark']}:{said}"
                out.append((form, said.strip()))
            if len(out) < 2:
                raise ValueError(f"{chain!r} alone is no chain: no arrow joins it to another term")
            return out
        try:
            read = parse_text(chain).statements
        except ParseError as exc:
            raise ValueError(f"{exc}; a term is one word of letters A to Z, digits and `_`, no digit first") from exc
        if len(read) != 1 or not isinstance(read[0], Chain):
            raise ValueError(f"{chain!r} is not terms joined, each to the next, by an arrow")
        for term in read[0].terms:
            said, inner = _label(term), term.term if isinstance(term, TypeAnn) else term
            if said is None:
                raise ValueError(f"{chain!r} holds a term that is no word")
            out.append(("|*|" if isinstance(term, Bounded) else "[*]" if isinstance(inner, Entity) else "*", said))
        return out

    def parse(self, chain: str):
        """One chain's parts, by name and in the order the file gives them: a held part its words or None, any other the
        list of its terms. Raises `ValueError`, in one line, for a text that is not one chain of this kind."""
        read = chains(chain)
        try:
            if len(read) != 1:
                raise ValueError(f"{chain!r} holds {len(read)} chains, and one is compiled at a time" if read
                                 else f"{chain!r} holds no chain")
            found: dict[str, list[str]] = {part: [] for part in self.parts}
            took = []
            for form, said in self._terms(read[0]):
                part = self._of.get(form)
                if part is None:
                    raise ValueError(f"{said!r} is written as no part of it is; its parts are "
                                     + ", ".join(f"{p} `{'` or `'.join(_forms(w))}`" for p, w in self.parts.items()))
                found[part].append(said)
                took.append(part)
            for part in self._single:
                if len(found[part]) > 1:
                    raise ValueError(f"it has {len(found[part])} of {part!r}, {found[part]}, and one is all it can have")
            if self._takes and not self._takes.fullmatch("".join(f"{part};" for part in took)):
                raise ValueError(f"it goes {', '.join(took)}, and its order is `{self.order}`")
        except ValueError as exc:
            raise ValueError(f"not {self.one}: {exc}") from exc
        return self._parsed(**{part: (terms[0] if terms else None) if part in self._single else terms
                               for part, terms in found.items()})

    def _written(self, what: str, name: str, chain: str, **more) -> str:
        parts = self.parse(chain)
        count = sum(len(v) if isinstance(v, list) else v is not None for v in parts)
        return self._templates[what].write(name=name, chain=chain.strip(), count=count, about=self.about,
                                           title=self.title, **parts._asdict(), **more)

    def block(self, name: str, chain: str) -> str:
        """The chain as the text a model is given to follow."""
        return self._written("block", name, chain)

    def package(self, name: str, chain: str, *, out_dir: str | Path, description: str | None = None) -> Path:
        """Compile one chain to a skill, `<out_dir>/<name>/SKILL.md`; return its path."""
        body = self._written("body", name, chain, block=self.block(name, chain))
        return package_skill(name, body, out_dir=out_dir, extra={"kind": slugify(self.title)},
                             description=description or self._written("description", name, chain))

    def prime(self, language: Language, exemplar: str) -> str:
        """The block that primes a model to write in a language: its grammar, and one chain of it compiled."""
        rules = self.grammar(language)
        return self._written("prime", language.name, exemplar, block=self.block(language.name, exemplar),
                             language=language.name, grammar="\n".join(rules or ["(none)"]), rules=str(len(rules)))

    def page(self) -> str:
        """The compiler as a skill's page: what it makes, how its chain is written, the command that runs it, and its file,
        whole. So a compiler goes wherever a skill goes, and `read_spec` reads it back from the page alone."""
        file = toml_text(self.spec())
        runs = [len(run) for run in re.findall(r"`+", file)]
        return skill_markdown(slugify(self.name), f"WHEN {self.one} is wanted, make it from a chain with this compiler. {' '.join(self.about.split())}", PAGE.format(
            about=self.about, one=self.one, example=shlex.quote(next(iter(self.examples.values()))[0]),
            words="Each term is one word of letters A to Z, digits and `_`.\n" if self.one_word else "",
            parts="\n".join(f"- {part}: `{'` or `'.join(_forms(written))}`" for part, written in self.parts.items()),
            order=f"\nIn this order: `{self.order}` (`+` one or more, `?` may be missing, `*` any number).\n" if self.order else "",
            examples="\n".join(f"    {c}" for given in self.examples.values() for c in given),
            refuses="\n".join(f"    {c}" for c in self.refuses),
            fence="`" * max([3, *(n + 1 for n in runs)]), file=file), extra={"kind": "compiler"})

    # ── its trial of itself ──────────────────────────────────────────────────────────────────────────────────────
    def trial(self) -> list[str]:
        """What the compiler does otherwise than its file says it must, each in a line: an example its own language
        refuses or that makes no skill that loads, an example with an arrow taken out that it takes, a chain it is told
        to refuse that it takes. Everything is made in a folder that is gone afterwards."""
        from skilltree import Skill
        wrong = []
        with tempfile.TemporaryDirectory() as tmp:
            for called, given in self.examples.items():
                language = self.forge(called, given, db=str(Path(tmp) / "trial.db"))
                for text in given:
                    refused = self.gate(language, text)[0]
                    if refused or len(chains(text)) != 1:
                        wrong.append(f"the language {called!r} refuses its own example {text!r}: "
                                     + (says(refused[0]) if refused else "it is not one chain"))
                        continue
                    problems = Skill.read(self.package("trial", text, out_dir=tmp).parent).problems()
                    if problems:
                        wrong.append(f"the skill made from {text!r} does not load: {'; '.join(map(str, problems))}")
                    for m in _PART.finditer(text):
                        cut = text[:m.start()] + " " + text[m.end():]
                        if m.lastgroup == "arrow" and not self.gate(language, cut)[0]:
                            wrong.append(f"the language {called!r} takes {cut!r}, its own example with an arrow out")
                wrong += [f"the language {called!r} takes {text!r}, which its file says it must refuse"
                          for text in self.refuses if not self.gate(language, text)[0]]
        return wrong


# ── a compiler's file, read and written ──────────────────────────────────────────────────────────────────────────
def read_spec(path: str | Path) -> dict:
    """What a compiler's file states, from the file, from a made package's folder, or from a compiler's page (`page`),
    wherever it stands. `ValueError` for one that cannot be read as a table, `FileNotFoundError` for a folder that holds
    none."""
    path = Path(path)
    if path.is_dir():
        found = [*path.glob("src/*/compiler.toml"), *path.glob("compiler.toml")]
        if len(found) != 1:
            raise FileNotFoundError(f"{path} is the folder of no compiler: it holds {len(found) or 'no'} compiler.toml")
        path = found[0]
    try:
        text = path.read_text(encoding="utf-8-sig")               # some editors write a mark at a file's head
        if path.suffix == ".md":
            held = re.findall(r"^(`{3,})toml\n(.*?)^\1$", text, re.M | re.S)
            if not held:
                raise ValueError(f"{path} is the page of no compiler: it holds no compiler's file")
            text = held[-1][1]                                      # its file stands last, whatever its own words show
        return tomllib.loads(text)
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        raise ValueError(f"{path} cannot be read: {exc}") from exc


def toml_value(value) -> str:
    """A text, a yes or no, or a list of them as TOML writes it; a text of several lines as lines."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        held = [toml_value(v) for v in value]
        return "[" + "".join(f"\n    {v}," for v in held) + "\n]" if len(held) > 1 else f"[{''.join(held)}]"
    said = json.dumps(value, ensure_ascii=False).replace("\x7f", "\\u007f")
    if "\n" in value and "\\" not in value:
        return '"""\n' + said[1:-1].replace("\\n", "\n") + '"""'
    return said


def toml_text(spec: dict) -> str:
    """A compiler's or a family's file: its plain keys, then each table. It reads back the same, or `ValueError`."""
    def key(k: str) -> str:
        return k if re.fullmatch(r"[\w-]+", k, re.A) else json.dumps(k, ensure_ascii=False)

    def table(held: dict, at: list[str]) -> list[str]:
        plain = [f"{key(k)} = {toml_value(v)}" for k, v in held.items() if not isinstance(v, dict)]
        lines = ([f"[{'.'.join(map(key, at))}]"] if at and (plain or not held) else []) + plain
        out = ["\n".join(lines)] if lines else []
        for k, v in held.items():
            out += table(v, [*at, k]) if isinstance(v, dict) else []
        return out
    text = "\n\n".join(table(spec, [])) + "\n"
    if tomllib.loads(text) != spec:
        raise ValueError("what is to be written would not read back the same")
    return text


# ── a compiler as a package ──────────────────────────────────────────────────────────────────────────────────────
_INIT = '''"""{name} — compiles {one}. Its file is `compiler.toml`; what it does is `chaincompiler.compiler`'s."""
from __future__ import annotations

from pathlib import Path

from chaincompiler import Language
from chaincompiler.compiler import ChainCompiler

__version__ = "0.1.0"

COMPILER = ChainCompiler.load(Path(__file__).with_name("compiler.toml"))

forge, gate, grammar = COMPILER.forge, COMPILER.gate, COMPILER.grammar
parse, block, package, prime = COMPILER.parse, COMPILER.block, COMPILER.package, COMPILER.prime
{also}
__all__ = {all}
'''
_NOTATION = '''"""The example chains {name}'s languages are made from, as its `compiler.toml` states them."""
from . import COMPILER

SEED_LANGUAGES = COMPILER.examples
{names}
'''
_RENDER = '''"""How {name} reads a chain and writes it."""
from . import {all}
'''
_CLI = '''"""The command `{name}`: `chaincompiler.command`'s, over this package's compiler."""
from chaincompiler.command import command_of

from . import COMPILER, __version__

main = command_of(COMPILER, __version__)

if __name__ == "__main__":
    main()
'''
_TEST = '''"""{name} does what its file says: it takes its examples and refuses what it must."""
import pytest

import {name}


def test_it_takes_every_example_and_refuses_each_with_an_arrow_out_and_all_it_must():
    assert {name}.COMPILER.trial() == []


@pytest.mark.parametrize("chain", {name}.COMPILER.refuses)
def test_what_it_must_refuse_is_refused(tmp_path, chain):
    for called, given in {name}.COMPILER.examples.items():
        language = {name}.forge(called, given, db=str(tmp_path / "t.db"))
        assert {name}.gate(language, chain)[0]
'''
_README = '''# {name}

{about}

A chain compiler, made by ChainCompiler from one file, `src/{name}/compiler.toml`. Change that file and everything here
follows it.

```bash
pip install -e .
{name} package my-first {example} --out .
{name} gate my-chains.txt
{name} forge mine my-chains.txt
```

In one environment only one thing answers to a name: where a module, a package or a command `{name}` is installed already,
nothing would say which of the two you have. Give this one an environment of its own: `python3 -m venv .venv`, then
`.venv/bin/pip install -e .`, and call it as `.venv/bin/{name}`.

The first compiles one chain to a skill, a folder with a `SKILL.md`: put it where your agent's skills are, or name it in a
skill chain as `[skill:my-first]`. The second holds the chains of a file, one to a line, to its shape. The third makes a
language of your own from them.

This folder is a skill too: `SKILL.md` tells an agent what the compiler makes and how to run it, and holds the compiler
whole. `chaincompiler gba give <an agent's folder> . --under compilers` gives it to an agent.
'''
_BUILD = '''[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "{name}"
version = "0.1.0"
description = "Compiles {one}: a chain compiler made by ChainCompiler from one file"
readme = "README.md"
requires-python = ">=3.11"
dependencies = ["chaincompiler>={release}"]

[project.scripts]
{name} = "{name}.cli:main"

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
{name} = ["compiler.toml"]
'''


def make_package(compiler: ChainCompiler, out_dir: str | Path) -> Path:
    """Write a compiler as a package, `<out_dir>/<name>/`, once its trial finds nothing wrong; `ValueError` naming what
    the trial found, `FileExistsError` for a folder that is there. Written beside its place and moved in whole, so a
    refusal or a failure leaves nothing."""
    from . import __version__
    target = Path(out_dir) / compiler.name
    if target.exists():
        raise FileExistsError(f"{target} is there already, and nothing is written over it")
    wrong = compiler.trial()
    if wrong:
        raise ValueError(f"{compiler.name} was tried and does not do what its file says; nothing is written:\n  "
                         + "\n  ".join(wrong))
    name, also = compiler.name, compiler.also
    said = {"name": name, "one": compiler.one, "about": compiler.about, "release": __version__,
            "example": shlex.quote(next(iter(compiler.examples.values()))[0])}
    files = {
        "pyproject.toml": _BUILD.format(**said),
        "README.md": _README.format(**said),
        "SKILL.md": compiler.page(),
        f"src/{name}/compiler.toml": toml_text(compiler.spec()),
        f"src/{name}/__init__.py": _INIT.format(
            **said, all=json.dumps([*FUNCTIONS, *also.values(), "Language", "COMPILER", "__version__"]),
            also="".join(f"{further} = {own}\n" for own, further in also.items())),
        f"src/{name}/notation.py": _NOTATION.format(**said, names="\n".join(
            f"{re.sub(r'[^A-Z0-9_]', '_', called.upper())}_{compiler.kind.upper()} = SEED_LANGUAGES[{called!r}]"
            for called in compiler.examples)),
        f"src/{name}/render.py": _RENDER.format(**said, all=", ".join(["block", "parse", *also.values()])),
        f"src/{name}/cli.py": _CLI.format(**said),
        f"tests/test_{name}.py": _TEST.format(**said),
        **{f"examples/{called}.{compiler.kind}": "\n".join(given) + "\n" for called, given in compiler.examples.items()},
    }
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    making = Path(tempfile.mkdtemp(prefix=f".{name}.", dir=out_dir))
    try:
        for where, text in files.items():
            (making / where).parent.mkdir(parents=True, exist_ok=True)
            (making / where).write_text(text, encoding="utf-8")
        making.chmod(0o755)
        making.rename(target)
    except BaseException:
        shutil.rmtree(making, ignore_errors=True)
        raise
    return target


# ── a made compiler beside what is installed ─────────────────────────────────────────────────────────────────────
def _plain(package: str) -> str:
    return re.sub(r"[-_.]+", "-", package).lower()


def _stands_on(package: str) -> set[str]:
    """The packages one needs, and those they need, itself among them, as this environment has them."""
    found: set[str] = set()
    ask = [package]
    while ask:
        one = _plain(ask.pop())
        if one in found:
            continue
        found.add(one)
        try:
            needs = metadata.requires(one) or []
        except metadata.PackageNotFoundError:
            continue
        ask += [re.match(r"[\w.-]+", need)[0] for need in needs if "extra ==" not in need]
    return found


def _is_of(package: metadata.Distribution, folder: Path) -> bool:
    """Whether a package was installed from this very folder."""
    said = json.loads(package.read_text("direct_url.json") or "{}").get("url", "")
    return said.startswith("file:") and Path(url2pathname(urlparse(said).path)).resolve() == folder


def installed_as(name: str, folder: str | Path) -> tuple[list[str], bool]:
    """What has a made compiler's name in this environment already, each told by what it is: a module, a package, a
    command; and whether the made one stands on it itself, so that no environment can hold the two. The made one, if it
    was installed from `folder`, is none of them."""
    invalidate_caches()
    folder = Path(folder).resolve()
    told: list[str] = []
    try:
        own = metadata.distribution(name)
    except metadata.PackageNotFoundError:
        own = None
    itself = own is not None and _is_of(own, folder)
    holders = [p for p in dict.fromkeys(metadata.packages_distributions().get(name, [])) if not _is_of(metadata.distribution(p), folder)]
    module = find_spec(name)
    if module and module.origin and not Path(module.origin).resolve().is_relative_to(folder):
        of = " and ".join(f"{p} {metadata.version(p)}" for p in holders)
        told.append(f"the module {name}{' of ' + of if of else ''} ({module.origin})")
    if own and not itself and _plain(name) not in map(_plain, holders):
        told.append(f"the package {name} {own.version}")
    command = shutil.which(name)
    if command and (told or not itself):
        told.append(f"the command {command}")
    needed = _stands_on("chaincompiler")
    return told, bool(told) and any(_plain(p) in needed for p in (*holders, *([name] if own and not itself else [])))


__all__ = ["ChainCompiler", "installed_as", "make_package", "read_spec", "toml_text", "toml_value"]
