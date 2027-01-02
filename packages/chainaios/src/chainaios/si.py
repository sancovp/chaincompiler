"""si.py — the self-interpreter: the one way an agent uses every compiler (DESIGN.md §14).

    how(what="", step="", where=".")               how a thing is made: one step, with an example
    make(what, text="", into="", where=".")        the text checked, and what comes next; with `into`, the thing made
    check(folder)                                  each thing that lies there: right, or what is wrong

Each gives a text back, prints nothing, never ends the program and keeps nothing between two calls. What was not done begins with ❌. The same
three as objects are `answers.how`, `answers.make` and `answers.check`.

What can be made stands in one list, `data/si.json`, read here as anybody else reads it. A package above adds its own: an entry of the
entry-point group `chaincompiler.si` whose value names a top-level package that holds a `data/si.json` of the same form. It is found without
importing the package; what makes and checks its things is imported when it is asked for."""
from __future__ import annotations

import contextlib
from dataclasses import dataclass, field
import difflib
import importlib
from importlib.metadata import entry_points
from importlib.util import find_spec
import io
import json
from pathlib import Path
import re
import tempfile
from types import SimpleNamespace
from typing import Callable

from chaincompiler.answer import FORM, Answer, Fault, Refused, Said, Thing, Unfinished, listed

GROUP = "chaincompiler.si"
FILE = "data/si.json"
_ROW = {"name": str, "group": str, "says": str, "first": str, "steps": list, "whole": str}


@dataclass
class Entry:
    """One thing of a list: whose it is, its row there, and how it is run."""
    of: str
    row: dict
    thing: Thing | None = None                            # one that is no row of a file: a compiler somebody made

    @property
    def name(self) -> str:
        return self.row["name"]

    @property
    def whole_name(self) -> str:
        return f"{self.of}:{self.name}"

    @property
    def file(self) -> str:
        """The file by which its folder is known."""
        return self.row.get("file") or "SKILL.md"

    def _own(self, what: str) -> Callable | None:
        if self.thing is not None:
            return {"make": self.thing.write, "check": self.thing.again}[what]
        if self.of == "chaincompiler":
            from .things import THINGS
            thing = next(t for t in THINGS if t.name == self.name)
            return {"make": thing.write, "check": thing.again}[what]
        where = self.row.get(what)
        if not where:
            return None
        module, _, function = where.partition(":")
        return getattr(importlib.import_module(module), function)

    def write(self, text: str, into: Path, where: Path) -> list[Path]:
        run = self._own("make")
        if run is None:
            raise Refused(Fault(f"{self.whole_name} says how it is made and names nothing that makes it", "tell whoever wrote its list"))
        return run(text, into, where)

    def again(self, folder: Path) -> list[Fault] | None:
        run = self._own("check")
        return run(folder) if run else None


@dataclass
class Lists:
    """Every list that is here, as one: each thing by the name one says, and by its whole name."""
    by_name: dict[str, Entry] = field(default_factory=dict)
    groups: list[dict] = field(default_factory=list)
    left_out: list[str] = field(default_factory=list)

    def take(self, of: str, told: dict) -> None:
        """Take a list in. The first of a name stands; one that lies over another says so, and takes its name."""
        self.groups += [g for g in told.get("groups", []) if g["name"] not in {h["name"] for h in self.groups}]
        over = {}
        for row in told["things"]:
            entry, lies_over = Entry(of, row), row.get("over") or ""
            if entry.whole_name in self.by_name:
                self.left_out.append(f"{entry.whole_name} stands there twice, and the second is left out")
                continue
            self.by_name[entry.whole_name] = entry
            if not lies_over:
                if entry.name in self.by_name:
                    self.left_out.append(f"{entry.whole_name} is reached by its whole name alone: `{entry.name}` is {self.by_name[entry.name].whole_name}")
                else:
                    self.by_name[entry.name] = entry
            elif lies_over not in self.by_name:
                self.left_out.append(f"{entry.whole_name} is reached by its whole name alone: it lies over {lies_over}, and there is no such thing here")
            else:
                over[lies_over.split(":", 1)[-1]] = entry
        for name, entry in over.items():
            stands = self.by_name[name]
            if stands.row.get("over"):
                self.left_out.append(f"{entry.whole_name} is reached by its whole name alone: {stands.whole_name} lies over `{name}` already")
            else:
                self.by_name[name] = entry

    def names(self) -> dict[str, Entry]:
        """Each thing by the shortest name that reaches it."""
        short = {name: e for name, e in self.by_name.items() if ":" not in name}
        reached = {e.whole_name for e in short.values()}
        return {**short, **{name: e for name, e in self.by_name.items() if ":" in name and name not in reached}}


