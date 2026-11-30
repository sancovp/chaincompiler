# hooks/ — the plugin's hooks

What the plugin registers with Claude Code besides its skills and its server (`DESIGN.md` §16, the Skill OS):

- `hooks.json` — the registration: after every use of the Skill tool, run `log_skill_use.py` through uv, the plugin's
  one prerequisite, so it needs no `python3` of the machine's own; the command ends `|| true`, so a machine where it
  cannot run logs nothing and fails no tool call
- `log_skill_use.py` — the usage hook: standard library only, appends one line per skill opened to the usage log
  (`skill-usage.jsonl` in Claude Code's configuration folder, the one the session's transcript is in), which `ccmarket usage` and `ccmarket dashboard` read;
  it never fails the tool call it follows

Its test is `scripts/tests/test_usage_hook.py`.
