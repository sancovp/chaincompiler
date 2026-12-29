---
name: skill-dashboard
description: Write the skill dashboard as one page - the tree, how often each skill was used, the skills never used, and the open reports. Use when somebody asks which skills are used, which never are, or how a folder of skills is doing.
argument-hint: "[the skills folder; without one, this project's .claude/skills]"
---

# skill-dashboard

Write the dashboard for the skills folder named with this skill, "$ARGUMENTS". Where none is named, take this project's
`.claude/skills`.

Run `ccmarket` the way the `report-missed-skill` skill says to run it (open that skill first and use its line), then:

1. `ccmarket check-metadata <the skills folder>`: say every finding it prints, or that there is none.
2. `ccmarket dashboard <the skills folder> --out skill-dashboard.html`: one static page, the tree with each skill's
   uses, the usage table, the skills never used, and the open reports with the command that closes each.
3. Tell the user where the page is, how many skills were never used, and how many reports are open. The
   `improve-skills` skill works the open ones.