def _said_well(told) -> str | None:
    """Why a list cannot be read, or None."""
    if not isinstance(told, dict) or told.get("form") != FORM or not isinstance(told.get("of"), str) or not isinstance(told.get("things"), list):
        return f"it is no list of form {FORM}, with `of` and `things`"
    for row in told["things"]:
        if not isinstance(row, dict) or any(not isinstance(row.get(k), kind) for k, kind in _ROW.items()) or not re.fullmatch(r"[a-z][a-z0-9_]*", row["name"]):
            return f"the thing {row.get('name') if isinstance(row, dict) else row!r} lacks one of {', '.join(_ROW)}, or its name is not small letters, digits and `_`"
        if not row["steps"] or any(not isinstance(s, dict) or not {"name", "text"} <= s.keys() for s in row["steps"]):
            return f"the thing {row['name']!r} has no steps, each with a `name` and a `text`"
    return None


def lists() -> Lists:
    """What can be made with what is installed here: ChainCompiler's own list first, then the others by their entries' names."""
    out = Lists()
    ours = json.loads((Path(__file__).parent / FILE).read_text(encoding="utf-8"))
    out.take(ours["of"], ours)
    taken, seen = {ours["of"]}, {__package__}            # our own stands in the group for a shell that reads it
    for entry in sorted(entry_points(group=GROUP), key=lambda e: e.name):
        package = entry.value.split(":", 1)[0]
        if package in seen:
            continue
        seen.add(package)
        try:
            if "." in package:
                raise ValueError("a list is named by a top-level package")
            spec = find_spec(package)
            told = json.loads((Path(spec.origin).parent / FILE).read_text(encoding="utf-8"))
            why = _said_well(told) or (f"a list of {told['of']} is here already" if told["of"] in taken else None)
            if why:
                raise ValueError(why)
        except (OSError, ValueError, AttributeError, TypeError, ImportError) as exc:
            out.left_out.append(f"the list of {package} ({entry.name}) is left out: {exc}")
            continue
        taken.add(told["of"])
        out.take(told["of"], told)
    return out


