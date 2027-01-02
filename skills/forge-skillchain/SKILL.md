---
name: forge-skillchain
description: "WHEN a work goes through several skills, always in the same order - make a skill chain. Skills that are there already, done one after another: one page that says the order."
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run `chaincompiler`** in the installed plugin as `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chainaios chaincompiler …`, in a clone where `./install.sh` ran, as `chaincompiler …` in the environment it installed into, and in a copy of this skill outside both, as `uvx --from chainaios chaincompiler …`. Below it stands short, as `chaincompiler`.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with sccc --with chaincompiler-accc --with corcc python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with sccc --with chaincompiler-accc --with corcc python3`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

Take this WHEN a work goes through several skills, always in the same order. Skills that are there already, done one after another: one page that says the order.

## Its text

1. `sequence`: Write the steps on one line, each its kind and the name of a skill that is there where you work (`where`): `[ac:x]` an attention chain, `[cor:x]` a chain of reasoning, `[skill:x]` any other, `[choice:x]` one of those under that node of an agent's tree. What it comes to stands between bars:
    [ac:look-at-the-plant] ⇒ [cor:lend-or-not] ⇒ |ThePlantIsCaredFor|

2. `name`: `name:` what it is called, small letters and hyphens. `when:` when somebody wants it, a sentence that begins with WHEN. Is it a part of a bigger chain, its `when:` says so: `WHEN <that chain> comes to this step`.

Each step has to be a skill that is there already, so here the two are made first.

## Make it

Write the text into a file and hand it in. Without `--into` it is only looked at: it says what is wrong, or what is still missing. This one is whole:

```bash
cat > attention_chain.txt <<'TEXT'
name: look-at-the-plant
when: WHEN a house plant wilts: find out what it lacks
[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|
TEXT
chaincompiler make attention_chain attention_chain.txt --into skills
cat > chain_of_reasoning.txt <<'TEXT'
name: lend-or-not
when: WHEN a neighbour asks to borrow something: decide whether it is lent
[HearTheWish] ⇒ [WeighTheRisk] ⇒ |GiveTheAnswer|
HearTheWish: she asks for
WeighTheRisk: what could go wrong is
GiveTheAnswer: so I say
TEXT
chaincompiler make chain_of_reasoning chain_of_reasoning.txt --into skills
cat > skill_chain.txt <<'TEXT'
name: care-for-the-plant
when: WHEN a plant is brought in: look at it, then decide
[ac:look-at-the-plant] ⇒ [cor:lend-or-not] ⇒ |ThePlantIsCaredFor|
TEXT
chaincompiler make skill_chain skill_chain.txt
chaincompiler make skill_chain skill_chain.txt --into skills
chaincompiler check skills
```

`chaincompiler how` names everything else that can be made this way.

## In a program of your own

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
