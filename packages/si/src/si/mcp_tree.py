"""Turn a skill tree (or exchange master) into an MCP server.

`build_tree_server` makes a FastMCP server that exposes a materialized tree's
skills as tools (list / read / walk). `tree_to_mcp` writes a tiny launcher so any
tree or master becomes a runnable MCP — that's "make trees and masters into MCPs".
"""
from __future__ import annotations

import os
from pathlib import Path

from chaincompiler import refuse_others
from chaincompiler.standing import place_texts

from . import runtime


def build_tree_server(root_dir: str | Path, root_name: str, *, name: str | None = None):
    """A FastMCP server exposing the tree's skills. (Run with .run() for stdio.) Fails with an error naming the
    folder when no tree's root is there, so a moved copy never serves an empty tree in silence."""
    from fastmcp import FastMCP

    root_md = runtime._skill_md(Path(root_dir), root_name)
    if not root_md.is_file():
        raise FileNotFoundError(f"no skill tree here: {root_md} is missing — this launcher serves the tree in the "
                                f"folder it sits in")
    root_dir = str(root_dir)
    server = FastMCP(name or f"skilltree:{root_name}")

    @server.tool()
    def list_skills() -> list[str]:
        """List every skill reachable from this tree's root."""
        return runtime.reachable(root_dir, root_name)

    @server.tool()
    def read_skill(skill: str) -> str:
        """Return the body of a skill in this tree by name."""
        body = runtime.read_skill(root_dir, skill)
        return body if body is not None else f"(no skill named {skill!r} in this tree)"

    @server.tool()
    def walk() -> dict:
        """Return the full tree, traversed by following its breadcrumbs."""
        return runtime.walk(root_dir, root_name)

    return server


_LAUNCHER = '''#!/usr/bin/env python3
# skill tree {name!r}, root {root!r} — the names sit in this comment as their repr, never inside a string literal
"""Auto-generated MCP launcher for one skill tree."""
from si.mcp_tree import build_tree_server

if __name__ == "__main__":
    build_tree_server({root_dir!r}, {root!r}, name={name!r}).run()
'''


_LAUNCHER_HERE = '''#!/usr/bin/env python3
# skill tree {name!r}, root {root!r} — the names sit in this comment as their repr, never inside a string literal
"""Auto-generated MCP launcher for one skill tree: it serves the tree in the folder it sits in."""
from pathlib import Path

from si.mcp_tree import build_tree_server

if __name__ == "__main__":
    build_tree_server(Path(__file__).resolve().parent / {rel!r}, {root!r}, name={name!r}).run()
'''


def launcher_here(root_dir: str | Path, root_name: str, out: str | Path, *, name: str) -> str:
    """The text of a launcher at `out` that finds the tree from where its own file sits."""
    rel = os.path.relpath(Path(root_dir).resolve(), Path(out).resolve().parent)
    return _LAUNCHER_HERE.format(rel=rel, root=root_name, name=name)


def tree_to_mcp(root_dir: str | Path, root_name: str, out_path: str | Path,
                *, name: str | None = None, relative: bool = False) -> Path:
    """Write a runnable MCP launcher that serves this tree/master. Returns its path. With `relative`, the launcher
    finds the tree from where its own file sits, so the folder holding both can be moved or cloned. One that
    stands there and was changed by hand is refused."""
    out = Path(out_path)
    refuse_others([out], lambda file: "build_tree_server(" in file.read_text(encoding="utf-8", errors="replace"),
                  instead="Name another file")
    label = name or f"skilltree:{root_name}"
    text = launcher_here(root_dir, root_name, out, name=label) if relative else _LAUNCHER.format(
        root_dir=str(Path(root_dir).resolve()), root=root_name, name=label)
    place_texts(out.parent, {out.name: text}, by=out.name.lstrip("."))
    return out
