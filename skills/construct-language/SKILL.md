---
name: construct-language
description: Construct a whole cognition-language for a domain (AC + CoR + SC) in one call (the AIOS top-door).
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chainaios python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with chainaios python3`.

Mint a domain's attention chain, chain-of-reasoning, and a skill chain that chains them — a new domain language pre-powered with AC + CoR. Lives in chainaios (ABOVE the *CC).

```python
import chainaios
bundle = chainaios.construct_language('triage',
    ac_chain='[Symptom] ⇒ [Scope] ⇒ |Severity|',
    db='cc.db', skills_dir='skills', out_dir='dist')
# bundle.ac / bundle.cor / bundle.sc → three SKILL.md packages
```
