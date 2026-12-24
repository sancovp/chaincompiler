"""The compiler pipeline (§5): source → infer missing aspects → generate Odyssey
(multi-HJ) → generate Becoming → recurse → validate. The headline ChainCompiler move
applied to the psyche: you don't LIST archetypes, you compile the transformation law.
"""
from __future__ import annotations

from .infer import infer
from .model import MetaArchetype
from .odyssey import generate_odyssey
from .parser import parse
from .stdlib import CYCLE, CYBERNETIC_CITY, Seed, next_in_cycle  # noqa: F401 (re-export)


def _pantheon(name: str, world: dict[str, Seed] | None) -> list[str]:
    p = list(world) if world else list(CYCLE)
    if name not in p:
        p = [name] + p
    return p


def compile_archetype(name: str, *, knobs: dict | None = None,
                      world: dict[str, Seed] | None = None, depth: int | None = None,
                      with_odyssey: bool = True, **aspects) -> MetaArchetype:
    """Compile one archetype: infer the five aspects, then generate its Odyssey."""
    a = infer(name, knobs=knobs, world=world, **aspects)
    if with_odyssey:
        a.odyssey = generate_odyssey(a, _pantheon(name, world), world=world, depth=depth)
    return a


def compile_chain(names: list[str], *, knobs: dict | None = None,
                  world: dict[str, Seed] | None = None, depth: int | None = None,
                  with_odyssey: bool = False) -> list[MetaArchetype]:
    """Compile an individuation chain (Hero => Guardian => King): each archetype's
    Becoming is overridden to point at the NEXT name in the chain (C4 satisfied)."""
    out: list[MetaArchetype] = []
    for i, nm in enumerate(names):
        nxt = names[i + 1] if i + 1 < len(names) else next_in_cycle(nm)
        out.append(compile_archetype(nm, knobs=knobs, world=world, depth=depth,
                                     with_odyssey=with_odyssey, becoming=nxt))
    return out


def compile_world(world: dict[str, Seed], *, knobs: dict | None = None,
                  depth: int | None = None, with_odyssey: bool = True) -> dict[str, MetaArchetype]:
    """Compile a whole substrate world (e.g. the Example World)."""
    return {nm: compile_archetype(nm, knobs=knobs, world=world, depth=depth,
                                  with_odyssey=with_odyssey) for nm in world}


def compile_source(text: str, *, depth: int | None = None) -> list[MetaArchetype]:
    """Compile every statement of an archetype source (`parser.py`, §7), in order: an `archetype` block with its knobs
    and its Odyssey; a `chain`, each archetype's Becoming the next name; a `triangulate` block, whose three anchors are
    the Persona, the Shadow and the Self and give the fourth aspect (§3). A source that holds no statement, a chain of
    no steps and a triangulation short of an anchor are refused, each by name."""
    statements = parse(text)
    if not statements:
        raise ValueError("no statement found: write `archetype Name { … }`, `chain Name { A => B }` or "
                         "`triangulate Name { X==Persona Y==Shadow Z==Self }`")
    out: list[MetaArchetype] = []
    for st in statements:
        if st.kind == "archetype":
            if not st.name:
                raise ValueError("an `archetype` statement names no archetype")
            out.append(compile_archetype(st.name, knobs=st.knobs, depth=depth))
        elif st.kind == "chain":
            if not st.steps:
                raise ValueError(f"the chain {st.name or '(unnamed)'!r} holds no step")
            out += compile_chain(st.steps, depth=depth)
        else:
            missing = [role for role in ("Persona", "Shadow", "Self") if role not in st.anchors]
            if missing:
                raise ValueError(f"the triangulation {st.name or '(unnamed)'!r} lacks its anchor {', '.join(missing)}")
            out.append(compile_archetype(st.name or "Triangulated", depth=depth, persona=st.anchors["Persona"],
                                         shadow=st.anchors["Shadow"], self_=st.anchors["Self"]))
    return out
