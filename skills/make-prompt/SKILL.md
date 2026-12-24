---
name: make-prompt
description: Compose a prompt as a MetaStack of RenderablePiece blocks (deterministic data → prompt).
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** from a plugin install with `uv run --no-project --with "agent-prompt-engineering>=0.3.0" python3` — write the block to a file in your project and give it that file's path — and from a clone of the public repository where `./install.sh` ran, with the clone's `python3`.

Build a prompt from blocks — the foundation move (every prompt IS a MetaStack of RenderablePieces).

```python
from prompt_engineering import Role, BulletList, render_prompt
render_prompt(
    Role(role='a senior code reviewer', mission='find correctness bugs'),
    BulletList(title='Rules', items=['Cite file:line.', 'Never invent an API.']),
)
```

Blocks: Text, Heading, Section, Role, BulletList, KeyValue, Fenced, Template, Group. Declarative form: `{"type": "Role", "role": "..."}` via `block_from_dict`. Same blocks → same prompt.
