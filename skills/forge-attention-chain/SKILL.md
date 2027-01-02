---
name: forge-attention-chain
description: "WHEN something is to be looked at or done in the same order each time - make an attention chain. A few acts in their order, and what they come to. It is not said aloud: it steers how somebody thinks."
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run `chaincompiler`** in the installed plugin as `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chainaios chaincompiler …`, in a clone where `./install.sh` ran, as `chaincompiler …` in the environment it installed into, and in a copy of this skill outside both, as `uvx --from chainaios chaincompiler …`. Below it stands short, as `chaincompiler`.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chaincompiler-accc python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with chaincompiler-accc python3`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

Take this WHEN something is to be looked at or done in the same order each time. A few acts in their order, and what they come to. It is not said aloud: it steers how somebody thinks.

## Its text

1. `chain`: Write the chain on one line, each term an act that begins with its verb, an order somebody could obey: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`, never `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`. The last one stands between bars: it is what all of it comes to. One word each, letters, digits and `_`.

2. `name`: `name:` what it is called, small letters and hyphens. `when:` when somebody wants it, a sentence that begins with WHEN. Is it a part of a bigger chain, its `when:` says so: `WHEN <that chain> comes to this step`. For example:
    name: look-at-the-plant
    when: WHEN a house plant wilts: find out what it lacks

## Make it

Write the text into a file and hand it in. Without `--into` it is only looked at: it says what is wrong, or what is still missing. This one is whole:

```bash
cat > attention_chain.txt <<'TEXT'
name: look-at-the-plant
when: WHEN a house plant wilts: find out what it lacks
[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|
TEXT
chaincompiler make attention_chain attention_chain.txt
chaincompiler make attention_chain attention_chain.txt --into skills
chaincompiler check skills
```

`chaincompiler how` names everything else that can be made this way.

## In a program of your own

An attention chain is an INNER 'how to think' template. ACCC is made FROM chaincompiler's forge.

```python
import accc
lang = accc.forge('debug', ['[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|'], db='cc.db')
accc.gate(lang, '[StateTheGoal] ⇒ [ReproduceIt] ⇒ |LocateTheFault|')   # lint a candidate against the language
accc.package('debug', '[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|', out_dir='skills',
             description='WHEN something fails and nobody knows why: think it through before you change anything.')  # → <name>/SKILL.md
```

**Say when it is wanted.** `package` takes `description=`: a line that begins with WHEN and says at what moment somebody needs it. Without it the page says what it is, and nobody finds it by what they want.

**An agent that works by it**, whenever such work comes: make it with the skill `make-agent`; never write an agent's file by hand.
