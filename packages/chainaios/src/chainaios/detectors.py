"""detectors.py — what ChainCompiler teaches SkillTree to find beside a node (DESIGN.md §10).

SkillTree knows a skill folder. These detectors, plugged in under its entry-point group `skilltree.detectors`,
teach it the five kinds an instance of ChainCompiler makes and holds: an AIOS, a skillchain, a chain of reasoning,
an attention chain and a syntax. Each says how its kind is recognized in a folder, what its row shows, and what a
row must pass; a finding says what is missing and how it is made.

An AIOS is one kind everywhere: a folder that carries a devdir is an AIOS, a program its harness runs by reading it.
To that kind this detector adds what ChainCompiler requires of one: a chain of reasoning, attention chains and a
skillchain.
"""
from __future__ import annotations

import json
import os
import re
from contextvars import ContextVar
from pathlib import Path

from skilltree import Detector, Problem, Skill, SkillTree

DEVDIRS = (".claude", ".heaven", ".agents", ".cave", ".onionmorph", ".starsystem")   # the one list; aios imports it

WALKED: ContextVar[dict] = ContextVar("walked", default={})
"""The folders an AIOS's walk holds as its own, by the AIOS's folder, while `Aios.check` runs the detectors: a check of
that folder reads them in place of walking it again."""



def _skill(folder: Path) -> Skill | None:
    """The skill in a folder, read through SkillTree's skill type; None when the folder holds no `SKILL.md`."""
    return Skill.read(folder, errors="replace") if (Path(folder) / "SKILL.md").is_file() else None


def _skill_kind(folder: Path) -> str | None:
    """What a skill folder is, by what its maker wrote: `kind:` in its frontmatter, or a `chain.json` beside it."""
    skill = _skill(folder)
    if skill is None:
        return None
    if (folder / "chain.json").is_file():
        return "skillchain"
    return {"chain-of-reasoning": "cor", "attention-chain": "ac"}.get((skill.get("kind") or "").strip())


def _what_for(folder: Path) -> str:
    skill = _skill(folder)
    return (skill.description or "") if skill else ""


def _target(row: dict, node_dir: Path) -> Path:
    """Where a row points. SkillTree stores a row's path relative to its node's skill folder and hands a check the
    node's folder, so a relative path is tried from each skill folder of the node, then from the node's folder. Only a
    folder is a skill folder: a file beside them (a `.gitkeep`) holds no path."""
    p = Path(row.get("skill_path", ""))
    if p.is_absolute():
        return p
    from .aios import Folder
    for holder in Folder(node_dir).skill_folders():
        if (holder / p).exists():
            return (holder / p).resolve()
    return Path(node_dir) / p


def _own_folder(row: dict, node_dir: Path, is_one) -> Path:
    """The folder a row whose path is the folder itself (`skill_path: "."`) names: the node's own folder when that
    folder is one of the row's kind — the case of `Aios.check`, which hands each row the folder it was found in —
    else where `_target` finds it, a skill folder of a tree's node."""
    if row.get("skill_path", "") in (".", "") and is_one(Path(node_dir)):
        return Path(node_dir)
    folder = _target(row, node_dir)
    return folder if folder.is_dir() else folder.parent


def _kinds_under(folder: Path) -> set[str]:
    """The kinds of chain an AIOS folder holds: what its tree's manifest names, and what each skill folder of its own
    is marked as — never one of an AIOS inside it, which is read on its own."""
    found: set[str] = set()
    kinds = {"sc": "skillchain", "cor": "cor", "ac": "ac"}
    for name in ("gba.json", "skilltree.json"):       # a tree's manifest names each node's kind
        f = folder / name
        if f.is_file():
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                nodes = SkillTree.from_manifest(data if "skilltree" in data else {"skilltree": data}).nodes()
            except (ValueError, KeyError, TypeError, AttributeError):          # a file that states no tree
                continue
            found |= {kinds[n.kind] for n in nodes if n.kind in kinds}
    from .aios import _folders                         # the AIOS's own folders: a nested AIOS's chains are its own
    own = WALKED.get().get(os.path.normpath(folder))
    for sub in (own if own is not None else _folders(folder)):
        if (sub / "SKILL.md").is_file():
            k = _skill_kind(sub)
            if k:
                found.add(k)
    return found


