"""The metadata gate — every skill of a folder holds the metadata a skill must (DESIGN.md §15, Skill OS).

What it checks is what a skill loader and a tree both rely on: frontmatter that parses to a `name` and a
`description`; a name Claude Code accepts (lowercase letters, digits and hyphens, 64 characters at most), equal to its
folder's name — a tree's coordinate (`0.1-`) left off both; a description that is there and is 1024 characters at
most; and, where a skill states a `domain` or a `subdomain` and sits in a materialized tree, that they are the tree's
own: its `domain` the tree root's name, its `subdomain` its parent node's. It reads and reports; it changes nothing.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml
from skilltree import Skill

NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
COORD = re.compile(r"^0(?:\.\d+)*-")          # a tree's coordinates start at its root, `0`
MAX_NAME, MAX_DESCRIPTION = 64, 1024


def loader_frontmatter(skill: Skill) -> dict | None:
    """A skill's frontmatter as Claude Code's loader reads it: the block SkillTree's skill type finds — a file saved
    with Windows line ends, and a closing line that ends the file, included — read as YAML; None when there is none or
    it is no mapping. The type finds the fields; YAML judges what the loader judges."""
    if not skill.has_frontmatter:
        return None
    text = skill.text()
    block = text[:len(text) - len(skill.body)].splitlines(keepends=True)[1:-1]
    try:
        fm = yaml.safe_load("".join(block))
    except yaml.YAMLError:
        return None
    return fm if isinstance(fm, dict) else None


def _frontmatter(path: Path) -> dict | None:
    return loader_frontmatter(Skill.read(path.parent, errors="replace"))


def _tree_places(root: Path) -> dict[Path, tuple[str, str | None]]:
    """For every node of every materialized tree under `root`: its folder → (the tree root's name, its parent's)."""
    places: dict[Path, tuple[str, str | None]] = {}
    for manifest in root.rglob("skilltree.json"):
        try:
            tree = json.loads(manifest.read_text(encoding="utf-8")).get("skilltree")
        except ValueError:
            continue
        if not isinstance(tree, dict) or "coord" not in tree:
            continue

        def walk(node: dict, node_dir: Path, parent: str | None) -> None:
            folder = node_dir / ".claude" / "skills" / f"{node['coord']}-{node['name']}"
            places[folder.resolve()] = (tree["name"], parent)
            for child in node.get("children", []):
                if "coord" in child:
                    walk(child, node_dir / child["name"], node["name"])

        walk(tree, manifest.parent, None)
    return places


def check_metadata(root: str | Path) -> list[dict]:
    """Every finding under `root`, each `{"skill": <its path>, "finding": <what is wrong and what it must be>}`."""
    root = Path(root).resolve()
    places = _tree_places(root)
    findings: list[dict] = []

    def find(path: Path, what: str) -> None:
        findings.append({"skill": path.relative_to(root).as_posix(), "finding": what})

    for path in sorted(root.rglob("SKILL.md")):
        fm = _frontmatter(path)
        if fm is None:
            find(path, "its frontmatter does not parse to a mapping: write `name:` and `description:` between two "
                       "`---` lines, the description quoted when it holds a colon")
            continue
        name, description = fm.get("name"), fm.get("description")
        folder = path.parent.name
        if not isinstance(name, str) or not name:
            find(path, "it has no `name`")
        else:
            bare = COORD.sub("", name)
            if not NAME.match(bare):
                find(path, f"its name '{name}' is not lowercase letters, digits and hyphens")
            if len(bare) > MAX_NAME:
                find(path, f"its name is {len(bare)} characters; {MAX_NAME} at most")
            if COORD.sub("", folder) != bare:
                find(path, f"its name '{name}' is not its folder's name '{folder}'")
        if not isinstance(description, str) or not description.strip():
            find(path, "it has no `description`")
        elif len(description) > MAX_DESCRIPTION:
            find(path, f"its description is {len(description)} characters; {MAX_DESCRIPTION} at most")
        place = places.get(path.parent.resolve())
        if place:
            tree_root, parent = place
            if "domain" in fm and fm["domain"] != tree_root:
                find(path, f"its domain '{fm['domain']}' is not its tree's root, '{tree_root}'")
            if "subdomain" in fm and parent is not None and fm["subdomain"] != parent:
                find(path, f"its subdomain '{fm['subdomain']}' is not its parent node, '{parent}'")
    return findings
