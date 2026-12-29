"""level.py — what a skill requires and what it makes, how a chain of such skills stands, and who answered (DESIGN.md §5, WHAT A CHAIN
REQUIRES AND MAKES).

The words are the Tower's (`base/tower/the-tower-class/tower.py`, `Level`): a level waits until every part it requires is there, and it
has closed when every part it makes is. A part has a name and nothing more is known of it. A chain stands in one of three ways:

  closed    every part its steps make is there
  waiting   a step is next, or a part is asked for that no step makes, which somebody outside gives
  fallen    a step broke, or somebody said no; nothing after it begins

Two files lie in the project the chain is run in. `RUN` holds what the steps made and by whom; who works there writes it, an agent too, so
it proves nothing but what its writer says: what is asked for from outside counts from `ANSWERS` alone, and a step counts only as made of the
very parts that are there. `ANSWERS` holds who may give which part, what was answered, and which run of the chain is the one at work.

WHO ANSWERS is what stands after `--by`: a command cannot know who sits there. What is held is that a seated agent does not answer: its
seat denies it that file by name (`chainaios.slot`), on a Mac to every program it starts, on Linux to its file tools alone. Whoever runs
outside such a seat can write there what he likes.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import time

try:
    import fcntl
except ImportError:                                          # Windows: two at once are not kept apart there
    fcntl = None

from skilltree import Skill

RUN, ANSWERS, LOCK = ".chaincompiler-run.json", "chaincompiler-answers.json", ".chaincompiler-run.lock"
_MADE, _ANSWER = {"id", "of", "by", "step"}, {"id", "chain", "words_of", "run", "part", "verdict", "by"}     # what an entry of each has to say
_PART = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_WHO = re.compile(r"(?:human|model|agent):\S.*")


def _parts(name: str, word: str, said) -> tuple[str, ...]:
    said = [p.strip() for p in said.split(",")] if isinstance(said, str) else [str(p) for p in said or ()]
    said = [p for p in said if p]
    wrong = [p for p in said if not _PART.fullmatch(p)]
    if wrong:
        raise ValueError(f"{name} {word} {', '.join(map(repr, wrong))}: a part's name is small letters, digits and hyphens, `loose-handle`")
    return tuple(dict.fromkeys(said))


@dataclass(frozen=True)
class Level:
    """One skill, by the parts it requires and the parts it makes."""
    name: str
    requires: tuple[str, ...] = ()
    makes: tuple[str, ...] = ()

    @classmethod
    def told(cls, name: str, requires=(), makes=()) -> "Level":
        level = cls(name, _parts(name, "requires", requires), _parts(name, "makes", makes))
        both = sorted({*level.requires} & {*level.makes})
        if both:
            raise ValueError(f"{name} requires and makes {', '.join(both)}: what comes out of it is another thing than what went in, so "
                             f"it has another name")
        return level

    @classmethod
    def of(cls, page: str | Path) -> "Level":
        """What a skill's page says of itself, `requires` and `makes` in its frontmatter; a page that says neither has neither."""
        page = Path(page)
        skill = Skill.read(page if page.is_dir() else page.parent, errors="replace")
        return cls.told(skill.name or page.parent.name, skill.get("requires") or "", skill.get("makes") or "")

    def says(self) -> dict[str, str]:
        """Its lines for a page's frontmatter: none where it says nothing."""
        return {word: ", ".join(parts) for word, parts in (("requires", self.requires), ("makes", self.makes)) if parts}


def chained(name: str, steps: list[Level]) -> Level:
    """What a chain of steps requires and makes as one: every part a step makes, and every part one requires that no step before it
    made. Refused where two steps make one part, or a step requires what only a later one makes."""
    made: dict[str, str] = {}
    asked: list[str] = []
    later = {part: s.name for s in reversed(steps) for part in s.makes}
    for i, step in enumerate(steps):
        for part in step.requires:
            if part in made or part in asked:
                continue
            if any(part in s.makes for s in steps[i:]):
                raise ValueError(f"{name}: {step.name} requires {part}, which only {later[part]} makes, after it")
            asked.append(part)
        for part in step.makes:
            if part in made or part in asked:
                raise ValueError(f"{name}: {step.name} makes {part}, which {made.get(part) or 'somebody outside'} gives already: one name is one thing")
            made[part] = step.name
    return Level(name, tuple(asked), tuple(made))


