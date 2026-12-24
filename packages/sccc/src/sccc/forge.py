"""SCCC — the Skillchain Compiler-Compiler. Composes ACCC + CORCC + regular skills.

Same *CC shape: catch the SC sequence grammar → LINT its syntax → resolve each
step to a SKILL.md package (forged AC/CoR or regular skill) → compile the rollup
to `<name>/SKILL.md`. Built on the existing `skillchain` module for indexing,
resolution, and rollup compilation. Syntax + resolution only — never content.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import re

import skillchain as sc

from chaincompiler import slugify, learn   # made FROM CC (CC re-exports APE's slugify/learn)
from chaincompiler import Language, gate_language
from chaincompiler.forge import laid_out, one_chain
from rulecatcher.db import connect

_STEP_RE = re.compile(r"\[(ac|cor|skill|choice):([^\[\]⇒\n]+)\]")       # a name never holds a bracket or the arrow
_HELD_RE = re.compile(r"\|([^|]+)\|")


@dataclass
class SCLanguage:
    name: str
    scope: str
    db: str
    rule_count: int


@dataclass
class StepRef:
    kind: str        # ac | cor | skill | choice
    ref: str         # the referenced package name, or for a choice the node whose children are its options
    slug: str        # resolved package slug


def _shape(sequence: str) -> str:
    """A sequence with what is written in each step and each held result put as one word: a skill is named as its author
    named it (`3pass-research`, `plugin:skill`), a result as its reader will know it (`Issue # 4 → done`), and neither
    is any part of the notation."""
    return re.sub(r"\|[^|\n]*[^|\s][^|\n]*\|", "|Held|", _STEP_RE.sub(r"[\1:step]", sequence))


def forge(name: str, sequences: list[str], *, db: str) -> SCLanguage:
    """Catch + ratify the SC sequence notation grammar (shape only)."""
    scope = f"sc:{name}"
    with connect(db) as cx:
        adopted = learn(cx, laid_out([_shape(s) for s in sequences]), scope=scope, rule_types=("next_kind",), label=f"sc:{name}")
    return SCLanguage(name=name, scope=scope, db=db, rule_count=len(adopted))


def lint(language: SCLanguage, sequence: str) -> tuple[list, list]:
    """Syntax-lint an SC sequence against the ratified grammar and its examples' shape, through the base's one gate. A
    sequence is clean as it stands, or with its names put as one word each (`_shape`): a language an earlier release
    forged learned its rules from names as they stood."""
    known = Language(language.name, language.scope, language.db, language.rule_count)
    violations, fixes = gate_language(known, sequence, of_chains=True)
    if violations and not gate_language(known, _shape(sequence), of_chains=True)[0]:
        return [], []
    return violations, fixes


def parse_sequence(sequence: str) -> tuple[list[StepRef], str | None]:
    steps = [StepRef(kind=m.group(1), ref=m.group(2).strip(), slug=slugify(m.group(2).strip()))
             for m in _STEP_RE.finditer(sequence)]
    held = _HELD_RE.search(sequence)
    return steps, (held.group(1).strip() if held else None)


class _Packages:
    """A skills folder read as its packages alone. A roll-up writes its organizing tree into the same folder
    (`<domain>-tree/`, a `skilltree.json` at its root), and every node of that tree is a copy of a package under the
    package's own name; a step resolves to the package, never to a node's copy, so every `SKILL.md` under a folder
    that holds a `skilltree.json` is left out. The folder itself may be a tree's root — then its nodes are its
    packages. It is read by `files_below`, so no folder no program's source lives in and no other checkout below it
    is read."""

    def __init__(self, root: Path):
        self.root = root

    def exists(self) -> bool:
        return self.root.exists()

    def rglob(self, pattern: str):
        trees = [p.parent for p in files_below(self.root, "skilltree.json") if p.parent != self.root]
        return (p for p in files_below(self.root, pattern) if not any(t in p.parents for t in trees))


class _Below:
    """A folder read as `files_below` reads it, for a reader that takes a folder and globs it."""

    def __init__(self, root: Path):
        self.root = root

    def exists(self) -> bool:
        return self.root.exists()

    def rglob(self, pattern: str):
        return iter(files_below(self.root, pattern))


def _index(skills_dir: str | None, wanted: list[str]):
    """The skills the `wanted` names resolve to, the given folder first: its packages; then each node of a tree in it,
    under its name without its coordinate, for a name none of its packages holds, so a step resolves to the package and
    never to a tree's copy of it, and a skill that lives only in a tree still resolves; then the agent's own roots, read
    only when that folder leaves a wanted name unresolved, since they hold every skill a person has."""
    idx = {}
    if skills_dir and Path(skills_dir).exists():
        idx = sc.index_skills(roots=[_Packages(Path(skills_dir))])
        for name, rec in sc.index_skills(roots=[_Below(Path(skills_dir))]).items():
            idx.setdefault(_bare(name), rec)
    if not all(sc.resolve(name, idx) for name in wanted):
        for name, rec in sc.index_skills(roots=list(sc.SKILL_ROOTS)).items():
            idx.setdefault(name, rec)
    return idx


_COORD = re.compile(r"^\d+(\.\d+)*-")


SKIP = frozenset({".git", "node_modules", "__pycache__", ".venv", ".pytest_cache", "dist", "build"})
"""The folders no program's source lives in: no walk for a choice point, a skill step, an AIOS's skills or its kinds,
or a GBA's check reads one (the one set; `chainaios.aios` imports it)."""


