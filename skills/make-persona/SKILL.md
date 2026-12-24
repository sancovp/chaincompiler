---
name: make-persona
description: Generate a full persona prompt from a small spec (block types + a chain-of-reasoning DSL block).
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** from a plugin install with `uv run --no-project --with "agent-prompt-engineering>=0.3.0" python3` — write the block to a file in your project and give it that file's path — and from a clone of the public repository where `./install.sh` ran, with the clone's `python3`.

One call → a complete persona prompt, deterministically.

```python
from prompt_engineering import make_persona
make_persona({
    'name': 'Ada', 'role': 'a senior debugger',
    'reasoning': {'foci': ['Symptom','Repro','Bisect'], 'held': 'RootCause', 'decision': 'the minimal fix'},
    'rules': ['Reproduce before theorizing.'], 'output': 'A markdown report.',
})
```

`reasoning` becomes a ChainOfReasoning block that NESTS an attention chain.
