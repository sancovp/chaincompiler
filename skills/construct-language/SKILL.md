---
name: construct-language
description: Construct a whole cognition-language for a domain (AC + CoR + SC) in one call (the AIOS top-door).
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chainaios python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with chainaios python3`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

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
