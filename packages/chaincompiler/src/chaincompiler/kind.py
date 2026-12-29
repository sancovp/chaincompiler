"""kind.py — a kind of thing told in a file, and a thing of that kind made from its lines (DESIGN.md §5, MAKE A THING OF ANY KIND).

A chain compiler reads one row of steps. A `Kind` reads a thing made of parts that have parts of their own: each part is a
line, and what stands indented under a line is that part's. How a line is written is told by the text it would be written
with, so one notation says both ways: `"{name}: {crafts:, then }"` reads `Flat tyre: find the hole, then patch the tube` and writes it.
What a kind is stands in the file alone; nothing here names one.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import keyword
from pathlib import Path
import re
import tempfile

from .compiler import _order, read_spec, toml_text
from .skillpack import acts, slugify, write_skill
from .template import Template, _read

KIND = ("title", "about", "parts", "writes", "refuses", "order", "examples", "held")          # the keys of `[kind]`
FILE = ("name", "this", "kind", "like")                                                        # the keys of the file
VALUES = ("name", "title", "about", "text")                              # what a text may name besides the thing's own parts
MADE_FROM = """{page}

## What it was made from

This is for whoever changes it or makes another; it is not for the person this page serves. Save the lines below as a file,
write your own under `this`, give it a `name` of its own, and run `chaincompiler build <the file>`.

{fence}toml
{file}{fence}"""


def _cannot(order: str) -> str | None:
    """Why an order cannot be taken: one that takes two parts by turns, `(title step+)+`, since a thing gives each part's own together
    and which step came under which title would be lost; and a repeated group that repeats inside, which may be tried for ever."""
    while True:
        group = re.search(r"\(([^()]*)\)\s*([+*?]?)", order)
        if not group:
            return None
        if group[2] in ("+", "*") and len(set(re.findall(r"[A-Za-z_]\w*", group[1]))) > 1:
            return ("takes two parts by turns, and which belongs to which would be lost: tell the one as a part of the other, and "
                    "write it indented under it")
        if group[2] in ("+", "*") and re.search(r"[+*?]", group[1]):
            return "repeats a group that repeats inside: once is enough"
        order = f"{order[:group.start()]} {group[1]} {order[group.end():]}"


class _Any(dict):
    """The names of a line's blanks, which nobody told beforehand: any will do, and each is words."""
    def __contains__(self, name) -> bool:
        return True

    def __missing__(self, name):
        return None


def _where(path: Path, this: str) -> int:
    """The number, less one, of the line of a file on which `this` begins; 0 where the file writes it otherwise than it reads."""
    lines, own = path.read_text(encoding="utf-8-sig").splitlines(), this.splitlines()
    for at, line in enumerate(lines):
        opened = re.match(r"\s*\"?this\"?\s*=\s*(?:\"\"\"|\'\'\'|[\"\'])(.*)", line)
        for begins in (at, at + 1) if opened else ():
            stands = [opened[1] if begins == at else lines[begins] if begins < len(lines) else "", *lines[begins + 1:]]
            if len(stands) >= len(own) > 0 and all(a == b for a, b in zip(stands, own[:-1])) and stands[len(own) - 1].startswith(own[-1]):
                return begins
    return 0


def _said(wrong: list[str]) -> ValueError:
    return ValueError("\n  ".join(["nothing was made:", *wrong]))


