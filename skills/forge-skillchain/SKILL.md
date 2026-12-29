---
name: forge-skillchain
description: SCCC — forge a skill-chain language — resolve [ac|cor|skill] steps to packages and roll them up.
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with sccc --with chaincompiler-accc --with corcc python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with sccc --with chaincompiler-accc --with corcc python3`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

An SC chains forged AC/CoR/skill steps toward a goal. SCCC is made FROM CORCC+ACCC+chaincompiler. Every step must already be a skill dir in `skills_dir` (or your skills), so this makes its two steps first.

```python
import accc, corcc, sccc
from corcc.notation import Move, PersonaSpec
accc.package('debug', '[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|', out_dir='skills')          # the [ac:debug] step
spec = PersonaSpec(name='Debugger', moves=(Move('ReproduceIt', ('I made it happen by',)), Move('NameTheCause', ('so the cause is',))))
corcc.package(corcc.forge_persona(spec, db='cc.db'), out_dir='skills')                  # the [cor:Debugger] step
seq = '[ac:debug] ⇒ [cor:Debugger] ⇒ |ShippedFix|'
sccc.forge('ship', [seq], db='cc.db')
sccc.package('ship', seq, out_dir='dist', skills_dir='skills',
             description='WHEN a reported fault is to be found, mended and sent out.')   # → rollup <name>/SKILL.md
```

**Say when it is wanted.** `package` takes `description=`: a line that begins with WHEN and says at what moment somebody needs it. Without it the page says what it is, and nobody finds it by what they want.

**An agent that works by it**, whenever such work comes: make it with the skill `make-agent`; never write an agent's file by hand.
