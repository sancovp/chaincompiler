"""The navigator — the moving half of the self-interpreter, as an MCP server (DESIGN.md §14).

It moves over trees that are already made, and builds nothing:
  - si_walk(root_dir, root_name)      traverse a materialized tree
  - si_reachable(root_dir, root_name) list reachable skills
  - si_read_skill(root_dir, skill)    fetch a skill body by name
  - si_search(root_dir, query)        BM25 over a tree, optionally coordinate-scoped
  - si_aioses(query)                  the record of every AIOS made on this machine

This is the server the ChainCompiler plugin registers, at the user's own agent. The building half — running a chain
program, turning a tree into a tool server, stamping an instance — is `si.build_server`, the maker agent's own tool.

Run:  python -m si.server   (or the `si-server` console script)

The tool functions stay plain callables (registered, not rebound) so they are usable directly and in tests.
"""
from __future__ import annotations

import re

from fastmcp import FastMCP

from . import __version__, runtime

# the release is the server's version, so its answer to `initialize` names the release — what the plugin's launcher
# answers for it — and never the `fastmcp` it runs on, whose every release would change it
mcp = FastMCP("self-interpreter", version=__version__)


def si_walk(root_dir: str, root_name: str) -> dict:
    """Traverse a materialized skill tree by following its breadcrumbs."""
    return runtime.walk(root_dir, root_name)


def si_reachable(root_dir: str, root_name: str) -> list[str]:
    """List every skill reachable from a tree's root."""
    return runtime.reachable(root_dir, root_name)


def si_read_skill(root_dir: str, skill: str) -> str:
    """Search a tree for a skill by name and return its body."""
    body = runtime.read_skill(root_dir, skill)
    return body if body is not None else f"(no skill named {skill!r})"


def si_search(root_dir: str, query: str, scope_coord: str | None = None, limit: int = 10) -> list[dict]:
    """Search the skill tree (BM25), optionally scoped to a coordinate subtree (e.g. '0.1'). This door sends SkillTree
    the query's words alone, lowercased, and answers a query with no word with nothing."""
    words = re.findall(r"\w+", query.lower())
    if not words:
        return []
    from skilltree import search_tree
    return search_tree(root_dir, " ".join(words), scope_coord=scope_coord, limit=limit)


def si_aioses(query: str | None = None) -> list[dict]:
    """Every AIOS made on this machine that the record holds — its name, its domain and its folder — so a caller
    need not know a tree's folder beforehand. `query` keeps the ones whose name or domain holds it."""
    from chainaios.record import list_aioses
    return list_aioses(query)


# Register as MCP tools without rebinding the names (keep them plain callables).
for _fn in (si_walk, si_reachable, si_read_skill, si_search, si_aioses):
    mcp.tool()(_fn)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