def beside(levels: list[Level]) -> dict[str, dict[str, list[str]]]:
    """Levels laid side by side, by the names of their parts alone: `unmade`, each part some require and none makes, and `unrequired`,
    each one makes and none requires; under each part the levels that say it."""
    says = lambda word, but: {part: [lv.name for lv in levels if part in getattr(lv, word)]
                              for lv in levels for part in getattr(lv, word) if not any(part in getattr(o, but) for o in levels)}
    return {"unmade": says("requires", "makes"), "unrequired": says("makes", "requires")}


# ── a chain's steps, told on its own page ──
STEPS = "## What it requires and what it makes"
_NOTHING = "nothing"
_STEP = re.compile(r"\d+\. `([^`]+)`(?: \(one of ([^)]+)\))? requires ([a-z0-9, -]+) and makes ([a-z0-9, -]+)\.")


def steps_told(levels: list[Level], options: dict[str, list[str]] | None = None) -> list[str]:
    """The lines by which a chain's page says each of its steps, for whoever reads it and for `steps_on`."""
    one_of = lambda lv: f" (one of {', '.join(f'`{o}`' for o in options[lv.name])})" if options and options.get(lv.name) else ""
    return [STEPS, "", *(f"{i}. `{lv.name}`{one_of(lv)} requires {', '.join(lv.requires) or _NOTHING} and makes {', '.join(lv.makes) or _NOTHING}."
                         for i, lv in enumerate(levels, 1))]


def steps_on(page: str) -> list[dict]:
    """A chain's steps as its page tells them, in the shape `chain.json` has. A page goes where that file does not: into an agent's tree,
    and wherever a tree is written out, so there the page alone says what the steps are."""
    told = page.partition(f"\n{STEPS}\n")[2].partition("\n## ")[0]
    parts = lambda said: [] if said == _NOTHING else said.split(", ")
    return [{**({"choice": name, "options": re.findall(r"`([^`]+)`", options)} if options else {"skill": name}), "requires": parts(requires), "makes": parts(makes)}
            for name, options, requires, makes in _STEP.findall(told)]


# ── a chain at work ─────────────────────────────────────────────────────────────────────────────────────────────────
def _who(by: str) -> str:
    if not _WHO.fullmatch(by or ""):
        raise ValueError(f"{by!r} says not who: `human:<name>`, `agent:<name>` or `model:<name>`")
    return by


def _same(by: str, other: str) -> bool:
    """Whether two words name one and the same: the kind is part of it, so `model:Ada` is not `human:Ada`."""
    kind = lambda who: [part.strip().lower() for part in who.split(":", 1)]
    return kind(by) == kind(other)


def _bare(by: str) -> str:
    """The name alone: who made a thing doesn't answer for it by calling himself of another kind."""
    return by.split(":", 1)[-1].strip().lower()


def _held(value: str | None, file: str | Path | None) -> dict:
    if (value is None) == (file is None):
        raise ValueError("a part is given in words or as a file, one of the two")
    if file is None:
        if not value.strip():
            raise ValueError("the part is empty: nothing was given")
        return {"words": value}
    file = Path(file).resolve()
    if not file.is_file():
        raise FileNotFoundError(f"{file} is not there")
    return {"file": str(file), "sum": hashlib.sha256(file.read_bytes()).hexdigest()}


def _changed(part: dict) -> str | None:
    """What to say of a part that was given as a file and is no longer what was given."""
    file = Path(part["file"]) if "file" in part else None
    if file is None or file.is_file() and hashlib.sha256(file.read_bytes()).hexdigest() == part.get("sum"):
        return None
    return f"{file.name} has changed since it was given, or is gone"