@dataclass
class Line:
    """How one line is written: read by the pattern its text makes, and written by the same text."""
    text: str
    blanks: dict[str, str | None] = field(default_factory=dict)          # each blank, and what joins it where it is a list

    def __post_init__(self) -> None:
        if not isinstance(self.text, str) or not self.text.strip() or "\n" in self.text or self.text != self.text.strip():
            raise ValueError(f"a line is written as one line of text, not {self.text!r}")
        pieces, _ = _read(self.text, 0, _Any(), False)
        self._pattern = re.compile(self._of(pieces, False))
        if not self.blanks:
            raise ValueError(f"the line {self.text!r} has no blank, `{{name}}`, for what is said in it")
        self._template = Template(self.text, dict.fromkeys(self.blanks))

    def _of(self, pieces: list, may_miss: bool) -> str:
        out, open_before = [], False
        for piece in pieces:
            if isinstance(piece, str):
                out.append(re.escape(piece))
                open_before = open_before and not piece
                continue
            name, does, own = piece
            if does == "*":
                raise ValueError(f"`{{{name}*…}}` cannot be read back from a line: a list is written `{{{name}:, }}`, by what joins it")
            if does == "?":
                if name not in self._names(own):
                    raise ValueError(f"the piece `{{{name}? … }}` has to hold `{{{name}}}` itself")
                out.append(f"(?:{self._of(own, True)})?")
                continue
            if name in self.blanks:
                raise ValueError(f"the line {self.text!r} has two blanks called {name!r}")
            if open_before:
                raise ValueError(f"nothing stands before the blank {name!r} in {self.text!r} to tell it from the one it follows")
            joined = "".join(p for p in own if isinstance(p, str)) if does == ":" else None
            if does == ":" and (len(own) != 1 or not joined.strip()):
                raise ValueError(f"what joins the list {name!r} is written as words or a mark after the colon")
            self.blanks[name] = joined
            out.append(f"(?P<{name}>.+?)")
            open_before = True
        return "".join(out)

    def _names(self, pieces: list) -> set[str]:
        return {n for p in pieces if not isinstance(p, str) for n in {p[0], *self._names(p[2])}}

    def read(self, line: str) -> dict | None:
        """What a line says, by its blanks; None for one that is not written so."""
        found = self._pattern.fullmatch(line)
        if not found:
            return None
        said: dict = {}
        for name, joined in self.blanks.items():
            words = found[name]
            if words is None:
                said[name] = [] if joined is not None else None
            elif joined is None:
                said[name] = words.strip()
            else:
                said[name] = [w.strip() for w in f" {words} ".split(joined)]      # a list left open at its end is no list
            if said[name] == "" or isinstance(said[name], list) and not all(said[name]):
                return None
        return said

    def write(self, said: dict) -> str:
        return self._template.write(**{name: said[name] for name in self.blanks})


@dataclass
class Shape:
    """What a thing, or a part of one, is made of: its own line, the parts it holds, and the order they come in."""
    called: str
    line: Line | None
    parts: dict[str, "Shape"]
    order: str = ""

    @classmethod
    def of(cls, called: str, told, wrong: list[str], top: bool = False) -> "Shape":
        """The shape a table tells; what is wrong with it goes into `wrong`."""
        told = {"line": told} if isinstance(told, str) else told
        if not isinstance(told, dict) or set(told) - {"line", "parts", "order"} or not top and "line" not in told:
            wrong.append(f"the part {called!r} is told by how its line is written, or by a table of `line`, `parts` and `order`")
            return cls(called, None, {})
        line, parts, order = None, told.get("parts", {}), told.get("order", "")
        if not top:
            try:
                line = Line(told["line"])
            except ValueError as exc:
                wrong.append(f"the part {called!r}: {exc}")
        if not isinstance(parts, dict) or top and not parts:
            wrong.append("`kind.parts` names no part" if top else f"the parts of {called!r} are no table")
            parts = {}
        for name in [*parts, *(line.blanks if line else ())]:
            if not name.isidentifier() or keyword.iskeyword(name) or name in ("it", "n") or top and name in VALUES:
                wrong.append(f"nothing can be called {name!r} here: one word, and none of the names a text has already")
        for name in set(parts) & set(line.blanks if line else ()):
            wrong.append(f"in {called!r} both a blank and a part are called {name!r}")
        shape = cls(called, line, {name: cls.of(name, own, wrong) for name, own in parts.items()}, order)
        try:
            shape._takes = _order(order, parts) if order else None
            why = _cannot(order) if order else None
            if why:
                raise ValueError(f"the order `{order}` {why}")
        except (ValueError, TypeError) as exc:
            wrong.append(str(exc))
        return shape

    def names(self) -> dict:
        """What a text may name inside this, as `Template` takes it."""
        return {**dict.fromkeys(self.line.blanks if self.line else ()), **{name: own.names() for name, own in self.parts.items()}}

    def blank(self, path: list[str]) -> bool:
        """Whether a path, `repair.crafts`, leads to a blank."""
        if len(path) == 1:
            return bool(self.line and path[0] in self.line.blanks)
        return path[0] in self.parts and self.parts[path[0]].blank(path[1:])

    def _which(self, words: str) -> tuple[str | None, dict | None]:
        """The part a line is, the first that is written so, and what it says."""
        for name, shape in self.parts.items():
            said = shape.line.read(words) if shape.line else None
            if said is not None:
                return name, said
        return None, None

    def read(self, lines: list[tuple[str, int, str]], wrong: list[str]) -> dict:
        """The parts in `lines`, each (where it stands, how far in, its words), by their names."""
        found: dict[str, list] = {name: [] for name in self.parts}
        took, at = [], 0
        while at < len(lines):
            number, deep, words = lines[at]
            end = at + 1
            while end < len(lines) and lines[end][1] > deep:
                end += 1
            below, at = lines[at + 1:end], end
            if deep != lines[0][1]:
                wrong.append(f"{number}, {words!r}, stands further out than the first line beside it and further in than the one above them")
                continue
            name, said = self._which(words)
            if name is None:
                ways = " or ".join(f"`{s.line.text}`" for s in self.parts.values() if s.line)
                wrong.append(f"{number}, {words!r}, is not written as {ways}")
                continue
            shape = self.parts[name]
            if self._which(shape.line.write(said)) != (name, said):
                wrong.append(f"{number}, {words!r}, can be read in two ways: two blanks or two parts are written too much alike")
                continue
            if below and not shape.parts:
                wrong.append(f"{below[0][0]}, {below[0][2]!r}, stands under a {name}, which holds nothing of its own")
                continue
            found[name].append({**said, **shape.read(below, wrong)})
            took.append(name)
        if self._takes and not wrong and not self._takes.fullmatch("".join(f"{name};" for name in took)):
            wrong.append(f"the {self.called} goes {', '.join(took) or 'with nothing in it'}, and its order is `{self.order}`")
        return found


