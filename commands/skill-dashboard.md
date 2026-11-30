---
description: Write the skill dashboard — the tree, how often each skill was used, the skills never used, and the open reports — as one page
argument-hint: "[the skills folder — default: this project's .claude/skills]"
---

Write the Skill OS dashboard for the skills folder `$ARGUMENTS` (when none is given, this project's
`.claude/skills`).

Run `ccmarket` the way the `report-missed-skill` skill says to run it — open that skill first and use its line —
then:

1. `ccmarket check-metadata <the skills folder>` — say every finding it prints, or that there is none.
2. `ccmarket dashboard <the skills folder> --out skill-dashboard.html` — one static page: the tree with each skill's
   uses, the usage table, the skills never used, and the open reports with the command that closes each.
3. Tell the user where the page is, how many skills were never used, and how many reports are open. To act on the
   open reports, the command is `/improve-skills`.
