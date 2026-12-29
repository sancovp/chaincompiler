---
name: forge-cor
description: CORCC — forge a chain-of-reasoning persona (NESTS an attention chain); lint + package it.
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with corcc python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with corcc python3`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

A CoR is a SPOKEN paragraph that ends in a decision; it nests a forged AC. CORCC is made FROM ACCC.

```python
import corcc
from corcc.notation import Move, PersonaSpec
spec = PersonaSpec(name='Debugger', moves=(Move('ReproduceIt', ('I made it happen by',)), Move('NameTheCause', ('so the cause is',))), blurb='find the cause')
persona = corcc.forge_persona(spec, db='cc.db')
corcc.package(persona, out_dir='skills',
              description='WHEN a fault is to be found aloud, step by step, down to its cause.')   # → <name>/SKILL.md (inner AC nested inside)
```

**Say when it is wanted.** `package` takes `description=`: a line that begins with WHEN and says at what moment somebody needs it. Without it the page says what it is, and nobody finds it by what they want.

**An agent that works by it**, whenever such work comes: make it with the skill `make-agent`; never write an agent's file by hand.
