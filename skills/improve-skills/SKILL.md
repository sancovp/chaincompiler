---
name: improve-skills
description: Work the open skill reports - make each missing skill, mend each skill that should have been used and was not, and close the reports. Use when somebody asks for the skills to be improved from how they were used, or for the open skill reports to be worked.
argument-hint: "[the skills folder; without one, this project's .claude/skills]"
---

# improve-skills

Work the queue of skill reports for the skills folder named with this skill, "$ARGUMENTS". Where none is named, take this
project's `.claude/skills`.

Hand the work to the `skill-improver` agent: give it the skills folder, and ask it to work every open report in
order: read the queue and the usage log, make or mend one skill per report, check it, and close the report naming
what it made. When it returns, show its list: each report, what was made or changed, and which reports it left open
and why.

In a `.claude/skills` folder Claude Code asks a person before anything is written. Where nobody is at the keyboard to allow it, nothing is
made there and the reports stay open: say so, and name what waits.
