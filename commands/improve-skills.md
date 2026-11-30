---
description: Work the open skill reports — make each missing skill, fix each skill that should have been used, and close the reports
argument-hint: "[the skills folder — default: this project's .claude/skills]"
---

Work the Skill OS reports queue for the skills folder `$ARGUMENTS` (when none is given, this project's
`.claude/skills`).

Hand the work to the `skill-improver` agent: give it the skills folder, and ask it to work every open report in
order — read the queue and the usage log, make or fix one skill per report, check it, and close the report naming
what it made. When it returns, show its list: each report, what was made or changed, and which reports it left open
and why.
