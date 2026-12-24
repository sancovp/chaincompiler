---
name: 0.8-report-missed-skill
description: "[0.8] Use when you needed a skill that does not exist, or the user says you missed a skill (\"you missed X \u2014 report it\"). Files a structured missed-skill report so the gap can be fixed. Triggers on \"report missed skill\", \"missing skill\", \"no skill for this\", \"you missed\"."
---

# report-missed-skill

The Skill OS grows from its own gaps. When a skill that *should* exist doesn't,
**file a report** — don't just work around it silently.

## When to use

- **Agent-initiated:** you're doing a task and there's no skill for it. File a report describing the gap, then proceed with your best effort.
- **User-initiated:** the user says *"you missed X — use report-missed-skill and then use it."* File a report for X describing what happened, then continue.

## How

**Run `ccmarket`** in the installed plugin as `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chaincompiler-market ccmarket …`, in a clone where `./install.sh` ran, as `ccmarket …` in the environment it installed into, and in a copy of this skill outside both, as `uvx --from chaincompiler-market ccmarket …`.

Run:

```bash
ccmarket report-missed \
  --needed   "<the skill / capability that was needed>" \
  --happened "<what you did instead, or what went wrong>" \
  --suggests "<proposed skill name + one-line purpose>"
```

For "expected a skill to fire but it didn't":

```bash
ccmarket mark-problem --skill "<skill>" --expected "<what you expected>" --happened "<what happened>"
```

Reports accumulate in `~/.claude/skill-reports.json`. An improver agent later reads
the open queue (`ccmarket reports`), creates or improves the skills, and resolves them (`ccmarket resolve`).
This is ring 3 of the Skill OS — the system improving itself from use.

_(leaf — this is an actual skill.)_
