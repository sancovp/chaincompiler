"""answer.py — what the self-interpreter takes and what it gives back (DESIGN.md §14): a text of plain lines, read; an answer, whose text an
agent reads and whose fields a program reads; and a thing that can be made, told with its steps.

Every compiler that wants to be reached through the self-interpreter tells its things with these, a package above ChainCompiler too. Nothing
here runs anything, and nothing is kept between two calls."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re
from typing import Callable

FORM = 1                        # of the list, `data/si.json`
NO = "❌"                       # what was not done begins with it, so that a shell never takes it for done
_KEY = re.compile(r"([^\W_][\w '/-]*?)\s*:\s*(.*)")
_OPENS = ("[", "|", "{")        # a line that begins so is a chain's


@dataclass
class Said:
    """A text of plain lines, read: `name: value`, and chains on lines of their own. A line that is neither goes on with the one before."""
    fields: dict[str, str] = field(default_factory=dict)
    chains: list[str] = field(default_factory=list)
    twice: list[str] = field(default_factory=list)
    stray: list[str] = field(default_factory=list)
    written: dict[str, str] = field(default_factory=dict)          # each name as it stands there

    @classmethod
    def of(cls, text: str, *heads: str) -> "Said":
        """`heads` are names of steps, which somebody may write before what the step asks for, `chain: [LookAtIt] ⇒ |SayIt|`, or on a line of
        their own above it: they say nothing themselves, and what stands after one is read as if it stood alone."""
        said, last = cls(), None
        head = re.compile(rf"(?:{'|'.join(heads)})\s*:\s*", re.I) if heads else None
        for line in (re.sub(r"^[-*] ", "", line.strip()).strip() for line in text.splitlines()):          # a list's dash says nothing
            if not line:
                last = None
                continue
            if head and (found := head.match(line)):
                line, last = line[found.end():], None
                if not line:
                    continue
            key = _KEY.fullmatch(line)
            if line.startswith(_OPENS):
                said.chains.append(line)
                last = None
            elif key:
                last = " ".join(key[1].lower().split())
                if last in said.fields:
                    said.twice.append(key[1])
                said.fields[last] = key[2].strip()
                said.written[last] = key[1]
            elif last:
                said.fields[last] = f"{said.fields[last]} {line}".strip()
            else:
                said.stray.append(line)
        return said

    def get(self, name: str) -> str:
        return self.fields.get(name.lower(), "")

    def wrong(self) -> list["Fault"]:
        """What no thing's text may hold."""
        return ([Fault(f"`{key}:` stands there twice", "keep one of the two") for key in self.twice]
                + [Fault(f"{line!r} is neither `name: ...` nor a chain", "write what it is before it, with a colon") for line in self.stray])

    def not_known(self, known: set[str]) -> list["Fault"]:
        return [Fault(f"`{self.written.get(key, key)}:` means nothing here", f"there are {', '.join(f'`{k}:`' for k in sorted(known))}") for key in self.fields if key not in known]


@dataclass(frozen=True)
class Fault:
    """One thing that is wrong: what, and how it is mended."""
    is_: str
    mend: str = ""

    def __str__(self) -> str:
        return self.is_ + (f"; {self.mend}" if self.mend else "")


class Unfinished(Exception):
    """A text that is right as far as it goes. `step` names the step that is still to be written."""

    def __init__(self, step: str):
        super().__init__(step)
        self.step = step


class Refused(ValueError):
    """A text that is wrong, with every fault at once."""

    def __init__(self, *faults: Fault | str):
        self.faults = [f if isinstance(f, Fault) else Fault(str(f)) for f in faults]
        super().__init__("; ".join(map(str, self.faults)))


def page_of(folder: Path):
    """The page a folder holds, as SkillTree reads one, for a look at a thing where it lies."""
    from skilltree import Skill
    return Skill.read(folder, errors="replace")


