"""The execute arm — walk a SkillTree by following its Read-breadcrumbs.

This is what "running" a tree means: start at the root SKILL.md, parse the
breadcrumb paths, and recurse. No new mechanism — the same breadcrumbs the
validator checks are the ones the runtime follows. (The breadcrumb verb is the
Read tool, not `cat`; the path is what we follow.)
"""
from __future__ import annotations

from pathlib import Path
import re

from skilltree import Skill

_CRUMB = re.compile(r"`([^`]+/SKILL\.md)`")     # the backticked SKILL.md path, verb-agnostic
_COORD = re.compile(r"^0(?:\.\d+)*-")            # a coordinate-addressed folder, `0.1-<name>`: coordinates start at 0


def _named(folder: str, name: str) -> bool:
    """Whether a skill's folder is `name`'s, its coordinate left off."""
    return _COORD.sub("", folder) == name


def _skill_md(node_dir: Path, name: str) -> Path:
    """Where the skill `name` of a node's folder is: the folder of that name, else the one of that name at a
    coordinate, as a coordinate-addressed tree writes it."""
    skills = Path(node_dir) / ".claude" / "skills"
    plain = skills / name / "SKILL.md"
    if plain.is_file() or not skills.is_dir():
        return plain
    return next((d / "SKILL.md" for d in sorted(skills.iterdir()) if _named(d.name, name)), plain)


def _content(md: Path) -> str:
    """A skill's text after its frontmatter, read through SkillTree's skill type."""
    return Skill.read(md.parent).content.strip()


def _walk_md(md: Path) -> dict:
    node = {"name": md.parent.name, "skill": str(md), "children": []}
    if not md.is_file():
        node["error"] = "missing"
        return node
    node_dir = md.parents[3]          # <node>/.claude/skills/<name>/SKILL.md → <node>
    for p in _CRUMB.findall(md.read_text(encoding="utf-8")):
        child = Path(p)
        if not child.is_absolute():       # a portable crumb is relative to the node's folder
            child = node_dir / child      # (SkillTree ≥0.4.0); a localized one is absolute
        node["children"].append(_walk_md(child))
    return node


def walk(root_dir: str | Path, root_name: str) -> dict:
    """Traverse the tree from its root by following breadcrumbs. Returns a nested dict. The root is found by its name
    with or without its coordinate."""
    return _walk_md(_skill_md(Path(root_dir), root_name))


def reachable(root_dir: str | Path, root_name: str) -> list[str]:
    """Flat list of every skill name reachable from the root (the execute frontier)."""
    out: list[str] = []
    def rec(n):
        out.append(n["name"])
        for c in n["children"]:
            rec(c)
    rec(walk(root_dir, root_name))
    return out


def read_skill(root_dir: str | Path, name: str) -> str | None:
    """Search the tree for a skill by name; return its body (the search arm). A coordinate-addressed
    tree names each skill's folder `<coord>-<name>`; the name matches with or without the coordinate, a folder of
    exactly that name first."""
    found = sorted(Path(root_dir).rglob("SKILL.md"))
    return next((_content(md) for match in (str.__eq__, _named) for md in found if match(md.parent.name, name)), None)
