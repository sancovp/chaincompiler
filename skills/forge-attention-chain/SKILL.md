---
name: forge-attention-chain
description: ACCC — forge an attention-chain language, gate candidates against it, package it as a SKILL.md.
---

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what the thing you are about to make is; then follow this skill, which makes it with ChainCompiler; what it makes is a native skill folder.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chaincompiler-accc python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with chaincompiler-accc python3`.

An attention chain is an INNER 'how to think' template. ACCC is made FROM chaincompiler's forge.

```python
import accc
lang = accc.forge('debug', ['[Symptom] ⇒ [Repro] ⇒ |Localize|'], db='cc.db')
accc.gate(lang, '[Goal] ⇒ [Repro] ⇒ |Localize|')   # lint a candidate against the language
accc.package('debug', '[Symptom] ⇒ [Repro] ⇒ |Localize|', out_dir='skills')  # → <name>/SKILL.md
```
