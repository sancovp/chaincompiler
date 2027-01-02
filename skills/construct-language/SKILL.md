---
name: construct-language
description: "WHEN one kind of work needs both an order of looking and somebody who decides - make a language. An attention chain, a persona that reasons by it, and the skill chain that joins the two: three skills in one go."
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run `chaincompiler`** in the installed plugin as `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chainaios chaincompiler …`, in a clone where `./install.sh` ran, as `chaincompiler …` in the environment it installed into, and in a copy of this skill outside both, as `uvx --from chainaios chaincompiler …`. Below it stands short, as `chaincompiler`.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chainaios python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with chainaios python3`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

Take this WHEN one kind of work needs both an order of looking and somebody who decides. An attention chain, a persona that reasons by it, and the skill chain that joins the two: three skills in one go.

## Its text

1. `attention_chain`: Write the way to think as a chain on one line, each term an act that begins with its verb, an order somebody could obey: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`, never `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`.

2. `persona`: Write who decides: `persona:` a name, `moves:` the moves as a chain, and a line for each move, a few words it is said with.

3. `name`: `name:` what it is called, small letters and hyphens. `when:` when somebody wants it, a sentence that begins with WHEN.

## Make it

Write the text into a file and hand it in. Without `--into` it is only looked at: it says what is wrong, or what is still missing. This one is whole:

```bash
cat > language.txt <<'TEXT'
name: plant-care
when: WHEN a plant is ill: look at it and decide what is done
[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|
persona: Gardener
moves: [HearTheSigns] ⇒ [WeighTheCauses] ⇒ |ChooseTheCure|
HearTheSigns: I see
WeighTheCauses: it may be
ChooseTheCure: so we
TEXT
chaincompiler make language language.txt
chaincompiler make language language.txt --into skills
chaincompiler check skills
```

`chaincompiler how` names everything else that can be made this way.

## In a program of your own

Mint a domain's attention chain, chain-of-reasoning, and a skill chain that chains them — a new domain language pre-powered with AC + CoR. Lives in chainaios (ABOVE the *CC).

```python
import chainaios
bundle = chainaios.construct_language('triage',
    ac_chain='[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|',
    db='cc.db', skills_dir='skills', out_dir='dist')
# bundle.ac / bundle.cor / bundle.sc → three SKILL.md packages
```

**Say when it is wanted.** The call takes no description: open each of the three pages it wrote and give its `description` a line that begins with WHEN and says at what moment somebody needs it. As it is written it says what it is, and nobody finds it by what they want. What you write there stays when the language is constructed again.

**An agent that works by it**, whenever such work comes: make it with the skill `make-agent`; never write an agent's file by hand.
