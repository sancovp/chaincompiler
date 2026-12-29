---
name: big-generator
description: Roll the per-chain-type generators (AC/CoR/SC) into ONE callable that renders a chain sequence.
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** from a plugin install with `uv run --no-project --with "agent-prompt-engineering>=0.3.0" python3` — write the block to a file in your project and give it that file's path — and from a clone of the public repository where `./install.sh` ran, with the clone's `python3`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

Give a template-sequence of chains (`(kind, spec)`, kind ∈ {ac, cor, sc}); get ONE callable that renders them into one prompt (a MetaStack of the chain blocks).

```python
from prompt_engineering import big_generator
gen = big_generator([
    ('ac',  {'foci': ['NameTheSymptom','ReproduceIt'], 'held': 'LocateTheFault'}),
    ('cor', {'name': 'Debugger', 'foci': ['NameTheSymptom','ReproduceIt'], 'held': 'NameTheRootCause', 'decision': 'the fix'}),
])
gen()   # → the composed prompt
```

**An agent that works by it**, whenever such work comes: make it with the skill `make-agent`; never write an agent's file by hand.