def other_checkout(folder: Path) -> bool:
    """Whether a folder below the one being walked holds a `.git` of its own — a file (a git worktree's checkout) or a
    folder (a repository nested inside): another copy of a repository, which no walk of an AIOS's folder enters — its
    skills, its kinds, a name it gives, a choice point, a skill step or a GBA's check. The folder a walk starts at is
    never asked: an AIOS rooted in a checkout reads its own folder."""
    return (Path(folder) / ".git").exists()


def _below(root: Path):
    """Every folder under `root`, `root` left out, entering none no program's source lives in (`SKIP`) and no other
    checkout (`other_checkout`), and every `skilltree.json` in `root` and in the folders entered."""
    folders, manifests = [], []
    for dirpath, dirnames, filenames in os.walk(root):
        if "skilltree.json" in filenames:
            manifests.append(Path(dirpath) / "skilltree.json")
        keep = []
        for d in dirnames:
            sub = Path(dirpath) / d
            if d in SKIP or other_checkout(sub):
                continue
            keep.append(d)
            folders.append(sub)
        dirnames[:] = keep
    return folders, manifests


def files_below(root: str | Path, name: str) -> list[Path]:
    """Every file named `name` in `root` and in the folders `_below` enters, sorted: the one bounded read of a folder's
    files, so a skill step, a choice point and a GBA's check read none in a folder no program's source lives in
    (`SKIP`) or in another checkout below `root` (`other_checkout`)."""
    root = Path(root)
    if not root.is_dir():
        return []
    folders, _ = _below(root)
    return sorted(p for p in (f / name for f in [root, *folders]) if p.is_file())


def _bare(name: str) -> str:
    """A materialized folder's name without the coordinate SkillTree prefixes it with (`0.1-approach` → `approach`)."""
    return _COORD.sub("", name, count=1)


def choice_node(node: str, root: str | Path | None, *, exclude: tuple = ()) -> dict | None:
    """The one rule by which a choice point is found — the compiler's and an AIOS's alike: a node named `node` of any
    tree under `root` (a `skilltree.json`), its children the options, each with its coordinate; else a folder of that
    name — a materialized node's coordinate prefix ignored — whose skill folders are the options, read from the folder
    itself or, for a materialized node, its `.claude/skills/`, each named without its coordinate. Folders under one of
    `exclude`, under a folder no program's source lives in (`SKIP`), and inside another checkout below `root`
    (`other_checkout`) are never read. None when no such node holds an option."""
    if not root or not Path(root).exists():
        return None
    root = Path(root)
    skip = [Path(x).resolve() for x in exclude]
    def kept(p: Path) -> bool:
        return not any(s == p.resolve() or s in p.resolve().parents for s in skip)
    below, found = _below(root)
    for manifest in sorted(m for m in found if kept(m)):
        try:
            tree = json.loads(manifest.read_text(encoding="utf-8")).get("skilltree")
        except (ValueError, OSError):
            continue
        stack = [tree] if isinstance(tree, dict) else []
        while stack:
            n = stack.pop()
            if n.get("name") == node and n.get("children"):
                return {"node": node, "coord": n.get("coord"), "folder": str(manifest.parent),
                        "options": [{"name": c["name"], "coord": c.get("coord")} for c in n["children"]]}
            stack.extend(n.get("children", []))
    for folder in sorted(p for p in below if kept(p)):
        if _bare(folder.name) != node:
            continue
        holders = [folder, folder / ".claude" / "skills"]
        options = [{"name": _bare(s.name), "coord": None} for h in holders if h.is_dir()
                   for s in sorted(h.iterdir()) if s.is_dir() and (s / "SKILL.md").is_file()]
        if options:
            return {"node": node, "coord": None, "folder": str(folder), "options": options}
    return None


