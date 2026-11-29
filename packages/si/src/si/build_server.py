"""The build tool — the building half of the self-interpreter, as an MCP server (DESIGN.md §14).

It builds inside an AIOS that is being made, so it is the maker agent's own tool, registered in that agent's
sessions and in no host's:
  - si_interpret(source)                  run a chain-dialect program
  - si_tree_to_mcp(root_dir, name, out)   turn a tree into a runnable tool-server launcher
  - si_scaffold_repo(name, tree, out_dir) stamp an instance of ChainCompiler from a tree

Run:  python -m si.build_server   (or the `si-build-server` console script)

⚠ `si_interpret` executes arbitrary Python with the permissions of the process running the server: run only programs
you trust.
"""
from __future__ import annotations

from fastmcp import FastMCP

from . import __version__
from .interp import interpret
from .mcp_tree import tree_to_mcp
from .scaffold import scaffold_repo

mcp = FastMCP("self-interpreter-build", version=__version__)


def si_interpret(source: str) -> str:
    """Interpret a ChainCompiler chain-dialect program; returns repr(result)."""
    return repr(interpret(source))


def si_tree_to_mcp(root_dir: str, root_name: str, out_path: str) -> str:
    """Turn a skill tree (or an exchange's master) into a runnable tool-server launcher."""
    return str(tree_to_mcp(root_dir, root_name, out_path))


def si_scaffold_repo(name: str, tree: str, out_dir: str, parent: str | None = None) -> str:
    """Stamp an instance of ChainCompiler at <out_dir>/<name> from a tree's manifest, registered under `parent`."""
    return str(scaffold_repo(name, tree, out_dir, parent=parent))


for _fn in (si_interpret, si_tree_to_mcp, si_scaffold_repo):
    mcp.tool()(_fn)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
