---
name: self-interpreter
description: Run ChainCompiler chain-dialect programs and turn skill trees into MCPs. Use to forge languages, build/walk skill trees, or execute a cognition chain.
---

# Self-Interpreter (SI)

The SI runs the **chain dialect** — a Python dialect whose vocabulary is the
ChainCompiler primitives (`forge_ac`, `forge_cor`, `forge_sc`, `construct_language`,
`SkillTree`, `TreeNode`, `materialize`, `walk`, `build_exchange`, `tree_to_mcp`, …).
It defers to native Python for everything else.

## As an MCP

Two servers. The navigator, `python -m si.server` (the command `si-server`):

- `si_walk(root_dir, root_name)` / `si_reachable(...)` — traverse a skill tree.
- `si_read_skill(root_dir, skill)` — fetch a skill body by name.
- `si_search(root_dir, query)` — search a tree.
- `si_aioses()` — every agent made on this machine, so no folder has to be known beforehand.

The build tool, `python -m si.build_server` (the command `si-build-server`), for the maker agent's own sessions:

- `si_interpret(source)` — run a chain-dialect program; returns `repr(result)`.
- `si_tree_to_mcp(root_dir, root_name, out)` — turn a tree/master into its own MCP. It names the tree by its whole path on your computer: before the file goes to anybody, write it with `tree_to_mcp(…, relative=True)`, in `si_interpret`.
- `si_scaffold_repo(...)` — stamp an instance from a tree.

## Example program

```python
tree = SkillTree(TreeNode("root", "sc", children=[TreeNode("a", "ac"), TreeNode("b", "cor")]))
materialize(tree, OUT, in_place=True)     # OUT: a folder of the tree's own; without in_place all that stands in it is deleted
result = reachable(OUT, "root")     # the execute arm: walk the tree
```
