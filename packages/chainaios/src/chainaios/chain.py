"""chain.py — a chain told whole in one file: its steps, what each requires and what each makes (DESIGN.md §5, WHAT A CHAIN REQUIRES AND
MAKES). `chaincompiler chain new` is its door; how a made chain stands while it runs is `chaincompiler.level`."""
from __future__ import annotations

from pathlib import Path
import tempfile

import accc
from accc.render import when_it_comes
import sccc
from chaincompiler import slugify
from chaincompiler.compiler import read_spec
from chaincompiler.level import Level, chained
from skilltree import Skill

FILE, STEP = ("name", "description", "result", "step"), ("chain", "skill", "description", "requires", "makes")


def told(path: str | Path) -> dict:
    """What a chain's file tells, every fault in it named at once."""
    path = Path(path)
    spec = read_spec(path)
    wrong = [f"{key!r} means nothing in this file; there are {', '.join(FILE)}" for key in spec if key not in FILE]
    wrong += [f"`{key}` is not given, or is no text" for key in ("name", "description", "result") if not isinstance(spec.get(key), str) or not spec[key].strip()]
    steps = spec.get("step")
    if not isinstance(steps, dict) or not steps:
        raise ValueError("\n  ".join([f"{path.name} tells no chain:", *wrong, "it has no step; one is told under `[step.<its name>]`"]))
    levels = []
    for name, step in steps.items():
        if not isinstance(step, dict):
            wrong.append(f"`step.{name}` is no table")
            continue
        wrong += [f"`step.{name}.{key}` means nothing; there are {', '.join(STEP)}" for key in step if key not in STEP]
        if ("chain" in step) == ("skill" in step):
            wrong.append(f"`step.{name}` has `chain`, the acts it goes through, or `skill`, the folder of one that is there; one of the two")
        try:
            held = Level.of(path.parent / step["skill"]) if "skill" in step else Level(name)
            levels.append(Level.told(slugify(name), step.get("requires", held.requires), step.get("makes", held.makes)))
        except (ValueError, OSError) as exc:
            wrong.append(f"`step.{name}`: {exc}")
    if not wrong:
        try:
            whole = chained(spec["name"], levels)
            if not whole.makes:
                wrong.append("no step says what it makes, so nothing could tell that the chain has closed")
        except ValueError as exc:
            wrong.append(str(exc))
    if wrong:
        raise ValueError("\n  ".join([f"{path.name} tells no chain:", *wrong]))
    return {**spec, "levels": levels, "whole": whole}


def make(path: str | Path, out_dir: str | Path) -> tuple[Path, Level]:
    """Make the chain a file tells into `out_dir`: a skill for each step told by its acts, and the chain over them. All is made aside
    first, so a chain that cannot be made leaves nothing."""
    spec, here = told(path), Path(path).resolve().parent

    def write(out: Path) -> Path:
        seq = []
        for (name, step), level in zip(spec["step"].items(), spec["levels"]):
            if "chain" in step:
                accc.package(name, step["chain"], out_dir=str(out), description=step.get("description") or when_it_comes(slugify(spec["name"]), step["chain"]), requires=level.requires, makes=level.makes)
                seq.append(f"[ac:{slugify(name)}]")
            else:
                there = Skill.read(here / step["skill"])
                for word, parts in level.says().items():
                    there.set(word, parts)
                (out / slugify(name)).mkdir(parents=True, exist_ok=True)
                there.write(out / slugify(name))
                seq.append(f"[skill:{slugify(name)}]")
        return sccc.package(spec["name"], " ⇒ ".join([*seq, f"|{spec['result']}|"]), out_dir=str(out), skills_dir=str(out), description=spec["description"])
    with tempfile.TemporaryDirectory() as aside:
        write(Path(aside))
    return write(Path(out_dir)), spec["whole"]


__all__ = ["make", "told"]