def _made_compilers(where: Path) -> list[Entry]:
    """The compilers somebody made that lie where the caller works: in it, or one folder further in; in an agent's folder, anywhere."""
    from skilltree import Skill
    from chaincompiler.command import compile_one
    from chaincompiler.compiler import ChainCompiler
    from chaincompiler import slugify
    from .aios import Folder
    if (where / "gba.json").is_file():
        pages = Folder(where).files_named("SKILL.md")
    else:
        pages = [*where.glob("SKILL.md"), *where.glob("[!.]*/SKILL.md"), *where.glob("[!.]*/[!.]*/SKILL.md")]
    out = []
    for page in sorted(pages):
        if Skill.read(page.parent, errors="replace").get("kind") != "compiler":
            continue
        try:
            made = ChainCompiler.load(page)
        except (ValueError, OSError):
            continue
        example = next(iter(made.examples.values()))[0]

        def write(text: str, into: Path, _: Path, made=made) -> list[Path]:
            said = Said.of(text, "chain")
            wrong = [*said.wrong(), *said.not_known({"name", "when"})]
            if wrong:
                raise Refused(*wrong)
            if not said.chains:
                raise Unfinished("chain")
            if len(said.chains) > 1:
                raise Refused(Fault(f"{len(said.chains)} chains stand there", "one is made at a time, on one line"))
            if not said.get("name"):
                with tempfile.TemporaryDirectory() as tmp:            # the chain is looked at before its name is asked for
                    compile_one(made, "one", said.chains[0], Path(tmp))
                raise Unfinished("name")
            return [compile_one(made, said.get("name"), said.chains[0], into, said.get("when") or None).parent]

        def again(folder: Path, made=made) -> list[Fault] | None:
            read = Skill.read(folder, errors="replace")
            return [Fault(str(p)) for p in read.problems()] if read.get("kind") == slugify(made.title) else None

        thing = Thing(made.name, "kinds", " ".join(made.about.split()), f"Take this WHEN {made.one} is wanted. Its compiler lies in {page.parent}.",
                      (("chain", f"Write the chain on one line. Its parts: {', '.join(f'{p} `{w}`' if isinstance(w, str) else p for p, w in made.parts.items())}"
                                 + (f", in the order `{made.order}`" if made.order else "") + f". For example:\n    {example}"),
                       ("name", "`name:` what it is called. `when:` when somebody wants it; without it the compiler writes its own line.")),
                      f"name: one\n{example}\n", write, again)
        out.append(Entry("here", thing.row(), thing))
    return out


def _all(where: Path) -> Lists:
    held = lists()
    for entry in _made_compilers(where):
        held.by_name.setdefault(entry.whole_name, entry)
        held.by_name.setdefault(entry.name, entry)
    return held


def _named(what: str) -> str:
    return re.sub(r"[\s.-]+", "_", what.strip().lower())


def _find(held: Lists, what: str, making: bool = False) -> Entry | Answer:
    entry = held.by_name.get(_named(what))
    if entry is not None:
        return entry
    near = difflib.get_close_matches(_named(what), held.names(), n=2)
    return Answer(f"There is nothing called {what!r}. " + (f"Is it {' or '.join(near)}? " if near else "") + f"There are: {', '.join(held.names())}."
                  + (" Say which of them it is to be; its own name goes into its text, `name:`." if making else ""), ok=False, what=what)


def _where(where: str) -> Path:
    at = Path(where or ".").expanduser().resolve()
    if not at.is_dir():
        raise Refused(Fault(f"`where` names {at}, and there is no such folder"))
    return at


# ── the three ──
def _how(what: str = "", step: str = "", where: str = ".") -> Answer:
    held = _all(_where(where))
    if not what.strip():
        lines = ["What can be made. Ask `how` with one of these names; it gives the first step."]
        names = held.names()
        for group in held.groups:
            rows = [(name, e) for name, e in names.items() if e.row["group"] == group["name"]]
            if rows:
                lines += ["", f"{group['name']}: {group['says']}", *(f"  {name}: {e.row['says']}" for name, e in rows)]
        rest = [(name, e) for name, e in names.items() if e.row["group"] not in {g["name"] for g in held.groups}]
        lines += (["", *(f"  {name}: {e.row['says']}" for name, e in rest)] if rest else [])
        lines += (["", *(f"Mind: {line}." for line in held.left_out)] if held.left_out else [])
        return Answer("\n".join(lines))
    entry = _find(held, what)
    if isinstance(entry, Answer):
        return entry
    steps = entry.row["steps"]
    if not step.strip():
        return Answer(entry.row["first"], what=entry.name, step=steps[0]["name"])
    found = next((s for s in steps if s["name"] == _named(step)), None)
    if found is None:
        return Answer(f"{entry.name} has no step {step!r}. Its steps: {', '.join(s['name'] for s in steps)}.", ok=False, what=entry.name)
    return Answer(_step(entry, found["name"]), what=entry.name, step=found["name"])


def _step(entry: Entry, name: str) -> str:
    steps = entry.row["steps"]
    n = next(i for i, s in enumerate(steps, 1) if s["name"] == name)
    return f"Step {n} of {len(steps)}, `{name}`: {steps[n - 1]['text']}"


