---
name: persona-generator
description: A named persona from a ROLE-intro block + a chain sequence; XML by default, or markdown mode.
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** from a plugin install with `uv run --no-project --with "agent-prompt-engineering>=0.3.0" python3` — write the block to a file in your project and give it that file's path — and from a clone of the public repository where `./install.sh` ran, with the clone's `python3`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

Subclass of the big generator: a system-prompt name + a ROLE-intro block wrapping the chains.

```python
from prompt_engineering import persona_generator
gen = persona_generator('Ada the Debugger',
    [('ac', {'foci': ['NameTheSymptom','ReproduceIt'], 'held': 'LocateTheFault'})],
    role='a senior debugger',
    fields={'mission': 'find the root cause', 'law': 'reproduce before theorizing'},
    mode='xml')        # default: <role name=…><mission>…</mission> … </role>
gen()
```

`mode='markdown'` → a `# {name}` heading + a `You are …` role line, then the chains.

**From a persona to its agent.** To have somebody who works as this persona, save the text as `role.md` and make the agent with the skill `make-agent`; never write an agent's file by hand.
