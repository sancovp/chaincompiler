"""What a maker here asks of a tree it made is whether a model can walk it (`skilltree.walkable`). From 2.0.0 on SkillTree's `validate` asks its
author for more, what each way means, and a maker that asked that would call every tree it makes broken (`DESIGN.md` §10)."""
import ast
from pathlib import Path

PACKAGES = Path(__file__).resolve().parents[2]
# the chain dialect hands SkillTree's own word on to the programs written in it, beside `walkable`
HANDS_ON = {"si/src/si/interp.py"}


def asks_all(text: str) -> bool:
    """Whether a module takes SkillTree's `validate` or `is_valid`, by its import or by its name."""
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "skilltree" and {"validate", "is_valid"} & {n.name for n in node.names}:
            return True
        if isinstance(node, ast.Attribute) and node.attr in ("validate", "is_valid") and getattr(node.value, "id", "") == "skilltree":
            return True
    return False


def test_no_package_asks_a_tree_for_more():
    asking = {p.relative_to(PACKAGES).as_posix() for p in PACKAGES.glob("*/src/**/*.py") if asks_all(p.read_text(encoding="utf-8"))}
    assert asking == HANDS_ON


def test_one_that_does_is_seen():
    assert asks_all("from skilltree import SkillTree, validate") and asks_all("import skilltree\nskilltree.is_valid('x')")
    assert not asks_all("from skilltree import walkable\nfrom .validate import validate")
