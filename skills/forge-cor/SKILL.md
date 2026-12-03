---
name: forge-cor
description: CORCC — forge a chain-of-reasoning persona (NESTS an attention chain); lint + package it.
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** from a plugin install with `uv run --no-project --with corcc==0.7.2 python3` — pipe a block in as `python3 - <<'PY'` … `PY` — and from a clone of the public repository where `./install.sh` ran, with the clone's `python3`.

A CoR is a SPOKEN paragraph that ends in a decision; it nests a forged AC. CORCC is made FROM ACCC.

```python
import corcc
from corcc.notation import Move, PersonaSpec
spec = PersonaSpec(name='Debugger', moves=(Move('Symptom', ()), Move('Repro', ())), blurb='find the cause')
persona = corcc.forge_persona(spec, db='cc.db')
corcc.package(persona, out_dir='skills')   # → <name>/SKILL.md (inner AC nested inside)
```