@dataclass
class Kind:
    """A kind of thing. Raises `ValueError` naming everything wrong with what tells it, at once."""
    title: str
    about: str
    parts: dict
    writes: dict[str, str]
    refuses: list[str]
    order: str = ""
    examples: list[str] = field(default_factory=list)
    held: list[str] = field(default_factory=list)          # the blanks that name a skill the agent it is given to must hold

    @classmethod
    def of(cls, told) -> "Kind":
        if not isinstance(told, dict):
            raise _said(["`[kind]` is no table"])
        wrong = [f"`kind.{key}` is not given" for key in KIND[:5] if key not in told]
        wrong += [f"`kind.{key}` means nothing; there are {', '.join(KIND)}" for key in told if key not in KIND]
        if wrong:
            raise _said(wrong)
        return cls(**told)

    def __post_init__(self) -> None:
        wrong: list[str] = []
        if not isinstance(self.title, str) or not re.fullmatch(r"\w[\w -]*", self.title):
            wrong.append(f"`kind.title` is {self.title!r}: what one such thing is called, in words")
        if not isinstance(self.about, str) or not self.about.strip():
            wrong.append("`kind.about` says nothing")
        for key in ("refuses", "examples", "held"):
            if not isinstance(getattr(self, key), list) or not all(isinstance(t, str) for t in getattr(self, key)):
                wrong.append(f"`kind.{key}` is no list of texts")
        if not self.refuses:
            wrong.append("`kind.refuses` names nothing that is no such thing, so nothing would show that any is refused")
        self.shape = Shape.of(str(self.title), {"parts": self.parts, "order": self.order}, wrong, top=True)
        for path in self.held if not wrong else ():
            if not self.shape.blank(path.split(".")):
                wrong.append(f"`kind.held` names {path!r}, which leads to no blank; one is told as `part.blank`")
        if not isinstance(self.writes, dict) or set(self.writes) != {"description", "page"}:
            wrong.append("`kind.writes` holds two texts, `description` and `page`")
        elif not wrong:
            known = {**dict.fromkeys(VALUES), **self.shape.names()}
            self._texts = {}
            for what, text in self.writes.items():
                try:
                    self._texts[what] = Template(text, known)
                except (ValueError, TypeError) as exc:
                    wrong.append(f"`kind.writes.{what}`: {exc}")
        if wrong:
            raise _said(wrong)

    def read(self, text: str, first: int = 0) -> dict:
        """A thing of this kind, taken apart: its parts by their names. `ValueError` naming each line that does not fit, by its number
        in the file where `first` says on which it begins there, else by its number in `this`."""
        lines = [(f"line {n + first}" if first else f"line {n} of `this`", len(line) - len(line.lstrip()), line.strip()) for n, line in enumerate(text.expandtabs(4).splitlines(), 1)
                 if line.strip()]
        wrong: list[str] = [] if lines else [f"there is no {self.title} in it: it holds no line"]
        for n, why in acts(text):
            wrong.append(f"line {n + first}{'' if first else ' of `this`'}, {why}")
        found = self.shape.read(lines, wrong) if lines and not wrong else {}
        if wrong:
            raise ValueError("\n  ".join([f"this is no {self.title}:", *wrong]))
        return found

    def trial(self) -> list[str]:
        """What the kind does otherwise than its file says it must, each in a line."""
        wrong = []
        for text in self.examples:
            try:
                self.read(text)
            except ValueError as exc:
                wrong.append(f"it does not take its own example {text!r}: {exc}")
        for text in self.refuses:
            try:
                self.read(text)
            except ValueError:
                continue
            wrong.append(f"it takes {text!r}, which its file says is no {self.title}")
        return wrong

    def named(self, found: dict) -> list[str]:
        """What the blanks of `held` say, each once, in order."""
        out: list[str] = []
        for path in self.held:
            at = [found]
            for step in path.split("."):
                at = [own for one in at for own in (one[step] if isinstance(one[step], list) else [one[step]]) if own]
            out += at
        return list(dict.fromkeys(out))

    def write(self, what: str, name: str, text: str, found: dict) -> str:
        return self._texts[what].write(**{**found, "name": name, "title": self.title, "about": self.about, "text": text.strip()})


