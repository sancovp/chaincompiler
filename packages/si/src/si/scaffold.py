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
from chaincompiler import refuse_taken
from chaincompiler.skillpack import place_tree
from skilltree import SkillTree, Violation, walkable

from . import __version__
from .mcp_tree import launcher_here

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
    ours = repo / "serve_mcp.py"                 # an instance stamped before is stamped again in its place
    if not (ours.is_file() and "build_tree_server(" in ours.read_text(encoding="utf-8", errors="replace")):
        refuse_taken(repo, "An instance is a folder of its own: give it another name")
    repo.mkdir(parents=True, exist_ok=True)

    root = tree.root.name

    parent_file = Path(parent) if parent and Path(parent).is_file() else None
    parent_name = json.loads(parent_file.read_text(encoding="utf-8")).get("name") if parent_file else parent
    uvx = lambda command: {"command": "uvx", "args": ["--from", f"chaincompiler-si=={__version__}", command]}
    place_tree(tree, repo, {                                    # the instance's skill tree (breadcrumbs), and what goes with it
        "serve_mcp.py": launcher_here(repo, root, repo / "serve_mcp.py", name=f"node:{name}"),       # finds its tree from here
        "requirements.txt": f"chaincompiler-si=={__version__}\n",
        ".mcp.json": json.dumps({"mcpServers": {
            "self-interpreter": uvx("si-server"), "self-interpreter-build": uvx("si-build-server")}}, indent=2) + "\n",
        "README.md": _NODE_README.format(name=name, parent=parent_name or "(root)", root=root)})
    reg = repo / "registry.json"
    if not reg.exists():                                        # what was entered in it since stays
        reg.write_text(json.dumps(new_registry(name, parent_name), indent=2) + "\n", encoding="utf-8")
    elif parent_name:
        held = json.loads(reg.read_text(encoding="utf-8"))
        reg.write_text(json.dumps({**held, "parent": parent_name}, indent=2) + "\n", encoding="utf-8")
    publish(reg, root, "skilltree.json", kind="tree", repo=".", by=name)

    if parent_file is not None:                  # registered with its parent
        held = json.loads(parent_file.read_text(encoding="utf-8")).get("entries", [])
        if not any(e.get("name") == name and e.get("kind") == "registry" for e in held):
            register_child(parent_file, name, str(repo.resolve()), by=name)
    return repo


def validate_node(repo: str | Path) -> list[Violation]:
    """Validate a stamped instance: whether its tree can be walked, the registry, the launcher, and ChainCompiler's requirement."""
    repo = Path(repo)
    out = list(walkable(repo))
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


def main(argv: list[str] | None = None) -> int:
    """`si-stamp NAME TREE [--out DIR] [--parent REGISTRY]`: stamp an instance from a tree and check it."""
    import argparse
    import sys
    ap = argparse.ArgumentParser(prog="si-stamp", description="Stamp an instance of ChainCompiler from a skill tree: a "
                                 "folder of its own that somebody else fills.")
    ap.add_argument("name")
    ap.add_argument("tree", help="a tree's folder, an agent's among them, or its manifest")
    ap.add_argument("--out", default=".", help="the folder the instance's folder is made in (default: here)")
    ap.add_argument("--parent", default=None, help="the registry it is registered under: its file, or its name")
    a = ap.parse_args(argv)
    tree = Path(a.tree) / "skilltree.json" if Path(a.tree).is_dir() else Path(a.tree)
    try:
        if (Path(a.out) / a.name).exists():
            raise FileExistsError(f"{Path(a.out) / a.name} is there already, and nothing is written over it")
        repo = scaffold_repo(a.name, tree, a.out, parent=a.parent)
    except (ValueError, OSError) as exc:
        print(f"si-stamp: {exc}", file=sys.stderr)
        return 1
    found = validate_node(repo)
    for violation in found:
        print(f"  {violation}")
    print(f"{repo}: {len(found)} violation(s)")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
