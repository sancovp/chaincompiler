"""tree.py — a tree built from source folders, the door any instance uses (DESIGN.md §17).

An instance keeps skills as folders it writes by hand or ships; `build_tree` roots them into one SkillTree — a root
node over named children, each child's description read from its own `SKILL.md` through SkillTree's skill type —
materializes it with coordinates into a target folder, and refuses a tree SkillTree's gate finds a violation in. A
source named by a relative path is kept relative in the tree's manifest, so the tree rebuilds wherever the sources sit
beside it in the same layout.
"""
from __future__ import annotations

from pathlib import Path

from chaincompiler import refuse_taken
from chaincompiler.skillpack import place_tree
from skilltree import Skill, SkillTree, TreeNode, walkable

from .order import Order, arrange


def build_tree(name: str, description: str, sources: list[tuple[str, str | Path]], target: str | Path, *,
               kind: str = "sc", order: Order | None = None) -> dict:
    """Root the skill folders `sources` — `(child name, its folder)`, in the order given — under a node `name` and
    materialize the tree, coordinate-addressed, into `target`. A relative source is read from the current folder and
    kept relative in the manifest. `order` says what each child is a part of (`order.read`); without one they stand
    beside each other, as given. Raises `ValueError` naming a source that holds no skill or no description, and the
    violations of a tree that cannot be walked. Returns the root's name, its children and the target."""
    children = []
    for child, folder in sources:
        if not (Path(folder) / "SKILL.md").is_file():
            raise ValueError(f"the source {folder} of {child!r} holds no SKILL.md")
        about = Skill.read(folder).description
        if not about:
            raise ValueError(f"the source {folder} of {child!r} states no description")
        children.append(TreeNode(child, "skill", skill_src=str(folder), description=about))
    root = TreeNode(name, kind, description=description, children=children)
    if order:
        if sorted(order.skills) != sorted(child.name for child in children):
            raise ValueError(f"the order speaks of {', '.join(sorted(order.skills))}, and the tree is to hold {', '.join(sorted(c.name for c in children))}")
        arrange(root, {child.name: child for child in children}, order)
    target = Path(target)
    if not (target / "skilltree.json").is_file():
        refuse_taken(target, "A tree is written into a folder of its own: name another")
    place_tree(SkillTree(root), target, coords=True)
    violations = walkable(target)
    if violations:
        raise ValueError(f"the tree {name!r} cannot be walked: {[str(v) for v in violations]}")
    return {"root": name, "children": [c for c, _ in sources], "target": str(target)}