def _choice_node(node: str, skills_dir: str | None) -> dict | None:
    hit = choice_node(node, skills_dir)
    return None if hit is None else {**hit, "options": [o["name"] for o in hit["options"]]}


def resolve_steps(sequence: str, *, skills_dir: str | None = None) -> tuple[list, list[str]]:
    """Resolve each step to a package — a choice step to the node whose children are its options. Returns (rows,
    missing)."""
    steps, _ = parse_sequence(sequence)
    idx = _index(skills_dir, [s.slug for s in steps if s.kind != "choice"])
    rows, missing = [], []
    for i, step in enumerate(steps, 1):
        if step.kind == "choice":
            node = _choice_node(step.ref, skills_dir)
            if node:
                rows.append((i, "choice", step.ref, "ok", node["folder"]))
            else:
                rows.append((i, "choice", step.ref, "MISSING", ""))
                missing.append(f"choice:{step.ref}")
            continue
        rec = sc.resolve(step.slug, idx) or sc.resolve(step.ref, idx)
        if rec:
            rows.append((i, step.kind, step.ref, "ok", str(rec["path"])))
        else:
            rows.append((i, step.kind, step.ref, "MISSING", ""))
            missing.append(f"{step.kind}:{step.ref}")
    return rows, missing


def package(name: str, sequence: str, *, out_dir: str, skills_dir: str | None = None,
            description: str | None = None) -> Path:
    """Compile an SC sequence into a rollup `<name>/SKILL.md`.

    Resolves AC/CoR/skill steps to their packages (validated present), and a choice step to the node whose children
    are its options, and rolls them up in order via the skillchain compiler: a choice step is written as the
    instruction to recall the options under that node's coordinate, read their grades and run the best fit.
    Raises `ValueError` for a sequence that is not one chain of steps and held results, since what is neither would be
    left out of the rollup without a word.
    """
    try:
        terms = one_chain(_shape(sequence))
    except ValueError:
        raise ValueError(f"cannot compile SC '{name}': {sequence!r} is not one chain, its steps joined each to the next "
                         f"by an arrow") from None
    strange = [t for t in terms if not (_STEP_RE.fullmatch(t) or _HELD_RE.fullmatch(t))]
    if strange:
        raise ValueError(f"cannot compile SC '{name}': {', '.join(map(repr, strange))} is neither a step, "
                         f"`[ac:x]`, `[cor:x]`, `[skill:x]` or `[choice:x]`, nor a held result, `|Result|`")
    steps, held = parse_sequence(sequence)
    choices = {}
    for s in steps:
        if s.kind == "choice":
            node = _choice_node(s.ref, skills_dir)
            if node is None:
                raise ValueError(f"cannot compile SC '{name}': the choice step's node {s.ref!r} is no node holding "
                                 f"options in {skills_dir}")
            choices[s.ref] = node
    spec = {
        "name": slugify(name),
        # the default is written as it is: write_skill writes a description as a YAML scalar,
        # quoted and escaped wherever plain text would not parse back to itself
        "description": description or (
            f"Skillchain — {' → '.join(f'{s.kind}:{s.ref}' for s in steps)}"
            + (f" → {held}" if held else "")
        ),
        "steps": [{"choice": s.ref, "coord": choices[s.ref]["coord"], "options": choices[s.ref]["options"]}
                  if s.kind == "choice" else {"skill": s.slug} for s in steps],
    }
    idx = _index(skills_dir, [s.slug for s in steps if s.kind != "choice"])
    ok, _rows, missing = sc.validate(spec, idx)
    if not ok:
        raise ValueError(f"cannot compile SC '{name}': unresolved steps {missing}")
    pkg, _deps = sc.compile_package(spec, idx, out_dir)
    return pkg / "SKILL.md"
