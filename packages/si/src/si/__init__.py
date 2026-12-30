"""si — the navigator over what is made with ChainCompiler, and a tree handed on (DESIGN.md §14).

An MCP server (`si.server`) that walks, searches and reads skill trees and lists every AIOS made on this machine; the same as Python functions;
and what writes a tool server's launcher for a tree and stamps an instance of ChainCompiler from one. It builds no chain and runs no program.
"""
from __future__ import annotations

__version__ = "0.8.22"

from .mcp_tree import build_tree_server, tree_to_mcp
from .runtime import reachable, read_skill, walk
from .scaffold import scaffold_repo, validate_node

__all__ = [
    "walk", "reachable", "read_skill",
    "build_tree_server", "tree_to_mcp", "scaffold_repo", "validate_node", "__version__",
]