class Aios(Detector):
    """A folder that carries a devdir. Its check adds ChainCompiler's own requirements, each a warning: the folder
    is an AIOS without them, and not yet one ChainCompiler made whole."""
    def __init__(self):
        super().__init__(kind="aios", heading="AIOSes", columns=("devdirs",), name="chaincompiler")

    def detect(self, folder: Path):
        from .aios import Folder
        dirs = [d for d in DEVDIRS if (folder / d).is_dir()]
        if not dirs:
            return None
        first = next((l.strip("# ").strip() for l in Folder(folder).claude_md.read_text(encoding="utf-8",
                      errors="replace").splitlines() if l.strip()), "") if Folder(folder).claude_md.is_file() else ""
        return {"name": folder.name, "what_for": first.replace("|", "/"), "skill_path": ".", "devdirs": " ".join(dirs)}

    def check(self, row: dict, node_dir: Path):
        folder = _own_folder(row, node_dir, lambda f: any((f / d).is_dir() for d in DEVDIRS))
        held = _kinds_under(folder)
        need = (("cor", "no-chain-of-reasoning", "it holds no chain of reasoning",
                 "`chaincompiler gba new <domain> <dir> -a \"[FeelTheSoil] ⇒ |SayWhatItLacks|\"` seats one over its chains"),
                ("ac", "no-attention-chain", "it holds no attention chain",
                 "`chaincompiler gba construct <dir> <name> \"[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ |SayWhatItLacks|\"` mints one into its tree"),
                ("skillchain", "no-skillchain", "it holds no skillchain",
                 "`chaincompiler gba new` rolls its chains up into one; `forge-skillchain` composes one by hand"))
        return [Problem(kind=k, detail=d, level="warning", why="ChainCompiler's AIOS is a persona reasoning over "
                        "attention chains, rolled up into a skillchain an agent walks", fix=f)
                for want, k, d, f in need if want not in held]


class _Chain(Detector):
    """A skill folder of one of the chain kinds; its body must carry the chain it was compiled from."""
    marker = ""

    def detect(self, folder: Path):
        if _skill_kind(folder) != self.kind:
            return None
        return {"name": folder.name, "what_for": _what_for(folder).replace("|", "/"),
                "skill_path": "SKILL.md"}

    def check(self, row: dict, node_dir: Path):
        md = _target(row, node_dir)
        md = md / "SKILL.md" if md.is_dir() else md
        skill = _skill(md.parent)
        if skill is not None and "```rune" in skill.content:
            return []
        return [Problem(kind="no-chain", detail="its body holds no ```rune block", file=str(md.name),
                        why="a chain's skill carries the chain it was compiled from, which a reader follows",
                        fix=f"package it again through its door ({self.marker})")]


class ChainOfReasoning(_Chain):
    marker = "`corcc.package`, the `forge-cor` skill"

    def __init__(self):
        super().__init__(kind="cor", heading="Chains of reasoning", name="chaincompiler")


class AttentionChain(_Chain):
    marker = "`accc.package`, the `forge-attention-chain` skill"

    def __init__(self):
        super().__init__(kind="ac", heading="Attention chains", name="chaincompiler")


class Skillchain(Detector):
    """A compiled skillchain: a skill folder with its `chain.json`, whose every step names a skill."""
    def __init__(self):
        super().__init__(kind="skillchain", heading="Skillchains", columns=("steps",), name="chaincompiler")

    def _steps(self, folder: Path):
        data = json.loads((folder / "chain.json").read_text(encoding="utf-8"))
        return data.get("steps", data) if isinstance(data, dict) else data

    def detect(self, folder: Path):
        if _skill_kind(folder) != "skillchain":
            return None
        try:
            n = len(self._steps(folder))
        except (ValueError, TypeError):
            n = 0
        return {"name": folder.name, "what_for": _what_for(folder).replace("|", "/"),
                "skill_path": "SKILL.md", "steps": str(n)}

    def check(self, row: dict, node_dir: Path):
        md = _target(row, node_dir)
        folder = md if md.is_dir() else md.parent
        try:
            steps = self._steps(folder)
        except (OSError, ValueError, TypeError) as exc:
            return [Problem(kind="chain-unreadable", detail=f"`chain.json` does not read: {exc}", file="chain.json",
                            why="the roll-up is compiled from it", fix="compile the chain again (`sccc.package`)")]
        return [] if steps else [Problem(kind="no-steps", detail="`chain.json` names no step", file="chain.json",
                                         why="a skillchain composes skills in order",
                                         fix="compile it from a sequence (`sccc.package`)")]


class Syntax(Detector):
    """A syntax: a folder holding the example chains a language is forged from, one chain a line (`*.ac`)."""
    def __init__(self):
        super().__init__(kind="syntax", heading="Syntaxes", columns=("chains",), name="chaincompiler")

    def _lines(self, folder: Path) -> list[tuple[str, str]]:
        return [(f.name, l.strip()) for f in sorted(folder.glob("*.ac"))
                for l in f.read_text(encoding="utf-8", errors="replace").splitlines()
                if l.strip() and not l.lstrip().startswith("#")]

    def detect(self, folder: Path):
        if not any(folder.glob("*.ac")):
            return None
        return {"name": folder.name, "what_for": "the example chains a language is forged from",
                "skill_path": ".", "chains": str(len(self._lines(folder)))}

    def check(self, row: dict, node_dir: Path):
        folder = _own_folder(row, node_dir, lambda f: any(f.glob("*.ac")))
        bad = [(f, l) for f, l in self._lines(folder) if "⇒" not in l or not re.search(r"\|[^|]+\|\s*$", l)]
        return [Problem(kind="not-a-chain", detail=f"`{l[:60]}` is not `[Focus] ⇒ … ⇒ |Held|`", file=f,
                        why="a language is forged from chains that end in a held focus",
                        fix="write the line as a chain, or remove it") for f, l in bad]


def all_detectors() -> list[Detector]:
    """The five, in the order SkillTree asks them."""
    return [Aios(), Skillchain(), ChainOfReasoning(), AttentionChain(), Syntax()]
