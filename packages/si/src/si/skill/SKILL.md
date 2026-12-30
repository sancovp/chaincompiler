---
name: self-interpreter
description: Walk, search and read trees of skills, and list the agents made on this machine. Use WHEN a skill or an agent made with ChainCompiler has to be found.
---

# The navigator

It moves among what is made, and builds nothing. As an MCP server: `python -m si.server` (the command `si-server`).

- `si_aioses()` — every agent made on this machine, so no folder has to be known beforehand.
- `si_reachable(root_dir, root_name)` / `si_walk(...)` — every skill of a tree, from its root down.
- `si_search(root_dir, query)` — search a tree, in ordinary words.
- `si_read_skill(root_dir, skill)` — one skill's text, by its name.

In Python the same: `from si import walk, reachable, read_skill`.
