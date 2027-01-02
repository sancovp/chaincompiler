---
name: make-prompt
description: "WHEN the same words are to go to a model again and again, and nobody may send them broken - make a prompt. What a model is told once: an ordered row of blocks, kept as a folder that gives the same text every time."
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run `chaincompiler`** in the installed plugin as `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chainaios chaincompiler …`, in a clone where `./install.sh` ran, as `chaincompiler …` in the environment it installed into, and in a copy of this skill outside both, as `uvx --from chainaios chaincompiler …`. Below it stands short, as `chaincompiler`.

**Run its Python** from a plugin install with `uv run --no-project --with "agent-prompt-engineering>=0.3.0" python3` — write the block to a file in your project and give it that file's path — and from a clone of the public repository where `./install.sh` ran, with the clone's `python3`.

Take this WHEN the same words are to go to a model again and again, and nobody may send them broken. What a model is told once: an ordered row of blocks, kept as a folder that gives the same text every time.

## Its text

1. `blocks`: Write its blocks in their order, as JSON, each by its `type`: `Role` (`role`, `mission`), `Text` (`text`), `Heading` (`text`, `level`), `Section` (`heading`, `body`), `BulletList` (`items`, `title`), `KeyValue` (`pairs`, `title`), `Fenced` (`content`, `lang`), `Template` (`template` with its `{slots}`, `values`), `AttentionChain` (`foci`, `held`), `ChainOfReasoning` (`name`, `foci`, `held`, `cues`, `decision`), `SkillChain` (`steps`, `goal`), `Group` (`pieces`). No block has to be there. In a chain's fields a step is its name alone; a chain in the words of another block is written whole. For example:

{"name": "plant-doctor",
 "description": "Says what a plant lacks, from what somebody sees on it",
 "blocks": [
  {"type": "Role", "role": "a plant doctor", "mission": "say what one plant lacks"},
  {"type": "AttentionChain", "foci": ["FeelTheSoil", "LookUnderTheLeaves"], "held": "SayWhatItLacks"},
  {"type": "Section", "heading": "Answer", "body": "One sentence on what it lacks, and one on what to do today."}
 ]}


2. `name`: `name` what it is called, small letters and hyphens, and `description` one line on what it does, both beside `blocks`.

## Make it

Write the text into a file and hand it in. Without `--into` it is only looked at: it says what is wrong, or what is still missing. This one is whole:

```bash
cat > prompt.txt <<'TEXT'
{"name": "plant-doctor",
 "description": "Says what a plant lacks, from what somebody sees on it",
 "blocks": [
  {"type": "Role", "role": "a plant doctor", "mission": "say what one plant lacks"},
  {"type": "AttentionChain", "foci": ["FeelTheSoil", "LookUnderTheLeaves"], "held": "SayWhatItLacks"},
  {"type": "Section", "heading": "Answer", "body": "One sentence on what it lacks, and one on what to do today."}
 ]}
TEXT
chaincompiler make prompt prompt.txt
chaincompiler make prompt prompt.txt --into prompts
chaincompiler check prompts
```

`chaincompiler how` names everything else that can be made this way.

## In a program of your own

Build a prompt from blocks — the foundation move (every prompt IS a MetaStack of RenderablePieces).

```python
from prompt_engineering import Role, BulletList, render_prompt
render_prompt(
    Role(role='a senior code reviewer', mission='find correctness bugs'),
    BulletList(title='Rules', items=['Cite file:line.', 'Never invent an API.']),
)
```

Blocks: Text, Heading, Section, Role, BulletList, KeyValue, Fenced, Template, Group. Declarative form: `{"type": "Role", "role": "..."}` via `block_from_dict`. Same blocks → same prompt.
