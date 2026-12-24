"""Stamp an instance of ChainCompiler from a skill tree (DESIGN.md §0 · §14).

What is stamped is a folder another person fills and runs as their own: the tree, a marketplace registry that lists
it, a tool-server launcher that finds the tree from where the folder sits, and ChainCompiler itself by requirement —
the library, the build tool and the agent slot's commands come with `chaincompiler-si` at this release, which
`requirements.txt` pins and `.mcp.json` runs through uv. When the parent is a registry on disk, the instance is
registered in it as a child.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ccmarket import new_registry, publish, register_child
from skilltree import SkillTree, Violation, materialize
from skilltree import validate as validate_tree

from . import __version__
from .mcp_tree import tree_to_mcp

_NODE_README = """# {name} — an instance of ChainCompiler

A skill tree with ChainCompiler beside it, registered under `{parent}`.

- **Walk it** — start at `.claude/skills/{root}/SKILL.md` and Read each breadcrumb to descend.
- **Serve it** — `python serve_mcp.py` serves this tree's skills as tools, from wherever this folder sits.
- **Build in it** — `.mcp.json` registers ChainCompiler's build tool (`si-build-server`) and its navigator
  (`si-server`), each run from PyPI through uv at the release `requirements.txt` pins; `pip install -r
  requirements.txt` installs the same library, with the `chaincompiler` command (`chaincompiler gba new` makes an
  agent here, `chaincompiler agent seat` and `chaincompiler agent call` seat and call it).
- **Marketplace** — `registry.json` lists what this instance holds; `ccmarket registry publish` adds to it.
"""


def scaffold_repo(name: str, tree: SkillTree | str | Path, out_dir: str | Path,
                  *, parent: str | None = None) -> Path:
    """Stamp an instance at <out_dir>/<name>. `parent` is a parent registry's file, in which the instance is
    registered as a child, or that registry's name, recorded as the instance's parent. Returns the folder.
    A repository reference or a file that is not there is refused (`ValueError`), before anything is written: a
    marketplace admits a child only when the child names it by its own name (`ccmarket.validate_federation`)."""
    if parent and not Path(parent).is_file() and re.search(r"[:/\\]|\.json$", str(parent)):
        raise ValueError(f"the parent {parent!r} is neither a registry's file nor a registry's name: give the path of "
                         f"the parent's registry.json, or the `name` it states")
    if isinstance(tree, (str, Path)):
        tree = SkillTree.load(tree)
    repo = Path(out_dir) / name
    repo.mkdir(parents=True, exist_ok=True)

    materialize(tree, repo)                      # the instance's skill tree (breadcrumbs)
    root = tree.root.name

    parent_file = Path(parent) if parent and Path(parent).is_file() else None
    parent_name = json.loads(parent_file.read_text(encoding="utf-8")).get("name") if parent_file else parent
    reg = repo / "registry.json"
    reg.write_text(json.dumps(new_registry(name, parent_name), indent=2) + "\n", encoding="utf-8")
    publish(reg, root, "skilltree.json", kind="tree", repo=".", by=name)

    tree_to_mcp(repo, root, repo / "serve_mcp.py", name=f"node:{name}", relative=True)   # finds its tree from here
    (repo / "requirements.txt").write_text(f"chaincompiler-si=={__version__}\n", encoding="utf-8")
    uvx = lambda command: {"command": "uvx", "args": ["--from", f"chaincompiler-si=={__version__}", command]}
    (repo / ".mcp.json").write_text(json.dumps({"mcpServers": {
        "self-interpreter": uvx("si-server"), "self-interpreter-build": uvx("si-build-server")}}, indent=2) + "\n",
        encoding="utf-8")
    (repo / "README.md").write_text(
        _NODE_README.format(name=name, parent=parent_name or "(root)", root=root), encoding="utf-8")
    if parent_file is not None:                  # registered with its parent
        held = json.loads(parent_file.read_text(encoding="utf-8")).get("entries", [])
        if not any(e.get("name") == name and e.get("kind") == "registry" for e in held):
            register_child(parent_file, name, str(repo.resolve()), by=name)
    return repo


def validate_node(repo: str | Path) -> list[Violation]:
    """Validate a stamped instance: the tree, the registry, the launcher, and ChainCompiler's requirement."""
    repo = Path(repo)
    out = list(validate_tree(repo))
    reg = repo / "registry.json"
    if not reg.is_file():
        out.append(Violation("error", repo.name, "missing registry.json"))
    else:
        try:
            data = json.loads(reg.read_text(encoding="utf-8"))
            if "parent" not in data or "entries" not in data:
                out.append(Violation("error", repo.name, "registry.json missing parent/entries"))
        except json.JSONDecodeError:
            out.append(Violation("error", repo.name, "registry.json is not valid JSON"))
    for needed in ("serve_mcp.py", "requirements.txt", ".mcp.json"):
        if not (repo / needed).is_file():
            out.append(Violation("error", repo.name, f"missing {needed}"))
    return out