def _new() -> str:
    return os.urandom(8).hex()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Run:
    """One chain at work in one project."""

    def __init__(self, chain: str | Path, project: str | Path = ".", *, anew: bool = False):
        self.folder, self.project = Path(chain).resolve(), Path(project).resolve()
        spec = self.folder / "chain.json"
        told = json.loads(spec.read_text(encoding="utf-8")).get("steps", []) if spec.is_file() else steps_on(Skill.read(self.folder, errors="replace").body)
        whole = Level.of(self.folder)
        self.steps = [Level.told(s.get("skill") or s.get("choice") or "step", s.get("requires"), s.get("makes")) for s in told] or [whole]
        self.options = {s["choice"]: [str(o) for o in s.get("options") or ()] for s in told if "choice" in s}
        self.whole = chained(whole.name, self.steps)
        if not (self.whole.requires or self.whole.makes):
            raise ValueError(f"{whole.name} says neither what it requires nor what it makes, so nothing can be told of how it stands")
        self.name = whole.name
        self.sum = self._words(spec, [s["skill"] for s in told if "skill" in s])
        if anew:
            self.begin()
        else:
            self._read()

    def _words(self, spec: Path, skills: list[str]) -> str:
        """The sum of the chain's very words: its page, its steps, and the page of each step that lies beside it."""
        files = [self.folder / "SKILL.md", spec, *(self.folder.parent / name / "SKILL.md" for name in skills)]
        return hashlib.sha256("\n".join(hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else "-" for f in files).encode()).hexdigest()

    # ── the two files ──
    def _load(self, name: str, held: dict[str, type]) -> dict:
        """What one of the two files holds. One that is there and cannot be read is no empty one: then nothing is said and nothing is given."""
        file = self.project / name
        listed = name in os.listdir(self.project)
        if not listed and not file.exists():
            return {}
        try:
            if not listed:
                raise ValueError("its name is written in other capitals")
            what = json.loads(file.read_text(encoding="utf-8"))
            if not isinstance(what, dict) or any(not isinstance(what.get(key, kind()), kind) for key, kind in held.items()) or any(
                    not isinstance(a, dict) or not _ANSWER <= a.keys() for a in what.get("answers", ())):
                raise ValueError("it holds something else")
        except (OSError, ValueError) as exc:
            raise ValueError(f"{file} cannot be read ({exc}), so nobody can say how {self.name} stands or who may answer: put it right, or take it away") from None
        return what

    def _write(self, name: str, what: dict) -> None:
        """Written whole beside it under a name nobody can lay a link at, then put in its place."""
        file, part = self.project / name, None
        try:
            fd, part = tempfile.mkstemp(prefix=f".{name.strip('.')}.", dir=self.project)
            with os.fdopen(fd, "w", encoding="utf-8") as out:
                out.write(json.dumps(what, indent=2, ensure_ascii=False) + "\n")
            os.chmod(part, 0o644)
            os.replace(part, file)
        except PermissionError:
            if part:
                Path(part).unlink(missing_ok=True)
            raise ValueError(f"{file} cannot be written from here. An agent makes parts; who may answer, an answer, and another run of a chain that asks "
                             f"are given by who is outside of it") from None

    @contextmanager
    def _alone(self):
        """One at a time: what is written is written of what stands there now."""
        fd = os.open(self.project / LOCK, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o644)
        try:
            until = time.monotonic() + 20
            while fcntl is not None:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() > until:
                        raise ValueError(f"somebody else is writing how {self.name} stands and does not come to an end; nothing was written") from None
                    time.sleep(0.02)
            yield
        finally:
            os.close(fd)

    def _read(self, anew: bool = False) -> None:
        self._answers = self._load(ANSWERS, {"who": dict, "answers": list, "runs": dict})
        self._run = self._load(RUN, {self.name: dict})
        mine = self._run.get(self.name) or {}
        now = self._answers.get("runs", {}).get(self.name) or ({"id": mine.get("began"), "chain": mine.get("chain")} if mine else None)
        if now and now["chain"] != self.sum and not anew:
            raise ValueError(f"{self.name} was changed since this run of it began, and what was answered was answered to other words. `chain stand --anew` "
                             f"begins another")
        self.id = now["id"] if now else None
        made = mine.get("made")
        fits = self.id and mine.get("began") == self.id and isinstance(made, dict) and all(isinstance(m, dict) and _MADE <= m.keys() for m in made.values())
        self.made, self.fell = (dict(made), mine.get("fell")) if fits else ({}, None)

    def _keep(self) -> None:
        self.id = self.id or _new()
        self._write(RUN, {**self._run, self.name: {"chain": self.sum, "began": self.id, "made": self.made, "fell": self.fell}})

    def begin(self) -> None:
        """Another run. Of a chain that asks, which one is at work stands with the answers: so who is outside begins it, no old answer is
        fetched back, and a no is not got rid of by it."""
        with self._alone():
            self._read(anew=True)
            for no in self._nos():
                raise ValueError(f"{no['by']} said no to {no['part']}: {no['reason']}. That stays until it is taken back, `chain back`")
            self.id, self.made, self.fell = _new(), {}, None
            if self.whole.requires:
                self._answers.setdefault("runs", {})[self.name] = {"id": self.id, "chain": self.sum}
                self._write(ANSWERS, self._answers)
            self._keep()

    # ── what was answered ──
    @property
    def answers(self) -> list[dict]:
        """What was answered in this run, to these very words."""
        return [a for a in self._answers.get("answers", []) if a["chain"] == self.name and a["run"] == self.id and a["words_of"] == self.sum]

    def _nos(self, part: str | None = None) -> list[dict]:
        """Every no to this chain that nobody took back, in whichever run it was said."""
        said = [a for a in self._answers.get("answers", []) if a["chain"] == self.name]
        back = {of for a in said if a["verdict"] == "back" for of in a["of"]}
        return [a for a in said if a["verdict"] == "reject" and a["id"] not in back and part in (None, a["part"])]

    def _given(self) -> dict[str, dict]:
        return {a["part"]: a for a in self.answers if a["verdict"] == "accept" and not a.get("after")}

    def may(self, part: str) -> list[str]:
        """Who may give a part: those named for it. Where nobody is named, nobody may."""
        return self._answers.get("who", {}).get(self.name, {}).get(part, [])

    def _at_work(self) -> None:
        """Hold the chain to its words from the first thing said outside on: a chain that asks for less afterwards is a changed one."""
        self.id = self.id or _new()
        self._answers.setdefault("runs", {}).setdefault(self.name, {"id": self.id, "chain": self.sum})

    def _answer(self, part: str, by: str, verdict: str, **held) -> None:
        self._at_work()
        self._answers.setdefault("answers", []).append({"id": _new(), "chain": self.name, "words_of": self.sum, "run": self.id, "part": part, "verdict": verdict,
                                                        "by": by, "at": _now(), **held})
        self._write(ANSWERS, self._answers)

    # ── how it stands ──
    def stand(self) -> dict:
        """How the chain stands: `closed`, `waiting` or `fallen`, with what is next, what is asked for and of whom, or what broke.
        While it waits, `outside` names every part it still has to be given, at whichever step: known before the first one begins."""
        for no in self._nos():
            return {"state": "fallen", "at": no["part"], "by": no["by"], "why": no["reason"]}
        if self.fell:
            return {"state": "fallen", **self.fell}
        given = self._given()
        there = {part: a["id"] for part, a in given.items()}             # each part by the very one that was given or made
        ask = lambda part, why=None: {"part": part, "may_answer": self.may(part), **({"changed": why} if why else {})}
        outside = [{**ask(p), "step": next(s.name for s in self.steps if p in s.requires)} for p in self.whole.requires if p not in there]
        waits = lambda step, asks=(), changed=(): {"state": "waiting", "step": step.name, "asks": list(asks), "outside": outside, "changed": list(changed),
                                                   "next": {"requires": list(step.requires), "makes": list(step.makes), "options": self.options.get(step.name, [])}}
        for step in self.steps:
            lacks = [part for part in step.requires if part not in there]
            if lacks:
                return waits(step, map(ask, lacks))
            if not step.makes:
                continue
            of = {part: there[part] for part in step.requires}
            if all(part in self.made and self.made[part]["step"] == step.name and self.made[part]["of"] == of for part in step.makes):
                there.update({part: self.made[part]["id"] for part in step.makes})
                continue
            changed = {part: why for part in step.requires if (why := _changed(given.get(part) or self.made[part]))}
            asks = [ask(part, why) for part, why in changed.items() if part in given]
            if asks:
                return waits(step, asks)
            if changed:                                                  # who made it makes it again
                return waits(next(s for s in self.steps if {*s.makes} & {*changed}), changed=changed.values())
            return waits(step)
        return {"state": "closed", "made": {p: self.made[p]["by"] for p in self.whole.makes}, "answered": {p: a["by"] for p, a in given.items()}}

    def make(self, step: str, parts: dict[str, dict], by: str) -> dict:
        """A step's parts, all it makes at once: a step that says it is done and lacks one is refused by the part's name."""
        by = _who(by)
        with self._alone():
            self._read()
            stands = self.stand()
            if stands["state"] == "fallen":
                raise ValueError(f"{self.name} has fallen at {stands['at']}: nothing after it begins")
            level = next((s for s in self.steps if s.name == step), None)
            if level is None:
                raise ValueError(f"{self.name} has no step {step!r}; there are {', '.join(s.name for s in self.steps)}")
            if stands["state"] == "closed" or stands["step"] != step:
                raise ValueError(f"{step} is not next: " + ("the chain has closed" if stands["state"] == "closed" else f"{stands['step']} is"))
            if stands["asks"]:
                raise ValueError(f"{step} cannot begin: it requires {', '.join(a['part'] for a in stands['asks'])}, and nobody gave it")
            unmade, strange = [p for p in level.makes if p not in parts], [p for p in parts if p not in level.makes]
            if unmade or strange:
                raise ValueError("; ".join([f"{step} says it is done and has not made {', '.join(unmade)}"] * bool(unmade)
                                           + [f"{step} makes no {', '.join(strange)}"] * bool(strange)))
            options = self.options.get(step)
            if options and any(held.get("value") not in options for held in parts.values()):
                raise ValueError(f"{step} is a choice: name the one that was taken, one of {', '.join(options)}")
            given = self._given()
            of = {part: (given.get(part) or self.made[part])["id"] for part in level.requires}
            self.made.update({p: {**_held(**held), "id": _new(), "of": of, "by": by, "step": step, "at": _now()} for p, held in parts.items()})
            self._keep()
            return self.stand()

    def fall(self, step: str, why: str, by: str) -> dict:
        if step not in [s.name for s in self.steps] or not why.strip():
            raise ValueError("a step that broke is named, with why")
        by = _who(by)
        with self._alone():
            self._read()
            self.fell = {"at": step, "by": by, "why": why}
            self._keep()
            return self.stand()

    def who(self, part: str, named: list[str]) -> None:
        """Say who may give a part. It stands outside the chain, so another answerer changes nothing in it."""
        self._asked(part)
        named = [_who(w) for w in named]
        with self._alone():
            self._read()
            self._at_work()
            self._answers.setdefault("who", {}).setdefault(self.name, {})[part] = named
            self._write(ANSWERS, self._answers)

    def _asked(self, part: str) -> None:
        if part not in self.whole.requires:
            raise ValueError(f"nobody outside gives {part!r}: " + (f"{self.name} makes it itself" if part in self.whole.makes else
                             f"{self.name} asks for {', '.join(self.whole.requires) or 'nothing'}"))

    def _not_his_own(self, by: str) -> None:
        if _bare(by) in {_bare(m["by"]) for m in self.made.values()}:
            raise ValueError(f"{by} made a part of this run, and nobody answers for his own work")

    def give(self, part: str, by: str, *, value: str | None = None, file: str | Path | None = None, no: str | None = None) -> dict:
        """Answer: give a part the chain asks for, or say no to it, with the reason. Refused for one who isn't named for it, and for one who
        made a part of this run. A part once given stays; somebody else may look at it after and say yes or no to it. A no stays until it
        is taken back (`back`)."""
        self._asked(part)
        by = _who(by)
        with self._alone():
            self._read()
            may = self.may(part)
            if not may:
                raise ValueError(f"nobody is named who gives {part}, so nobody may. `chain who <the chain's folder> {part} human:<name>` names somebody")
            if not any(_same(by, one) for one in may):
                raise ValueError(f"{by} may not give {part}: {', '.join(may)} may")
            self._not_his_own(by)
            for said in self._nos(part):
                if no is None or _same(by, said["by"]):
                    raise ValueError(f"{said['by']} said no to {part}: {said['reason']}. That stays until it is taken back, `chain back`")
            before = self._given().get(part)
            if part in [ask["part"] for ask in self.stand().get("asks", ())]:
                before = None                                            # never given, or what was given is no longer there: given again
            if no is None and before and any(_same(by, a["by"]) for a in self.answers if a["part"] == part and a["verdict"] == "accept"):
                raise ValueError(f"{by} gave {part} already")
            if no is not None and not no.strip():
                raise ValueError("a no is given with its reason: it is what the next one learns from")
            if no is not None:
                self._answer(part, by, "reject", reason=no, after=bool(before))
            elif before:                                                 # looked at after: the part itself stays
                self._answer(part, by, "accept", reason="", after=True, **{k: v for k, v in before.items() if k in ("words", "file", "sum")})
            else:
                self._answer(part, by, "accept", reason="", after=False, **_held(value, file))
            return self.stand()

    def back(self, part: str, by: str) -> dict:
        """Take a no back: for who said it, his own; for one who is named for the part, each that was said to it."""
        self._asked(part)
        by = _who(by)
        with self._alone():
            self._read()
            nos = self._nos(part)
            if not nos:
                raise ValueError(f"nobody said no to {part}")
            mine = nos if any(_same(by, one) for one in self.may(part)) else [n for n in nos if _same(by, n["by"])]
            if not mine:
                raise ValueError(f"{by} may not take back the no to {part}: {', '.join(dict.fromkeys([*(n['by'] for n in nos), *self.may(part)]))} may")
            self._not_his_own(by)
            self._answer(part, by, "back", of=[n["id"] for n in mine])
            return self.stand()


__all__ = ["ANSWERS", "RUN", "Level", "Run", "beside", "chained"]
