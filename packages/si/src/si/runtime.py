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
_COORD = re.compile(r"^\d+(?:\.\d+)*-")         # a coordinate-addressed folder: `0.1-<name>`


def _skill_md(node_dir: Path, name: str) -> Path:
    return Path(node_dir) / ".claude" / "skills" / name / "SKILL.md"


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
    """Traverse the tree from its root by following breadcrumbs. Returns a nested dict."""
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
    tree names each skill's folder `<coord>-<name>`; the name matches with or without the coordinate."""
    for md in Path(root_dir).rglob("SKILL.md"):
        folder = md.parent.name
        if folder == name or _COORD.sub("", folder) == name:
            return _content(md)
    return None
