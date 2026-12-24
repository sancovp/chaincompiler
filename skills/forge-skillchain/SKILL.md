---
name: forge-skillchain
description: SCCC — forge a skill-chain language — resolve [ac|cor|skill] steps to packages and roll them up.
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with sccc --with chaincompiler-accc --with corcc python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with sccc --with chaincompiler-accc --with corcc python3`.

An SC chains forged AC/CoR/skill steps toward a goal. SCCC is made FROM CORCC+ACCC+chaincompiler. Every step must already be a skill dir in `skills_dir` (or your skills), so this makes its two steps first.

```python
import accc, corcc, sccc
from corcc.notation import Move, PersonaSpec
accc.package('debug', '[Symptom] ⇒ [Repro] ⇒ |Localize|', out_dir='skills')          # the [ac:debug] step
spec = PersonaSpec(name='Debugger', moves=(Move('Symptom', ()), Move('Repro', ())))
corcc.package(corcc.forge_persona(spec, db='cc.db'), out_dir='skills')                  # the [cor:Debugger] step
seq = '[ac:debug] ⇒ [cor:Debugger] ⇒ |ShippedFix|'
sccc.forge('ship', [seq], db='cc.db')
sccc.package('ship', seq, out_dir='dist', skills_dir='skills')   # → rollup <name>/SKILL.md
```