_PLACE = re.compile(r"(under|why)\s*:\s*(.*)", re.I)


def _placed(text: str) -> tuple[str, dict[str, str]]:
    """A text without the two lines that say where in an agent it belongs, which stand before it or after it; and those two."""
    lines, said = text.strip("\n").split("\n"), {}
    for at in (0, -1):
        while lines and (not lines[at].strip() or (found := _PLACE.fullmatch(lines[at].strip()))):
            if lines[at].strip():
                said.setdefault(found[1].lower(), found[2].strip())
            lines.pop(at)
    return "\n".join(lines) + ("\n" if lines else ""), said


def _nothing_said(text: str) -> bool:
    return not text.strip()


def _files(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def _tried(entry: Entry, text: str, where: Path) -> dict[str, bytes]:
    """Make it in a folder that is gone afterwards: whatever is wrong with it, or still missing, is raised. Gives back what it wrote there."""
    from .things import ASIDE
    with tempfile.TemporaryDirectory(prefix=ASIDE) as tmp:
        aside = Path(tmp).resolve()
        for folder in entry.write(text, aside, where):
            wrong = entry.again(folder)
            if wrong:
                raise Refused(*wrong)
        return _files(aside)


def _whole(entry: Entry, text: str, target: Path, where: Path, tried: dict[str, bytes]) -> list[Path]:
    """Write it, all of it or nothing: where its maker breaks off, what it had written of these very files is taken back, and a file that stood
    there before is again what it was. Nothing else in the folder is looked at."""
    before = {rel: (target / rel).read_bytes() for rel in tried if (target / rel).is_file()}
    stood = {p for rel in tried for p in (target / rel).parents if p.is_dir()}
    try:
        return entry.write(text, target, where)
    except BaseException:
        for rel, own in tried.items():
            file = target / rel
            if rel in before:
                if not file.is_file() or file.read_bytes() != before[rel]:
                    file.write_bytes(before[rel])
            elif file.is_file() and file.read_bytes() == own:
                file.unlink()
                for folder in file.parents:
                    if folder in stood or any(folder.iterdir()):
                        break
                    folder.rmdir()
        raise


def _then(entry: Entry, wrote: list[Path]) -> str:
    """Where a made thing can go next, in the words of the list."""
    said = entry.row.get("next") or ""
    name = wrote[-1].name if wrote and wrote[-1].is_dir() else wrote[-1].stem if wrote else ""
    return "\n" + said.replace("{name}", re.sub(r"^\d+(\.\d+)*-", "", name)) if said else ""


def _into_agent(entry: Entry, text: str, agent: Path, where: Path, place: dict[str, str]) -> Answer:
    """Make it aside, and give it to the agent whose folder `agent` is: it stands in the agent's tree from then on."""
    from .aios import Folder
    from .gba import give_skill, load_gba
    from .order import NobodySaid
    from .things import ASIDE
    with tempfile.TemporaryDirectory(prefix=ASIDE) as tmp:
        made = entry.write(text, Path(tmp).resolve(), where)
        if entry.row["group"] == "agents" or not made or not all((folder / "SKILL.md").is_file() for folder in made):       # a tree holds skills
            raise Refused(Fault(f"{entry.name} is nothing an agent holds in its tree", "name another folder, beside it"))
        gba = load_gba(agent)
        under = place.get("under")
        try:
            given = give_skill(gba, *made, under=under or None, why=place.get("why") or None)
        except NobodySaid as exc:
            holds = "\n".join(f"  {name}: {line}" for name, line in exc.places.items())
            holds = f"It holds:\n{holds}" if holds else "Nothing was given to it yet."
            return Answer(f"Not made: nobody has said what it is a part of in {agent.name}. {holds}\nWrite two lines more, before the text or after it:\n"
                          f"    under: <one of these, or a name for a new branch; {exc.root} for a part of none>\n    why: <what makes it a part of that>", ok=False, what=entry.name)
    lies = {p.parent.name: p for p in Folder(agent).files_named("SKILL.md")}
    pages = [lies.get(f"{g['coord']}-{g['name']}", agent) for g in given]
    return Answer("\n".join([f"Made, checked and placed in {agent.name}:", *(f"  {p}" for p in pages)]), what=entry.name, wrote=pages)


def _make(what: str, text: str = "", into: str = "", where: str = ".") -> Answer:
    at = _where(where)
    held = _all(at)
    entry = _find(held, what, making=True)
    if isinstance(entry, Answer):
        return entry
    if _nothing_said(text):
        return Answer(entry.row["first"], what=entry.name, step=entry.row["steps"][0]["name"])
    text, place = _placed(text)
    target = (at / Path(into).expanduser()).resolve() if into.strip() else None
    agent = target is not None and (target / "gba.json").is_file()
    if place and not agent:
        raise Refused(Fault("`under:` and `why:` say where in an agent something belongs, and `into` names no agent's folder", "leave them out, or name the agent's folder"))
    try:
        tried = _tried(entry, text, at)
    except Unfinished as more:
        return Answer(f"Right so far. Nothing is written yet.\n{_step(entry, more.step)}\nSend it all together, what you had with it.", what=entry.name, step=more.step)
    if target is None:
        return Answer(f"It is right and whole. Nothing is written yet: send the same with `into`, the folder it is to lie in: `.` is {at}. What it makes lies there under its own name.", what=entry.name)
    if agent:
        return _into_agent(entry, text, target, at, place)
    wrote = _whole(entry, text, target, at, tried)
    wrong = {folder: found for folder in wrote if (found := entry.again(folder))}
    if wrong:
        return Answer("It was written, and it is not right where it lies:\n" + "\n".join(f"  {folder}: {'; '.join(map(str, f))}" for folder, f in wrong.items()),
                      ok=False, what=entry.name, wrong=[one for f in wrong.values() for one in f], wrote=wrote)
    shown = [next((folder / f for f in (entry.file, "SKILL.md") if (folder / f).is_file()), folder) for folder in wrote]
    return Answer("\n".join(["Made and checked:", *(f"  {p}" for p in shown)]) + _then(entry, wrote), what=entry.name, wrote=shown)


def _check(folder: str) -> Answer:
    from .aios import Folder
    top = Path(folder).expanduser().resolve()
    if not top.is_dir():
        raise Refused(Fault(f"there is no folder {top}"))
    held = _all(top)
    kinds = list({e.whole_name: e for e in held.by_name.values()}.values())
    names = {e.whole_name: name for name, e in held.names().items()}
    every = [p.parent for p in Folder(top).files_named("gba.json")]
    # one that was packed inside another goes without its sources, which lie beside an agent: it is a copy, and the one it was taken from is looked at
    copies = [a for a in every if any(other in a.parents for other in every) and not (a.parent / f".{a.name}.src").is_dir()]
    agents = [a for a in every if a not in copies]
    inside = [f for a in agents for f in (a, a.parent / f".{a.name}.src")]
    known_by = ["SKILL.md", *sorted({e.file for e in kinds if e.row["group"] != "agents"} - {"SKILL.md"})]
    places = [(a, "") for a in agents] + [(p.parent, file) for file in known_by for p in Folder(top).files_named(file) if not any(i == p.parent or i in p.parents for i in inside)]
    lines, wrong, right, bad, strange, silent = [], [], 0, 0, 0, 0
    for place, file in places:
        shown = "." if place == top else place.relative_to(top).as_posix()
        whose = [e for e in reversed(kinds) if (e.file == file if file else e.row["group"] == "agents") and (not file or e.row["group"] != "agents")]
        for entry in whose:                              # a higher level's own look comes before the one it lies over
            found = entry.again(place)
            if found is None:
                continue
            if found:
                bad += 1
                wrong += found
                lines.append(f"  {shown} ({names.get(entry.whole_name, entry.whole_name)}) is wrong:")
                lines += [f"    {fault}" for fault in found]
            else:
                right += 1
                lines.append(f"  {shown} ({names.get(entry.whole_name, entry.whole_name)}) is right")
            break
        else:
            strange += file == "SKILL.md"
            silent += file == "CLAUDE.md"
    packed = f"{len(copies)} {'copy of an agent' if len(copies) == 1 else 'copies of agents'}, packed inside another without {'its' if len(copies) == 1 else 'their'} sources, {'was' if len(copies) == 1 else 'were'} not looked at"
    others = ([packed] if copies else []) + ([f"{strange} skills of other makers were not looked at"] if strange else []) + ([f"{silent} CLAUDE.md hold no chain, so nothing in them was looked at"] if silent else [])
    if not lines:
        return Answer(". ".join([f"Nothing was checked: {top} holds nothing that was made here", *others]) + ".", ok=False)
    head = f"{bad} wrong, {right} right in {top}" if wrong else f"All right in {top}: {right}"
    return Answer("\n".join([". ".join([head, *others]) + ".", *lines]), ok=not wrong, wrong=wrong)


def _answered(what: str, run: Callable[[], Answer], undone: str = "Not done") -> Answer:
    """Run one of the three, so that a text that is wrong is an answer and nothing is printed."""
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            return run()
        except Unfinished as more:                       # what a thing calls missing in a place where nothing may be
            return Answer(f"Not made: its step `{more.step}` is still to be written.", ok=False, what=what, step=more.step)
        except Refused as exc:
            faults = exc.faults
        except (ValueError, OSError) as exc:
            faults = [Fault(str(exc))]
        except SystemExit as exc:
            faults = [Fault(f"its maker ended the program: {exc.code}", "tell whoever wrote it")]
        except Exception as exc:                         # noqa: BLE001 — a fault in a maker is told, and never thrown at an agent
            faults = [Fault(f"its maker broke, {type(exc).__name__}: {exc}", "the text may be right; tell whoever wrote the maker")]
    said = f"{undone}. {faults[0]}" if len(faults) == 1 else f"{undone}:\n" + "\n".join(f"  {f}" for f in faults)
    return Answer(said, ok=False, what=what, wrong=faults)


answers = SimpleNamespace(
    how=lambda what="", step="", where=".": _answered(what, lambda: _how(what, step, where)),
    make=lambda what, text="", into="", where=".": _answered(what, lambda: _make(what, text, into, where), "Not made"),
    check=lambda folder: _answered("", lambda: _check(folder)))


def how(what: str = "", step: str = "", where: str = ".") -> str:
    """How a thing is made. With nothing: what can be made. With a thing's name: when one wants it, what it is, and the first step with an example. With a step: that step."""
    return str(answers.how(what, step, where))


def make(what: str, text: str = "", into: str = "", where: str = ".") -> str:
    """Make a thing from its text. Without `into` the text is checked and the next step is told, and nothing is written. With `into`, a folder told from `where`, the thing is checked, written there and checked
    again; an agent's folder takes it into its tree."""
    return str(answers.make(what, text, into, where))


def check(folder: str) -> str:
    """Look at everything in a folder that was made here: right, or what is wrong and how it is mended."""
    return str(answers.check(folder))


# ── the list ──
def told() -> dict:
    """ChainCompiler's own list, as it is written into `data/si.json` (`scripts/build_si_list.py`)."""
    from . import __version__
    from .things import GROUPS, OURS, THINGS
    functions = {f.__name__: {"import_path": __name__, "function_name": f.__name__, "is_async": False, "args": args,
                               "starts_a_model": None if f is make else False,             # what a list above ours makes may start one
                               "says": " ".join(f.__doc__.split())}
                 for f, args in ((how, {"what": "str", "step": "str", "where": "str"}), (make, {"what": "str", "text": "str", "into": "str", "where": "str"}),
                                 (check, {"folder": "str"}))}
    return listed(OURS, __version__, GROUPS, THINGS, functions)


__all__ = ["Entry", "Lists", "answers", "check", "how", "lists", "make", "told"]