@dataclass
class Answer:
    """What a call gives back: its text is what an agent reads."""
    said: str
    ok: bool = True
    what: str = ""
    step: str = ""                                       # the step that is next
    wrong: list[Fault] = field(default_factory=list)
    wrote: list[Path] = field(default_factory=list)

    def __str__(self) -> str:
        return self.said if self.ok or self.said.startswith(NO) else f"{NO} {self.said}"


@dataclass(frozen=True)
class Thing:
    """A thing that can be made. `write` takes its text, the folder it goes in and the folder the caller works in, and gives back the skill's
    folders it wrote; it raises `Unfinished` where the text stops short of a step, and `Refused` or `ValueError` where it is wrong: what is there is looked at
    before what is missing is named, since "right so far" is said of it. It is
    always tried in a folder that is gone afterwards before it writes where it was told to. `again` looks at a page it may have made: None
    where it is none of its own, else what is wrong."""
    name: str
    group: str
    says: str                                            # one line on what it is
    when: str                                            # when one wants it, a sentence that begins with WHEN
    steps: tuple[tuple[str, str], ...]                   # each its name and its text, an example in it
    whole: str                                           # a whole text that passes
    write: Callable[[str, Path, Path], list[Path]]
    again: Callable[[Path], "list[Fault] | None"] = lambda folder: None
    package: str = ""
    skills: tuple[tuple[str, str, str], ...] = ()        # name, plugin, use or recovery
    starts_a_model: bool | None = False
    over: str = ""
    next: str = ""                                       # where it can go once it is made; `{name}` is what it was called
    make_at: str = ""                                    # of a package that is not ChainCompiler's core: `module:function` of `write`
    check_at: str = ""                                   # and of `again`
    file: str = "SKILL.md"                               # the file by which its folder is known, which a look for it goes by

    @property
    def called(self) -> str:
        return self.name.replace("_", " ")

    def first(self) -> str:
        """What one reads on coming to it: when one wants it, what it is, the first step."""
        steps = len(self.steps)
        rest = [f"`{name}`" for name, _ in self.steps[1:]]
        then = f"After it: {', then '.join(rest)}. " if rest else ""
        return (f"{self.when}\n{self.says}\n\nStep 1 of {steps}, `{self.steps[0][0]}`: {self.steps[0][1]}\n\n"
                f"{then}Send what you have with `make`: it says what is wrong, or what is still missing. Say `into` which folder at once: it is written there as soon as it is right and whole, and not before.")

    def row(self) -> dict:
        """Its entry in the list."""
        return {"name": self.name, "group": self.group, "says": self.says, "first": self.first(),
                "steps": [{"name": name, "text": text} for name, text in self.steps], "whole": self.whole, "package": self.package,
                "skills": [{"name": name, "plugin": plugin, "for": what} for name, plugin, what in self.skills],
                "starts_a_model": self.starts_a_model, "over": self.over, "next": self.next,
                **({"make": self.make_at} if self.make_at else {}), **({"check": self.check_at} if self.check_at else {}),
                **({"file": self.file} if self.file != "SKILL.md" else {})}


def listed(of: str, release: str, groups: list[dict], things: list[Thing], functions: dict | None = None) -> dict:
    """A list as it is written into a package's `data/si.json`. Refused where two things would be reached by one name, and where a text holds
    a markdown link, which a shell cuts to its words."""
    names = [t.name for t in things]
    twice = {n for n in names if names.count(n) > 1 or n.startswith(f"{of}_") and n.removeprefix(f"{of}_") in names}
    if twice:
        raise ValueError(f"two things would be reached by one name: {', '.join(sorted(twice))}")
    linked = [t.name for t in things if any(re.search(r"\]\([^)]*\)", said) for said in (t.first(), *(text for _, text in t.steps)))]
    if linked:
        raise ValueError(f"a text of {', '.join(linked)} holds a markdown link, which a shell cuts to its words")
    return {"form": FORM, "of": of, "release": release, **({"functions": functions} if functions else {}), "groups": groups, "things": [t.row() for t in things]}


__all__ = ["FORM", "NO", "Answer", "Fault", "Refused", "Said", "Thing", "Unfinished", "listed", "page_of"]