@dataclass
class Thing:
    """One thing of a kind, read from its file, tried, and not yet written."""
    name: str
    kind: Kind
    found: dict
    told: dict

    @classmethod
    def load(cls, path: str | Path) -> "Thing":
        """The thing a file tells: a TOML file, or the page of one made before. `kind` tells what such a thing is, or `like` names
        the file or the page of a thing of the same kind. `ValueError` for a file that tells none, and for a kind that fails its trial."""
        path = Path(path)
        spec = read_spec(path)
        wrong = [f"{key!r} means nothing in this file; there are {', '.join(FILE)}" for key in spec if key not in FILE]
        wrong += [f"`{key}` is not given, or is no text" for key in ("name", "this") if not isinstance(spec.get(key), str)]
        if ("kind" in spec) == ("like" in spec):
            wrong.append("a file has `[kind]`, which tells what the thing is, or `like`, which names the file of another; one of the two")
        if isinstance(spec.get("name"), str) and not re.search(r"[A-Za-z0-9]", spec["name"]):
            wrong.append(f"`name` is {spec['name']!r}: a letter or a digit at least")
        if wrong:
            raise _said(wrong)
        told = spec.get("kind")
        if told is None:
            other = path.parent / str(spec["like"])
            if not other.is_file():
                raise _said([f"`like` names {spec['like']!r}, and there is no such file beside this one"])
            told = read_spec(other).get("kind")
            if told is None:
                raise _said([f"`like` names {spec['like']!r}, which does not tell a kind itself"])
        kind = Kind.of(told)
        wrong = kind.trial()
        if wrong:
            raise _said(wrong)
        found = kind.read(spec["this"], _where(path, spec["this"]))
        return cls(slugify(spec["name"]), kind, found, {"name": spec["name"], "this": spec["this"], "kind": told})

    @staticmethod
    def made(page: Path) -> str | None:
        """The title of the kind a page was made as here, or None for a page nothing here made."""
        try:
            told = read_spec(page)
        except (OSError, ValueError):
            return None
        return told["kind"].get("title") if set(told) == {"name", "this", "kind"} and isinstance(told["kind"], dict) else None

    def page(self) -> tuple[str, str]:
        """Its description and its page. The page ends with the file it was made from, whole, so that it goes wherever a skill
        goes and another can be made from it alone."""
        file = toml_text(self.told)
        fence = "`" * max([3, *(len(run) + 1 for run in re.findall(r"`+", file))])
        body = self.kind.write("page", self.told["name"], self.told["this"], self.found).strip()
        return (" ".join(self.kind.write("description", self.told["name"], self.told["this"], self.found).split()),
                MADE_FROM.format(page=body, fence=fence, file=file))

    def make(self, out_dir: str | Path) -> Path:
        """Write its skill, `<out_dir>/<name>/SKILL.md`, over nothing but what this wrote; return its path. One that Claude Code
        would not load is refused before."""
        from skilltree import Skill
        description, body = self.page()
        extra = {"kind": slugify(self.kind.title)}
        with tempfile.TemporaryDirectory() as aside:
            tried = write_skill(self.name, description, body, out_dir=aside, extra=extra)
            problems = [str(p) for p in Skill.read(tried.parent).problems()]
        if problems:
            raise _said([f"the page would not load: {'; '.join(problems)}"])
        return write_skill(self.name, description, body, out_dir=out_dir, extra=extra)


__all__ = ["Kind", "Line", "Shape", "Thing"]
