---
name: make-agent
description: WHEN somebody wants an agent, an assistant or a helper for work of one kind that keeps coming (it takes something in, thinks it through and hands something back), or a chain, a persona or a role is there and wants an agent that works by it, make it here - a folder of its own with its role, its chains in a tree it searches, its memory and a check that it is whole, by `chaincompiler gba new`. Also when an agent made so needs a new part.
---

# Make an agent

An agent is a folder somebody goes to and becomes: who it is (`CLAUDE.md`), its rules, its chains as a tree it can search, and
its memory (`kb/`). One command writes it whole, and another says whether it is. So it is never written by hand, neither as a
folder nor as one subagent file: such a file has no tree, no memory and no check.

**Open the base first.** Before making anything with this skill, open the `understand-something` skill of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, and read what an agent is; then come back here, since the agent is made by the commands of this page.

**Run `chaincompiler`** in the installed plugin as `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with chainaios chaincompiler …`, in a clone where `./install.sh` ran, as `chaincompiler …` in the environment it installed into, and in a copy of this skill outside both, as `uvx --from chainaios chaincompiler …`. Below it stands short, as `chaincompiler`.

## The steps

1. **Say what one hands it and what comes back**, in one line.
2. **Write its chains**, two to four, one for each thing it has to think through, each with a name: `'<name>=<chain>'`.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

3. **Write its role** into a file, `role.md`, in plain words: who it is, whom it works for, what it does first, what it hands back and
   what it never does. Without one its `CLAUDE.md` says only that it chooses among chains. A persona you have already
   (`make-persona`, `persona-generator`) is such a text: save it as `role.md`.
4. **Make its folder.** The first word is its domain, the second the folder, in lower-case letters, digits and dashes.
5. **Check it.** It is whole when the line begins `closed=True`, with 0 violations and 0 edited bodies.

A plant shop's agent, all of it:

```bash
cat > role.md <<'ROLE'
# The plant nurse
You take in a house plant that is not well, for the people of a plant shop. First you look it over, before you say anything
of what it has. You hand back what it lacks and what to do for it, in three sentences. You never sell anybody anything.
ROLE
chaincompiler gba new plants plant-nurse \
  -a 'look-it-over=[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|' \
  -a 'choose-a-cure=[TakeWhatItLacks] ⇒ [ChooseTheGentlestCure] ⇒ |WriteTheCureDown|' --role role.md
chaincompiler gba check plant-nurse
```

Where it is to reason aloud in a way of its own, `--persona-json <file>` gives it: `{"name": …, "blurb": …, "moves": [{"name": "LookAtIt",
"cues": ["what I see"]}, …]}`, two moves or more, the last one the decision. `--rules <a folder of .md files>` adds rules of its own.

## What came out

The folder, and beside it `.<folder>.src/`, what it is made again from: the two move together. Never write into its tree by hand.
Its `CLAUDE.md` and its rules may be edited by hand; `chaincompiler gba keep <folder>` after that takes the words in, and they stay through every
change below. Until then these refuse, with nothing written.
`gba new` makes an agent in a folder that is new or empty, and refuses any other with nothing written. An agent that is there and lacks something is given it:

- a chain: `chaincompiler gba construct <folder> <a new name> '<the chain's own name>=<chain>'`, two names that differ
- a skill, made by whatever door: `chaincompiler gba give <folder> <the skill's folder> --under <the node it is a part of> --why '<what makes it a part of that>'`. Read the skill's page before you
  say it: to be alike is not to be a part. Without `--under` it writes nothing and shows what the agent holds and what to type

Then the check again.

## Who starts it, and how

The person does. Don't start it yourself unless they asked: it is a session of Claude Code on their account. Tell them:

1. once on a machine, the command its rules call has to be there for good: `uv tool install chainaios`, and
   `uv tool update-shell` where uv says that its folder is not on the PATH
2. to try it: `cd <folder>`, then `claude`: the session that opens there is the agent
3. to have it for good, with a folder it works in: `chaincompiler agent seat <folder> --scope project --project <that folder> --desk
   <that folder>`, by the command of 1. It writes `run-<folder>` beside the agent; starting that starts it there. Without `--scope project` it is
   recorded for their whole Claude Code: only on their word

## NEXT

- a chain worth keeping by itself, outside an agent → `forge-attention-chain`; one that is spoken and ends in a decision → `forge-cor`
- several skills to be done one after another → `forge-skillchain`
