"""level.py — what a skill requires and what it makes, and what a chain of such skills says of itself (DESIGN.md §5, WHAT A CHAIN
REQUIRES AND MAKES).

The words are the Tower's (`base/tower/the-tower-class/tower.py`, `Level`). A part has a name and nothing more is known of it. Here the words
are text on a page: nothing is run, nothing is kept of how far somebody is, and nobody is asked. Where a part comes from outside, the chain's
page says to stop and ask."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from skilltree import Skill

_PART = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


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


def steps_told(levels: list[Level], options: dict[str, list[str]] | None = None) -> list[str]:
    """The lines by which a chain's page says each of its steps, for whoever reads it."""
    one_of = lambda lv: f" (one of {', '.join(f'`{o}`' for o in options[lv.name])})" if options and options.get(lv.name) else ""
    return [STEPS, "", *(f"{i}. `{lv.name}`{one_of(lv)} requires {', '.join(lv.requires) or _NOTHING} and makes {', '.join(lv.makes) or _NOTHING}."
                         for i, lv in enumerate(levels, 1))]


__all__ = ["Level", "beside", "chained", "steps_told"]
