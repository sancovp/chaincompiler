---
name: forge-cor
description: WHEN something has to be decided, and the reasons are to be heard the same way each time - make a chain of reasoning. It is said aloud as one paragraph that goes through its moves in order and ends in a decision.
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run `chaincompiler`** in the installed plugin as `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chainaios chaincompiler …`, in a clone where `./install.sh` ran, as `chaincompiler …` in the environment it installed into, and in a copy of this skill outside both, as `uvx --from chainaios chaincompiler …`. Below it stands short, as `chaincompiler`.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with corcc python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with corcc python3`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

Take this WHEN something has to be decided, and the reasons are to be heard the same way each time. It is said aloud as one paragraph that goes through its moves in order and ends in a decision.

## Its text

1. `moves`: Write its moves as a chain on one line, each one word that begins with its verb. The last, between bars, is where it decides:
    [HearTheWish] ⇒ [WeighTheRisk] ⇒ |GiveTheAnswer|

2. `name`: `name:` what it is called, small letters and hyphens. `when:` when somebody wants it, a sentence that begins with WHEN. Then a line for each move, a few words it is said with. For example:
    name: lend-or-not
    when: WHEN a neighbour asks to borrow something: decide whether it is lent
    HearTheWish: she asks for
    WeighTheRisk: what could go wrong is
    GiveTheAnswer: so I say

## Make it

Write the text into a file and hand it in. Without `--into` it is only looked at: it says what is wrong, or what is still missing. This one is whole:

```bash
cat > chain_of_reasoning.txt <<'TEXT'
name: lend-or-not
when: WHEN a neighbour asks to borrow something: decide whether it is lent
[HearTheWish] ⇒ [WeighTheRisk] ⇒ |GiveTheAnswer|
HearTheWish: she asks for
WeighTheRisk: what could go wrong is
GiveTheAnswer: so I say
TEXT
chaincompiler make chain_of_reasoning chain_of_reasoning.txt
chaincompiler make chain_of_reasoning chain_of_reasoning.txt --into skills
chaincompiler check skills
```

`chaincompiler how` names everything else that can be made this way.

## In a program of your own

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
