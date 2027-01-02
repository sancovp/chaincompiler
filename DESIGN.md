# ChainCompiler — DESIGN

## READ ORDER

This level is ChainCompiler: one design, no child design beneath it. ChainCompiler is the layer that makes cognition
skills and agents and replicates itself as an instance another person fills. It stands on the base skill package for
Claude Code (`../paia-base-kit/DESIGN.md`) and on SkillTree (`../skilltree/DESIGN.md`), and it holds nothing of what is
built on it: SkillTome encloses it, and CompiloApe (`../compiloape/DESIGN.md`) is its maker agent.

- for what a stranger is told, the seven sections its public page is drawn from → WHAT IT IS to ITS VERSIONS, before §0
- for what ChainCompiler is, what it is for, the three parts of its layer and the law of its layer → §0
- for the one type and the layers → §1 · §2
- for the engine, the base and the three chain compilers → §3 · §4 · §5
- for compiling a compiler and compiling a metacompiler → §5, its last two parts · `design/the-deep-compilers.md`
- for personas, the agent tier and the agent shapes → §6 · §7 · §8
- for goldenization, organization on SkillTree, retrieval steering and the archetype compiler → §9 · §10 · §11 · §12
- for the chapter rung, which is SkillTome's and is no part of this project → §13
- for the self-interpreter (the SI), the one way an agent uses every compiler, the navigator, and the stamped instance → §14
- for its marketplace: what it lists, and that its code is its own → §15
- for the plugin, the project surface, the home, versions and publishing, and the tests → §16 · §17 · §18 · §19
- for its maker agent and the agent slot → §20
- for its versions, and what the next one holds → §21
- for releasing a version → the dev flow `.claude/rules/22-seq-chaincompiler-release.md`; the design, the board, the
  reference, the roadmap and the notes are documents, rewritten the turn a ruling changes
- for the tasks under each phase → `BACKLOG.md`; the notes of undone work →
  `workspace/chaincompiler_scratchpad.md`; which flow a piece of work goes through, and where it stands → the board, `.claude/rules/chaincompiler_states.md`
- for what an id on the board names → the id registry, `design/ids.md`
- for any one file of the code — why it exists and what it connects to → the files pages of `design/`, each linked from
  the section that owns its topic and listed in `design/CLAUDE.md`
- ARCHIVE AND PROGRAM FOLDERS: `skills/` · `personas/` · `examples/` · `site/` · `packages/` · `workspace/` · `.claude/skills/` · `cc-skills/`

## WHAT IT IS

ChainCompiler is a compiler-compiler for cognition. A language model thinks in whatever notation it is given, so ChainCompiler
makes notations: write a few examples of a way to think, and it learns their shape, holds every new text to it, and writes the
result as a skill that any agent loads. Skills are put together into chains and trees, and agents are made of them.

It is a plugin for Claude Code, and fifteen Python packages for whoever wants it in a program or a Terminal. Everything it makes is
a folder of plain text that you can open, read and change.

## THE PROBLEM IT SOLVES

Give a model a notation and it thinks in it. Making one that lasts is the hard part: the model drifts out of its shape, one person's
notation can't be put together with another's, and after thirty of them nobody finds anything.

ChainCompiler does that part. A text that isn't in the shape is refused, and the refusal says what belongs there. What comes out is
always one kind of thing, a skill, so any two can be joined. A growing pile of skills becomes a tree that an agent walks.

It checks the shape, never the thought. A chain that is well formed can still be poor advice, and that is yours to judge.

## FIRST USE

In Claude Code, once the plugin is in, say what you want, for example: "Use forge-attention-chain to make a skill for looking at a
house plant that wilts." You get a skill whose steps are done one after another, and you can use it at once.

The steps are written like this. Each one is something to do, and the last, between bars, is what it comes to:

```
[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|
```

Write each step as an order to somebody. "Feel the soil" can be done; "soil" can't.

From a Terminal, with Python 3.11 or later, an agent that works by that chain:

```bash
python3 -m venv chaincompiler-env
source chaincompiler-env/bin/activate
pip install chaincompiler-si
chaincompiler gba new plants ./plant-agent -a 'look=[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|'
chaincompiler gba check ./plant-agent
```

The last line says `closed=True` when the agent is whole. Its folder, `plant-agent`, holds who it is, its rules and its skills.

Everything else it does, each package and each command, is in [the reference](REFERENCE.md), and what each release changed is in
[the changelog](CHANGELOG.md).

## ITS INTERFACE

In Claude Code:

- `forge-attention-chain`, `forge-cor` and `forge-skillchain` each make one kind of chain; `construct-language` makes all three at once
- `make-agent` makes an agent for work of one kind; `make-prompt`, `make-persona`, `big-generator` and `persona-generator` make prompts
  and personas
- five tools read any tree of skills: they walk it, list it, search it, read one skill, and list every agent made on this machine

In a Terminal, all under `chaincompiler`, and the first three as functions of `chainaios.si` too:

- `how`, `make`, `check`: how any thing here is made, one step at a time; make it from a text; and look at what lies in a folder
- `gba new`, `gba check`, `gba construct`, `gba give`: make an agent, check it, and give it more to work with
- `agent seat`, `agent call`, `agent state`: give an agent a start of its own, hand it a task, and see how the task stands
- `compiler new`, `compiler use`: make a compiler for a new kind of chain from one file, and use it
- `build`: build a thing of any kind from one file that says what the kind is, or an agent from the folder of its sources
- `aios adopt`, `aios check`: take a folder you have as an agent's folder, and check it
- `done set`, `done check`: say which command tells that a task is finished, and run it

In Python, a chain held to a language and written as a skill:

```python
import accc
lang = accc.forge("triage", ["[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|", "[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|"],
                  db="triage.db")
problems, notes = accc.gate(lang, "[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|")      # both empty: it holds
accc.package("triage", "[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|", out_dir="skills",
             description="Triage a bug report, one act after another.")                       # writes skills/triage/SKILL.md
```

## HOW IT WORKS

![learn, then hold, then compile, then package](assets/loop.svg)

1. **Learn.** It reads your example chains and keeps the rules they follow.
2. **Hold.** A new chain is compared with those rules. One that breaks them is refused, with what the language has in that place.
3. **Compile.** What passes is written as a skill: a folder with one page, `SKILL.md`.
4. **Put together.** A skill chain calls skills in order. A tree gives every skill an address, and an agent opens only the branch it needs.
5. **Seat.** An agent is a folder with its persona, its rules and its tree. A session of Claude Code started in it is that agent.

![the parts, each standing on the one below](assets/architecture.svg)

Everything is made of the same thing, a skill's folder, so what comes out of one step goes into the next. That is also how it grows:
a compiler for a new kind of chain is made by the same steps, from one file.

## WHAT IT NEEDS

- **As a plugin:** Claude Code, and [uv](https://docs.astral.sh/uv/), which brings the Python libraries by itself. Nothing is installed
  into your own Python. The first session on a new machine can take more than a minute before its tools answer. The plugin
  `paia-base-kit` is installed beside it.
- **As packages:** Python 3.11 or later.
- **To call an agent:** Claude Code signed in, or another model that you name.

## ITS VERSIONS

- **0.4.0** — the code brought to its design
- **0.4.1** — what a seated agent makes reaches its user's record
- **0.4.2** — every chain an agent starts with carries the name given to it
- **0.5.0** — on SkillTree 1.0, with every defect and unbuilt part closed that code could reach
- **0.5.1** — the sibling mint, its grant, done as a check, and the build tool at a seat
- **0.6.0** — the list emptied
- **0.6.1** — the plugin proof hands its session the dependency
- **0.7.0** — chainaios the SDK
- **0.7.1** — an AIOS reads its own folder
- **0.7.2** — an AIOS measured once
- **0.7.3** — a manifest changed in place is seen
- **0.7.4** — what the review of the SDK sprint found
- **0.8.0** — the persona on APE
- **0.8.1** — what the review of 0.8.0 found
- **0.8.2** — what covering the design found, and what the late reviews did
- **0.8.3** — what the late reviews of the first releases found
- **0.8.4** — what reading the code against the design found
- **0.8.5** — the plugin runs the packages it carries
- **0.8.6** — an AIOS measured without the AIOSes inside it
- **0.8.7** — the deep compilers, and every tree by SkillTree
- **0.8.8** — what any compiler makes, any agent can hold
- **0.8.9** — no agent says what the next call starts
- **0.8.10** — a thing of a kind nobody has coded
- **0.8.11** — who calls names the model
- **0.8.13** — an agent's text names the other personas it carries
- **0.8.14** — what an agent's folder holds is found in one place
- **0.8.15** — what a stranger reads first, said by the design
- **0.8.17** — a chain says what it requires and what it makes
- **0.8.18** — a tree is asked whether it can be walked
- **0.8.19** — `make <file>` is `build <file>`
- **0.8.20** — a flow keeps its steps inside an agent, and nothing made says where
- **0.8.21** — a tree ordered by what its skills mean
- **0.8.22** — it writes and checks, and runs nothing it made
- **0.8.23** — one way to every compiler, which says the steps
- **0.8.24** — a prompt and a CLAUDE.md, checked as a skill is; a rule isn't yet
- **0.8.25** — an agent made from its own files

## §0 What ChainCompiler is

ChainCompiler is a compiler-compiler for cognition. A language model thinks in whatever notation it is
given, so the useful machine is not one notation but a factory for them: ChainCompiler mints a notation
from examples, gates text against it so a model cannot malform it, compiles it into a skill any agent
loads, composes those skills, organizes them into a tree an agent walks, and builds agents out of them.
Every check it makes is about syntax and structure. It never judges whether a thought is good — that
boundary is deliberate, and every section below keeps it.

**It is a compiler with verification, and it runs nothing it made.** What somebody wrote is checked, and written in the syntax its
author wanted. A chain shapes how a model thinks before it writes, or which sections it writes; nobody executes one. So ChainCompiler
keeps no record of how far somebody is in a chain, asks nobody a question and gives no permission: execution is the level of
Dragonbones and SOMA, and a question to a person is asked by the program the agent runs in. That holds for a skillchain as for any other chain: it is written and checked here and never run; running one belongs to a
higher level, where CartON's state machines and their like can do it. The rules, prompts and skills an AIOS holds
are written in its syntaxes, where appropriate, and verified.
⚠ DIFFERS: starting, seating and calling an agent, with what it may do (§20), goldenization and its grants (§9), the done-check
(§8) and the count of used skills (§16) do more than write and check. SkillTome uses the first; each goes up to SkillTome, or out, in SkillTome's own step, and nothing is added to them here.

**What it is for: it replicates itself.** ChainCompiler specializes itself and puts out an instance of itself — its
library, its self-interpreter and its agent, with a registry of what that instance holds — which another person fills with
their own syntaxes, chains and agents and runs as their own, without changing what makes it ChainCompiler. A fork is
the same instance with another filling.

**A layer has three parts, and this is ChainCompiler's layer.** A maker agent; the one way by which an agent uses every compiler of
the layer; and a navigator at the user's own agent, over everything made at that layer. Here the maker is
CompiloApe (§20), the one way is the self-interpreter (§14), and the navigator moves among
every AIOS a person has made.

**A layer knows itself and what is beneath it, never what is above.** ChainCompiler stands on the base skill package
for Claude Code (`../paia-base-kit/DESIGN.md`) and on SkillTree, and adds to the native skill system without replacing
it: every maker opens the base kit's understanding first, then ChainCompiler's own context, then makes the thing with
ChainCompiler's system, and what it makes is a native skill folder. It holds no name, file, import or step of
SkillTome, which encloses it (`../skilltome/DESIGN.md` §3).

**What it ends as: a PLUGIN.** The public repository `github.com/sancovp/chaincompiler` carries a Claude
Code plugin (`.claude-plugin/`): the skills under `skills/` and the navigator half of the self-interpreter
(`.mcp.json`). The plugin's program is the fifteen Python packages under `packages/`, at one version: a plugin
install runs them from its own folder, their libraries brought by uv, with nothing installed by hand (§16), and a clone installs them editable
with `./install.sh`. The repository and the packages are published on every release (§18).

**How to read this document.** One section per part, in dependency order; §2 is the map of the whole. It states the
design: what each part is when it is finished and, in §21, the versions that bring it. Where a part stands is a row of
the board, `.claude/rules/chaincompiler_states.md`, and a known defect is a task of `BACKLOG.md`; neither is written
here.

**How to change it.** Rewrite the section a change touches in the same commit as the change, so this
document always states the current design and nothing else. What changed, what it replaced and why go in
`CHANGELOG.md` — the project's one history, gated by `scripts/check_changelog.py`.

**Where work state lives.** `roadmap.json` holds the phases (each an id of `design/ids.md`; rendered to the roadmap SVG and the site),
`BACKLOG.md` the tasks under them, and the board `.claude/rules/chaincompiler_states.md` what stands in a flow now. All three
move in the same change as the work (`.claude/rules/00-keeping-roadmap-and-backlog-current.md`). A question only the
author can answer is a `BACKLOG.md` task marked as the author's call. Where the code is not as a sentence here says, and the release doesn't mend it, the sentence carries
`⚠ DIFFERS:` and what is so instead.

**Where the detail lives** — each is reference detail for the section that points to it:

| document | what it answers |
|---|---|
| `REFERENCE.md` | everything a person does with ChainCompiler, part by part: the quickstart, each package, each command |
| `CHANGELOG.md` | what each release changed: the project's one history |
| `README.md` | the public face, made from the two above (§17) |
| `roadmap.json` · `BACKLOG.md` | the phases and the tasks (§17) |
| `design/federation.md` | how marketplaces federate, what a contribution passes, and why nothing is trusted by default (§15) |
| `design/the-deep-compilers.md` | the file a compiler is, what is made from it, and the family (§5) |
| `design/files-*.md` | any one file of the code: why it exists and what it connects to |
| `.claude/rules/01-everything-is-a-tree.md` | the tree law (§10) |
| `.claude/rules/02-the-autoload-mechanism.md` | what Claude Code loads when an agent reads into a folder (§8, §10) |
| `.claude/rules/21-architecture-diagrams.md` | the stack, the component diagrams and the sequence diagrams of everything below, with every dev flow placed on the stack |
| `.claude/rules/22-seq-mint-attention-chain.md` | the procedure for minting an attention chain or a chain system (§5, §7) |
| `.claude/rules/22-seq-chaincompiler-release.md` | the procedure for cutting a release: one version everywhere, every generated file regenerated, every copy coherent, proven on a clean install of what publishes (§16, §18, §19) |
| `.claude/skills/how-to-make-with-chaincompiler/SKILL.md` | the steps of each making, with the command of each step (§5 – §16) |
| `.claude/rules/22-seq-change-chaincompiler.md` | how a part, a skill, a detector, a compiler or a family of compilers is added, and what ChainCompiler adds to the flows every system has (§17) |
| `.claude/rules/chaincompiler_states.md` | the board: a table to each flow, naming its page, and what stands in it now (§17) |
| `packages/*/README.md` | each package's own reference, and its page on PyPI (§18) |

## §1 The one type and the closed algebra

Everything reduces to one type, the **skill dir**: a folder `<name>/` holding a `SKILL.md` with YAML
frontmatter, the unit Claude Code auto-loads. Every operation produces or consumes only that type, so
composition closes and recurses:

```
a constructor (*CC)   lifts a notation into a skill dir
a skillchain          composes skill dirs into one skill dir   (a chain of chains is a chain)
a SkillTree           arranges skill dirs into a walkable tree
a validator           checks each seam the platform does not check
```

Every constructor runs the same loop. **Forge**: learn a grammar from example chains into a named scope
(a *forged language*). **Gate**: lint a candidate against that grammar — clean, or each violation with what the
language has in its place. **Package**: write the compiled body as `<name>/SKILL.md`. **Prime**: render a block that
teaches a model the grammar and shows one compiled example, so the model writes in shape and the gate
catches drift. A language forged shape-only (`strict=False`) admits any vocabulary in the right shape;
`strict=True` also pins the vocabulary.

## §2 The layers

Imports point down, with the one exception below. From the bottom:

```
foundation (PyPI)   pydantic-stack-core            blocks: every prompt is a MetaStack of RenderablePieces
                    agent-prompt-engineering (APE) the prompt engine, the grammar seam, the skill packager
engine (here)       rulecatcher · honeyc (+ dietc) · skillchain
organization (PyPI) agent-skilltree                SkillTree (§10)
base                chaincompiler                  imports APE · rulecatcher · honeyc, and nothing from beside the tiers
chain tier          accc → corcc → sccc            each imports the ones below it and the base
agent tier          chainaios                      imports the chain tier, the base, SkillTree, market (glyphsteer if present)
beside the tiers    personacc → personapack        persona bundles (§6)
                    goldenreq                      the acceptance gate, stdlib only (§9)
                    glyphsteer                     retrieval steering (§11)
                    archetype · market · si        §12 · §15 · §14
```

`.importlinter` holds every package of the repository under one contract, an import inside a function included:
`si > personapack > personacc · chainaios > sccc > corcc > accc > glyphsteer · archetype > chaincompiler > dietc >
honeyc · ccmarket · goldenreq > prompt_engineering > rulecatcher`, packages joined by `·` being siblings; `lint-imports`
keeps it. The base never imports a chain compiler, no chain compiler imports the agent tier, and the base imports
nothing from beside the tiers — that is what lets each tier be made from the one below it; so the glyph-persona
front end, which needs GlyphSteer, is the agent tier's (§7), and GlyphSteer's grammar imports the base with no import
coming back. sccc imports accc and corcc inside its functions only. Beside the tiers, personacc imports the chain
tier and the base, personapack imports personacc and corcc at its top and the agent tier inside the one function that proves an entry (§6), archetype imports the base inside its functions, market
imports SkillTree, si imports SkillTree, market and its server library at its top and the agent tier, the chain tier
and the base inside its functions, and goldenreq imports nothing but rulecatcher, inside the one effect that adopts a
rule (§9); the stack's §4 draws every edge, from the AST walk `scripts/check_versions.py` makes of each package's
`src/`. `skillchain`, the roll-up writer, is one module that imports nothing of the repository's, and the contract
takes packages.

**Why the layers are these.** Making a prompt comes first and checking it is a layer over that, so the prompt engine is
the foundation and the gate stands on it, never the other way. Four things follow. The prompt engine, the grammar seam
and the skill packager have one home, APE, and every compiler here depends down on it, so none of them is written
twice. There is one rulecatcher, the engine's, and no copy of it inside another package. Every skill is built on
SkillTree's skill type and can be placed by coordinate (§10). And honeyc, a compiler of its own with a grammar, a parser
and its lenses, stays apart from the engine: the base wraps it for `compile_chain`, and ACCC reads a chain through its
parser. A name that moves down a layer stays importable from the package that had it, and the command names stay.

**The files.** `design/files-packages.md` — the build files, licence files, remaining modules, tests and experiments
of the fifteen packages: why each exists and what it connects to.

## §3 The engine — rulecatcher and honeyc

**rulecatcher** (`packages/rulecatcher`, no dependencies) is the gate. It learns rules from examples into
named scopes in a SQLite store — `next_kind` rules for shape, `next_token` rules for vocabulary — and
lints text against a scope. A violation is **orthogonal** (a known token in the wrong slot: steerable) or
**syntax_break** (a token foreign to the language: fatal). It has its own CLI and README. Every adopted rule whose
prefix stands before a place governs it: a more specific one, of a longer prefix or a literal token, is an exception
only to a less specific one it contradicts, so adopting a second rule never switches a first one off.
`normalize --in-place` rewrites a person's file whole or not at all: the new text is written beside it and takes its place when all of it is there, a link staying a link, its rights and its line ends as they were.
A shape-only gate admits a chain of the shape its examples show, in any words. That shape does not rest on rulecatcher's
rules alone, since a rule names one expected thing and is learned only where one thing always follows: it cannot say
that a focus or a held term may follow an arrow, nor say anything of what a corpus shows once. So the base's
`gate_language` holds each chain to the examples themselves (§4), read as what a chain is made of, terms and the arrows
between them, and never as runs of characters: a doubled or dropped arrow, spaced or not, in words or in glyphs, a chain
that opens or ends on an arrow or ends short of its held term, a term alone and a line holding no chain are refused by a
language of one example as by one of many. How many terms a chain has is no part of its
shape, and neither is how it is laid out: the spaces beside an arrow, an empty line, a `#` comment, a chain wrapped
onto the next line where an arrow stands; an empty or a comment line ends a chain, so one cut off at its arrow is refused. `chains` is the one reading of the chains a text holds, and the gate, the skill chains and the door
that compiles all read through it; a language learns its examples written out the same way (`laid_out`). Vocabulary is the strict gate's, and it does not rest
on rulecatcher's token rules either: those are learned only where a token recurs, so a language of one chain, or of a small
corpus, adopts none that pins a focus, and a chain of the right shape in other words would pass. A strict language
therefore refuses, in the base's `gate_language`, every word its examples do not hold (§4). Where strict is the default
follows from what it costs. No chain is refused by the language forged from it, so the constructors, which forge a
language from the very chain they package, forge strict (§7). A strict language of several chains refuses its author's
next chain when that chain brings a new word, so the library doors `accc.forge` and `chaincompiler.forge`, which a
caller gives a corpus and then new chains, stay shape-only unless asked.
A scope snapshot imported by merge — `rulecatcher import-scope` without `--replace-scope`, the default — leaves every
rule the snapshot names at the status its latest decision gave it: latest by time across the target's own decisions
and the snapshot's, the later-recorded one on a tie, so a rule's status and its history agree; a rule nothing ever
decided keeps the status the target holds. A decision whose snapshot carries no time — a snapshot built to be the same
bytes on every build leaves it out — is read as the oldest, and importing it twice records it once.

A rule `catch` learns is a candidate until a person adopts it (`rulecatcher review` lists a scope's candidates with
their ids, `rulecatcher adopt` takes them): `lint` judges text against a scope's adopted rules alone, so a scope gates
text once its rules are adopted, and a scope holding none adopted passes every text.

**honeyc** (`packages/honeyc`) compiles the Dense Rune-Chain notation (`[Entity]`, `|Bounded|`, `⇒`, `⇔`,
relation markers, scopes, placeholders): a Lark grammar parses it to an AST, `normalize` flattens it to
triples, and lenses render it readable, as triples, as prose, as Prolog text or as Cypher text; `check`
warns of an unbounded term in a mediator's place and suggests the whole chain, in its source spelling, with that one
term bounded — what it suggests parses back to the chain's own statements plus the bounding and the mediation.
**dietc**, in the same package, is a nutrition compiler built on honeyc — the proof that a domain compiler can ride on
it (`packages/honeyc/DIETC.md`); a safety field it does not know is kept as a note, and what it writes uses only
markers the grammar reads as it means them: the rune's gap watches its caps through a relation leaf, and the block it
passes through honeyc writes each step as a scope holding its chain. Each user's
notation is that user's own configuration (§1: a notation is minted from its user's examples); for this repository's
own Dense Rune-Chain notation, its README, its examples, its grammar, its code and its tests state one reading of every
marker the grammar defines: the README's `Core notation` table gives each marker its reading, an example and the
triples the example gives, and `tests/test_readme_notation.py` checks every row against the code and every grammar
marker against the table. A relation is written `A -rel-> B` or `A <rel- B`, two spellings of `rel(A, B)`, and
`A <rel> B` states it both ways; the parser keeps the spelling, and the readable lens writes back the spelling it read.
The spelling is never part of a term's identity: a transform's id names its chain, whichever way a relation in it is
spelled.
A bounded term between two backbone links is an inferred mediator, carrying its target; a relation an author names
`mediates` is an ordinary relation, and every lens and emitter tells the two apart through `normalize.is_mediation`.
`check` descends into assignments and transforms. The Prolog it emits declares the predicates its base rules read and
closes `linked/2` over `equiv/2` with a visited list, so a false query fails — on a program with no equivalence too — and
an open one enumerates every node reached.

**The files.** `design/files-rulecatcher.md` — every code file of rulecatcher: why it exists and what it connects to ·
`design/files-honeyc.md` — every code file of honeyc and dietc: why it exists and what it connects to.

## §4 The base — the `chaincompiler` package

The base is the machine the chain compilers are made from. It imports APE, rulecatcher and honeyc, and nothing
else of the repository (§2).

- **forge** — `Language(name, scope, db, rule_count, strict)`; `forge(kind, name, examples, db=, strict=)` mints the
  scope `<kind>:<name>`; `gate_language`, `grammar` and `package_skill` gate against it, read it back and
  write a body as `<name>/SKILL.md`. The gate holds a chain to its examples' shape (`misplaced`): terms
  and arrows taking turns, a term at each end, the terms inside it and at its end of the kinds the examples have there
  (a focus, a held term, a term with no brackets), each place where it is not a `Misplaced` that says so. A language whose
  examples are not terms joined by arrows has no such shape, and its rules alone hold it; one made to be of chains, as
  every attention chain's and skill chain's is (`of_chains`), learns no shape from a broken example and keeps the others'. `says`
  puts any violation in one line, whatever its kind. A strict language's gate also refuses every word its examples do not hold
  (`vocabulary`, a `ForeignWord` per word), so a chain of the right shape in other words does not pass it (§3). A
  chain compiler adds only its kind, its parser and its renderer.
- **bridge** — `compile_chain` (a chain through honeyc into its lenses) and the grammar seam
  (`learn`, `gate`, `grammar_lines`, `foreign_tokens`), which lives in APE and is re-exported here.
- **prime** — `build_prime(scope, adopted_rows, example_chain)`, the re-injectable block of §1.
- **skillpack** — APE's `write_skill`, `skill_markdown` and `slugify`, re-exported. APE writes a description as a YAML
  scalar, quoted and escaped wherever plain text would not parse back to itself, so a description holding a colon and a
  space, a quote or a line break makes frontmatter that parses. A name is written as a slug, `tea_notes` as `tea-notes`, by which a chain names its steps
  and an agent finds its pages; `write_skill(…, as_given=True)` keeps a name to the letter, for a caller whose skill is called by a name that holds a `_`, and refuses one no skill can have.
- **syntax** (`packages/chaincompiler/src/chaincompiler/syntax.py`) — APE's persona template and what a persona syntax
  is declared with, carried to the packages above so the base stays the one package that imports APE: the template
  `Persona` and its `register_syntax`, `render_persona` and `read_persona`; the section types `KindedBlock`, `Legend`,
  `Piece`, `Text` and `Field`, the one a defaulted section is declared with; APE's chain types `AttentionChain` and
  `ChainOfReasoning`; its registry of languages, `LANGUAGES`, with `register_language`, `grade` and `gate_body`; and its
  own `rune_legend()`, the key of the rune chain every persona ChainCompiler writes carries, `declared(package)`, the
  syntaxes a package declares, and `is_persona_text`, whether a text was rendered through a syntax (§6); and APE's
  block registry's `register_block`, which a block a syntax declares joins, so a persona's declarative spec builds it
  again. Every persona syntax of corcc, personacc and chainaios is declared through it.
APE 0.3.0, the first release holding the persona template, is the lower bound the base's build file and `install.sh`
give APE, and the version gate refuses a build file that requires less (§18).
- **compiler** (`packages/chaincompiler/src/chaincompiler/compiler.py`) — `ChainCompiler`, the one class of what every
  chain compiler shares, filled from a compiler's file: `forge`, `gate`, `grammar`, `parse`, `block`, `package` and
  `prime`, over `forge.py`'s own; its trial of itself; `make_package`, which writes it as a package; and `page`, the
  compiler as a skill's page, from which `read_spec` reads it back whole (§5, COMPILE A COMPILER).
- **family** (`packages/chaincompiler/src/chaincompiler/family.py`) — `Family`, what compilers share and what each fills
  in, found by comparing their files, and the compiler a filled-in form makes with it (§5, COMPILE A METACOMPILER).
- **kind** (`packages/chaincompiler/src/chaincompiler/kind.py`) — `Kind`, what a thing is made of, told by a file, and `Thing`, one
  read from its lines, tried and written as a skill (§5, MAKE A THING OF ANY KIND).
- **template** (`packages/chaincompiler/src/chaincompiler/template.py`) — the text a compiler's file writes a chain as,
  its names in braces, read once and refused where it names what is not there.
The console command named `chaincompiler` is installed by the agent tier (§7).

**NOTHING OF A PERSON'S IS WRITTEN OVER.** Whatever writes into a folder it is given asks one question first, in the base's
`standing` (`packages/chaincompiler/src/chaincompiler/standing.py`): does anything stand here that is not mine? It is asked after
everything, never after a list of names, so a file nobody thought of is safe too; `.git` and `.DS_Store` alone leave a folder
free. Where something stands, the writer refuses before its first write, names it and says what to do instead. What it made itself
it knows by a mark it left, and makes again: a page by its `kind`, a compiled chain by its `chain.json`, an agent by its
`gba.json`, a tree by its `skilltree.json`, a seat by its launcher's own words, an exchange by its lock. Every tree is written in
place (§10), which takes away what SkillTree wrote and nothing else.

**A FILE MADE HERE IS OURS ONLY AS LONG AS IT IS STILL WHAT WE WROTE.** Every writer leaves the sum of each file it wrote in
`.chaincompiler-wrote.json` beside them (a seat in `.<agent>.wrote.json`, an exchange in its lock), and asks by it before it writes
again. A file changed since is refused before the first write, named, with a way on that keeps the words: they are taken in, where
there is a place for them — an agent's `CLAUDE.md` and rules by `gba keep` (§8), a page's `description` by itself, at every making after
— or the file is copied beside itself, as `<its name>.mine`, and written anew (`--keep-mine-beside`), or the person moves it away. No
way writes over words without a copy. A file that is about to fall away is asked for like one about to be written: the page of a skill a
tree no longer holds, and the tree's own list, `skilltree.json`. A source given again (`gba give --again`) keeps what was changed in the one
it replaces beside it. A file a person names as the output holds its own sum, a dashboard on its last line, an exported scope under `sum`,
a compiled chain in its `chain.json`. What an earlier version made has no sum: where it is the very text that would be written now, or
one an earlier version is known to have written, it is taken for ours; else it is asked for, the first time.
**A program of any layer asks the same question by a public call:** `before_writing(folder, files, by=…)` before its first write, *is this
free, or as I left it?*, which raises `FileExistsError` naming what is not; `after_writing` after its last, *this is what I wrote*;
`not_as_left`, the same question deciding nothing; `take_away` for what it wrote last time. `files` left out, the whole folder is asked
for. **No program takes a folder away:** it removes the files it wrote, one by one, each still as it left it, and a folder once it is
empty; so what the question passes by — a repository, an empty folder, a name the caller passes over — stays where it is. A folder
that cannot be read is an error.

**The files.** `design/files-tiers.md` — the files of the base, the chain compilers, the roll-up writer and the agent
tier, their tests among them.

## §5 The three chain compilers — ACCC, CORCC, SCCC

**ACCC** (`packages/accc`) compiles **attention chains**: `[Focus] ⇒ [Focus] ⇒ |Held|` — an inner, silent
template for how to think, converging on the held focus. `forge` (kind `ac`), `gate`, `grammar`,
`package` (a `SKILL.md` carrying the chain and its attention block) and `prime`; seed languages
`generic`, `debug` and `research`. A focus is written as one word of letters A to Z, digits and `_`, no digit first; a
space, a hyphen or an accent in one makes it no focus. An attention chain is one statement of honeyc's grammar, terms
joined each to the next by an arrow, whatever a language's examples show, since a language made from one chain would
have that chain's own fault for its shape; its held term is what the block converges on, and a chain made without one has
no such line. A text the grammar does not read, one with something in it no arrow joins to the rest, one with a second held term and one with a term that is no word (a
group, a transform) are refused in one line that says where it stops or what is too much, by `gate`, by `package` and by the command
`accc forge`, so a chain the gate calls clean is one the door compiles; a text of several is gated chain by chain and
compiled one at a time. `forge` itself learns from any example, so a
maker can gate each line of a corpus against the others and name the one that fails, as CompiloApe's does.

**HOW A TERM IS WRITTEN.** Each term is an act: what is done there, beginning with its verb. `[FeelTheSoil]` can be obeyed and
`[Soil]` can't, and a chain of topics is a table of contents. The rule stands once, in `accc.acts` (`HOW_TO_WRITE`, and
`IN_A_LINE` for a command's help), and is carried from there to whoever writes a chain: every shipped page that shows how one
is made, the prime, the help of the commands that take one, and the rules and the loop of every agent made; and every example
a reader copies keeps it. No gate holds it, since the notation takes both and content is never judged. `accc.advice` says a
word where it can be seen: when every focus is one bare word, none of them a verb and one at least a name, `accc forge` and
the commands that make or grow an agent make what was asked and say under it that it reads as topics. It knows English alone,
and is silent where a word is as much an order as a name, where a focus is several words, and of the held term, which may well
name what is held.

**CORCC** (`packages/corcc`) compiles **chains of reasoning**: a CoR is spoken — a paragraph that performs
ordered moves and ends in a decision. A `PersonaSpec` is the ordered `Move`s, each with the cue phrases
that count as evidence it was performed; the last move is the held convergence. A move that carries no cue phrase (a
persona recovered without them, as personapack's SamayaReviewer and ParamitaReader are) is cued by its own name in the
paragraph skeleton, so every persona packages and seats. `forge_persona` forges
the move chain as an attention-chain language, and `lint` gates a CoR written in that notation against it: drift out of
the syntax is the persona *melting* — the melt-gauge. It reads the notation alone; whether a spoken paragraph performs
its moves is a reader's to judge, by their cues. `package` writes the CoR with its paragraph
skeleton (rendered through APE's `cor_skeleton`) and its inner attention chain. A `PersonaSpec` is APE's one
chain-of-reasoning type: `as_cor` carries it to APE's `ChainOfReasoning` — its moves with every cue phrase, its blurb
and its decision — and `from_cor` brings one back, the same spec: the cues travel as a list aligned to the moves, never
keyed by a move's name, and the paragraph skeleton is written move by move, so two moves of one name each keep their
own; its `decision` is the held move when none is given,
and its prime names the decision when it differs from the held move. A rune chain holds at least one focus and a held
move, so `cor_chain` refuses a persona of fewer than two moves, naming it, before any parser meets its chain — and with
it every door that makes a chain from a spec: `package`, `prime`, `prime_text` and personacc's skill. The skill `package` writes and the `prime` are
each a persona syntax corcc declares (`forge.py`'s `CorSkillSyntax` and `CorPrimeSyntax`, §6), filled from the spec's
chain of reasoning and rendered; `prime_text` is the prime's sections joined as text, which personacc's skill carries for
each of its CoRs. `packages/corcc/tests/test_corcc_on_ape.py` proves the spec carried to APE's type and back with
several cues per move, the decision, both syntaxes' language and legend, the skill and the prime read back to their
sections, two moves of one name each keeping their own cues there and back, and a persona of one move refused at every
door that makes its chain. Seed personas: **BANDIT**
(`Task → Recall → Decide → Execute → Reward`, the ChainSelector — given a task it exploits a proven chain
or explores by constructing one; the default CoR everywhere), **EINSTEIN** and **FEYNMAN** (flavours: each
one proven chain).

**SCCC** (`packages/sccc`) compiles **skill chains**: `[ac:x] ⇒ [cor:y] ⇒ [skill:z] ⇒ |Result|` — a
sequence of attention chains, CoRs and ordinary skills, rolled up into one `SKILL.md`. It forges the
sequence grammar (scope `sc:<name>`), lints a sequence through the base's one gate (§4), each step's name and each result's read
as one word, since a skill is named as its author named it and no name is part of the notation, refuses to package one that is
not a single chain of steps and held results, resolves every step to a skill dir on disk (the
given skills folder first, and the user's `~/.claude/skills` and `~/.claude/plugins` only when that folder leaves a
step unresolved, since they hold every skill a person has) and refuses to
package while any step is missing. The rollup is written by the **skillchain** module
(`packages/skillchain-compiler`, import `skillchain`), which is also a standalone CLI with its own `.chain`
syntax: skill steps, captured results, and reasoning bridges between steps.
A step resolves to the package itself, never to a tree's copy of it: a roll-up writes its organizing tree into the
same skills folder, every node of it a copy of a package under the package's own name, so SCCC reads the folder as
its packages alone — every `SKILL.md` under a folder that holds a `skilltree.json` is left out — and a system minted
again into a folder that holds its tree describes each step by its package. A skills folder that is itself a tree's
root gives its nodes.

A sequence may hold a **choice step**, `[choice:<node>]`: it names a node of the agent's tree whose children are the
proven options for that step, so it resolves to that node's folder rather than to one skill, and the roll-up writes it
as the instruction to recall the options under that node's coordinate, read their grades and run the best fit (§8, THE
GENERAL AIOS). `sccc package <name> '<sequence>' --skills <folder> --out <folder>` compiles a sequence by command, the
folder one of skills or an agent's own. The node is found by one rule, `sccc.choice_node`, the one an AIOS reads its options by too: a node of
any tree in the skills folder, its children the options with their coordinates; else a folder of that name — a
materialized node's coordinate prefix ignored — whose skill folders are the options, each named without its
coordinate; a folder no program's source lives in (`sccc.forge.SKIP`: `.git`, `node_modules`, `__pycache__`, `.venv`,
`.pytest_cache`, `dist`, `build`, the one set an AIOS's walks leave out too) holds none. A skill step resolves to its package, and to a tree's node only where no package holds it.
`packages/sccc/tests/test_choice_step.py` proves the step's grammar, its resolution to a folder and to a tree's node with
its coordinate, its roll-up as the instruction to choose, and its refusal of a node that holds no option.

Minting a chain through these doors, never by hand, follows `.claude/rules/22-seq-mint-attention-chain.md`.

**COMPILE A COMPILER.** A new kind of chain needs no code. A person writes one file: the kind's name, how its chain is
read (each part as it is written, and their order), how it is written (the text a skill of it carries), its example
chains, and at least one chain it must refuse. `chaincompiler compiler new <file> --out <folder>` makes the compiler: a
package beside accc and sccc, on the base's own forge, with its command, its examples and its tests. It tries itself
before it writes: it takes every example, refuses each one with an arrow taken out and every chain it was told to refuse,
and where one comes out otherwise it says which and writes nothing. What a made compiler writes is a skill folder, so it
stands in a skill chain like any other.

**A made compiler is a skill too.** Its folder holds a `SKILL.md` that says what it makes, how its chain is written, what it
must refuse and the command that runs it, and that carries the compiler's file whole. So a compiler goes wherever a skill
goes: into a tree, onto a marketplace, into an agent (§8, A SKILL GIVEN). `chaincompiler compiler use <compiler> <name>
'<chain>' --out <folder>` compiles a chain with a compiler nobody installed: its file, its folder, or its page wherever it
stands, in an agent's tree too, where only the page is.

**COMPILE A METACOMPILER.** What a family of compilers shares and what each fills in is found by comparing their files.
`chaincompiler compiler family <name> <compiler> <compiler> … --out <folder>` writes both: the family, and a blank form
that asks for what its compilers differ in and for nothing else; `compiler new <form> --family <family>` makes the
compiler. The family gives each of its members back exactly, or it is not written; compilers that share nothing are no
family; and a form that says a shared thing otherwise is refused, each such thing named. accc is made again this way, from
a family it is a member of and from one it is not, and passes its own tests; what the made one does otherwise is listed.

**MAKE A THING OF ANY KIND.** A chain is one row of steps. A thing made of parts that have parts of their own, a workshop
whose repairs each need their crafts, is told in one file as well: `[kind]` says what such a thing is made of, how each part's line is written, how
its page is, and texts that are no such thing; `this` holds the thing itself, in plain lines, what belongs to a part indented
under it. `chaincompiler build <file> --give <agent>` makes its page and puts it in the agent's hands, in one command. How a line
is read and how it is written are one text, read both ways (`chaincompiler.kind`, `Line`), and every line is written again and
read again before it counts. No code names a kind: what a kind is stands in its file alone, so the next one needs none. `build`
runs nothing a file says. What it writes is still a page an agent follows, so a file from somebody else is read before its page is
given to one. The page ends with the
file it was made from, whole: it goes wherever a skill goes, and `build` takes it in the file's place. A blank named in `held` says
the names of skills, and one the agent does not hold is refused before anything is written. So is a thing that has the name of
anything the agent holds, but the one of the same kind that `build` gave it before, whose place it takes.

**WHAT A CHAIN REQUIRES AND MAKES.** A step's page may say in its frontmatter which parts it `requires` and which it `makes`, by plain names. The two words and
what they mean are the Tower's (`base/tower/the-tower-class/tower.py`, `Level`): a level waits until every part it requires is there, and has closed when every part it makes is.
A chain of such steps says of itself what comes from outside, worked out by the compiler and written by nobody: every part a step requires that none before it makes. Two steps that make one part,
and a step that requires what only a later one makes, are refused. `chaincompiler chain new <file>` makes such a chain from one file. The Tower's level waits and closes when it is run; here the two words are text on a page.

**Where a chain needs a person, its page says: stop and ask.** The page tells each step with what it requires and what it makes, and what comes from outside. Whoever follows it
never gives such a part himself: before the step that requires it he stops, asks the person he works for, and goes on with the answer. If nobody is there, he ends and says what he waits for. That is a sentence, and
nothing more: ChainCompiler keeps no record of the answer, names nobody who may give it, and offers no way to ask. The program the agent runs in has its own. A step that broke ends the chain, and he says which one and why.

**THIS IS THE AUTONOMY MANIFESTO'S PATTERN, said in the chain's language.** The manifesto is the author's paper on how work that a person runs step by step comes to run by itself: one and the same work, a gate in it
where somebody has to answer, and a higher grade that changes who answers there and never the work. *A slot, and what fills it* is a part a step `requires`, and what `makes` it; *the gate* is a part no
step makes, asked for from outside. *Who staffs it* and *the record* stand outside the chain, with whoever runs it, so the same chain serves a person today and a model tomorrow, its files the same. *The maker*, a
whole maker of things told in one file, is COMPILE A COMPILER and MAKE A THING OF ANY KIND above, for a chain and for a thing.

`chain beside` lays skills side by side and names each part one requires that none makes, and the other way round, by the names alone.

**No page holds what Claude Code acts on by itself.** As a skill's page loads, before a model reads a word, Claude Code runs a command
in backquotes after an exclamation mark, and a fence opened with one, and hands over the file named after an `@`, inside a fence of
code too. Any words may come into a page, from a chain, a compiler's file or a thing's, so every page made here is asked for these in one
place, `chaincompiler.skillpack` (`acts`, `refuse_acts`), and refused with the line. `skillchain` and the
exchange (§15), which stand beneath the base, ask by the same pattern, and a test holds the three to one. `$ARGUMENTS` and `${CLAUDE_…}` only change words
and stay. A skill given to an agent as it stands (§8) is not asked: it is its author's.

None of these makes a tree, and none holds anything of a tree. The files' form, the text's, the steps of the commands and
that list: `design/the-deep-compilers.md`.

**The files.** `design/files-tiers.md` — the files of the base, the chain compilers, the roll-up writer and the agent
tier, their tests among them.

## §6 Personas — personacc and personapack

**personacc** (`packages/personacc`) compiles a whole persona. A `PersonaBundle` is description blocks + a
set of attention chains + at least one CoR that uses them. A `Block` is a kind (any string), a language
and a body; a body that parses as a chain in its language grades `chain` and is melt-gauged like a CoR,
anything else grades `prose` and is reported. `lint` checks the notation, `uses_them` checks that the
CoR's moves appear as foci in the bundle's chains (warnings by default, violations with `strict=True`),
`package` writes one `SKILL.md`, and `seat` returns the keyword arguments `make_gba` takes (§8): the first CoR as
the agent's own chain of reasoning, and every further CoR as a seat — `make_gba` seats each as a branch of its own, a
lord with its `CLAUDE.md`, its CoR and an attention chain of its own moves, so an agent made from a bundle of several
CoRs holds every one, each reached by reading into its branch.

A persona may be written as a file (`bundle_of`): JSON with its `name`, its `blurb`, its `moves` with their cues, and the
`blocks` that say who the agent is. The command `personacc role <file>` prints the role an agent carries, which `gba new
--role` takes (§7), and `personacc package <file>` writes the skill; both hold the persona to its notation first, and one
that fails is refused with nothing written.

**personapack** (`packages/personapack`) is a library of ready bundles. Each `PackEntry` carries the
bundle, its invocation terms, provenance, an activation grade — `seed` < `proven-in-forge` <
`tested-with-receipt` — the receipt behind the grade, and its domain. It holds ten: the three seed
personas, five proven in the forge (Aegis, SdnaSynth, OfferAegis, FrameBudgetGuardian and ParamitaReader), and two
tested with a live model (Bodhisattva and SamayaReviewer).
What stands behind a grade is in the package, so a grade is checked from an install and a receipt names nothing an
install lacks: `proven-in-forge` by `personapack.prove(<name>)`, which seats the persona through `make_gba` in scratch
space and reads the agent closed (chainaios brought by the extra `forge`), and which the package's own test runs on
every entry; `tested-with-receipt` by `packages/personapack/src/personapack/evidence/`, shipped in the wheel as package
data and reached as an entry's `evidence` — for Bodhisattva the script that seats it, the task the seated session was given
and what it wrote; for SamayaReviewer the file it reviewed, the defects planted in it, what it found and what a
session without the persona found. A persona carries the grade the evidence in that folder supports.

**Where the persona stands.** A [persona](../prompt-engineering/design/terms.md#persona) is made of
[persona blocks](../prompt-engineering/design/terms.md#persona-block), and its base is APE: the prompt builder below
ChainCompiler, the PAIA builder above APE, ChainCompiler above both. personacc, corcc and the glyph persona are
compilers of persona blocks, and every persona text ChainCompiler writes renders through APE's persona template,
never as text of its own: a `PersonaBundle` is a [persona syntax](../prompt-engineering/design/terms.md#persona-syntax)
declared on that template — its description blocks the syntax's open list of kinded blocks, each a kind, a language
and a body, the kind any string and its block headed by it, while the name the block is marked by is that kind where
APE's markers take it and it names no section of personacc's syntaxes, else a name made from it that no kind can be
(`marker_kind`); its attention chains and the chains of reasoning that use them its chain sections — and corcc's
`PersonaSpec` is APE's one chain-of-reasoning type, its moves with their cue phrases, its blurb and its decision. The
syntax holds at two grains: its layout, and the [persona language](../prompt-engineering/design/terms.md#persona-language)
its sections are written in, one language for the persona with its legend given in a section or a carried rule, each
language registered in APE with its gate, so a block that drifts out of it melts. corcc's chain-of-reasoning skill and
prime, personacc's skill and role block, and the GBA builder's role blocks for the bandit, a seated persona and a branch
lord are each a syntax ChainCompiler declares and fills. Every persona they make validates against the PAIA builder's
persona spec before it is seated (`../../application/paia-builder/design/types.md`, P4). The skill set, the tool set
and the identity an agent carries are parts of the agent, not of its persona (the PAIA builder's registry, the parts
of an agent). `role_block` renders the stack into the text a seat's `CLAUDE.md` carries, the
[persona carrier](../prompt-engineering/design/terms.md#persona-carrier) a GBA's folder holds.

**The syntaxes ChainCompiler declares.** Each persona text ChainCompiler writes is one of these syntaxes filled and
rendered, declared through the base's `syntax` module (§4) and registered in APE by name; each is written in the rune
chain, `LANGUAGE = "rune"`, save the glyph persona's, and carries its language's legend in its `legend` section,
APE's mode instruction in `modes` — when the agent becomes aware of work, it loads the persona for that context at
once if it does not see it loaded, a summary or a note saying it was loaded counting for nothing, and the other
personas the agent carries are named after it, each with the page that is read to become it (`gba.py` `_lords_named`) — and its own sections in the order given:

| syntax | declared in | sections | the text it writes |
|---|---|---|---|
| `corcc_skill` | `corcc/forge.py` `CorSkillSyntax` | intro · cor · legend | corcc's chain-of-reasoning skill (§5) |
| `corcc_prime` | `corcc/forge.py` `CorPrimeSyntax` | head · cor · syntax · legend | corcc's prime (§5) |
| `personacc_bundle` | `personacc/forge.py` `PersonaBundleSyntax` | intro · blocks_head · blocks · acs · cors · legend | personacc's skill: the description blocks as kinded blocks (`TitledBlock`, each under its kind as a heading), the attention chains, each CoR's prime |
| `personacc_role` | `personacc/forge.py` `RoleBlockSyntax` | header · blocks · legend | `role_block`, the role a seat's `CLAUDE.md` carries |
| `gba_bandit_role` | `chainaios/gba.py` `BanditRoleSyntax` | identity · equipment · legend | a GBA's `CLAUDE.md` with no persona seated (§8) |
| `gba_seated_role` | `chainaios/gba.py` `SeatedRoleSyntax` | identity · gauge · legend | a GBA's `CLAUDE.md` with a persona seated at its root (§8) |
| `gba_lord` | `chainaios/gba.py` `LordRoleSyntax` | identity · gauge · scope · up · legend | a branch lord's `CLAUDE.md` (§8) |
| `gba_given_role` | `chainaios/gba.py` `GivenRoleSyntax` | role · legend | a role a caller gave as plain text (§8) |
| `bandit_persona_aios` | `chainaios/bandit.py` `PersonaAiosSyntax` | identity · algebra · kb · improve · loop · legend | the persona AIOS `CLAUDE.md` a roll-up writes (§7) |
| `hba_role` · `hba_seat` | `chainaios/hba.py` `HbaRoleSyntax` · `HbaSeatSyntax` | identity · legend · identity · steps · returns · legend | the HBA's `CLAUDE.md`, and the body of each of its two seats' agent definitions, beneath the frontmatter Claude Code reads (§8) |
| `cog_role` | `chainaios/cog.py` `CogRoleSyntax` | identity · workflow · legend | the COG's `CLAUDE.md` (§8) |
| `glyph_persona` | `chainaios/persona.py` `GlyphPersonaSyntax` | identity · legend · workflow · walk | a compiled glyph persona's body, written in the glyph language (§7) |

A text a syntax rendered reads back through the same syntax to the sections it was made from, and a syntax built again
from its declarative spec (`spec()`, APE's template's) renders the same text: a description block is `TitledBlock`,
registered in APE's block registry and the type of both personacc syntaxes' `blocks`, so it comes back headed by its
kind. personacc's language
registry is APE's: `LANG_GATES` is APE's `LANGUAGES` itself, `register_lang_gate` registers through APE's
`register_language`, which refuses a name registered already, and `lint_blocks` grades and gates every block through
that registry (`grade`, `gate_body`), so a block drifting out of its language melts through the gate APE's persona
`check` runs too. In the rune language a body is its own chain and nothing else: a body holding a chain grades `chain`
and is gated as that chain's canonical form, so prose before, after or between its foci is drift and melts; a body
holding no chain grades `prose` and is reported. `packages/personacc/tests/test_personacc_on_ape.py` proves a bundle rendered through its syntax and read
back, a gate registered through personacc being the one APE's registry runs, a taken name refused, a drifting block
melting, a block of any kind rendered through both syntaxes headed by its kind, both syntaxes built again from their
spec rendering the same, and personacc's two syntaxes' language and legend.

**The files.** `design/files-si-personas.md` — the files of the self-interpreter, personacc and personapack, their
tests and evidence among them.

## §7 The agent tier — `chainaios`

`packages/chainaios` builds on the chain compilers and installs the `chaincompiler` command (`layers`,
`demo`, `persona`, `persona-step`, `compiler new|use|family`, `parts`, `gba new|construct|give|mint|search|check|hba|rebuild`, `tree order`, `build`, `aios new|adopt|check|show|choose|grade|gap`,
`cog new|flow`, `agent seat|call|record`, `done set|show|check`).

- **`construct_language(domain, ac_chain=, cor_persona=)`** mints a domain's attention chain, its CoR (the
  BANDIT unless one is given) and a skill chain over both — three skill dirs in one call.
- **The constructors forge strict.** `construct_language` and `roll_up_algebra` — and so `make_gba`,
  `construct_into` and the commands over them — forge each attention chain with its vocabulary pinned and gate the
  chain against the language made from it before it is packaged, refusing a chain its own gate refuses;
  `strict=False` forges the shape alone (§3). That language is made of the chain alone (`replace=True`): a name
  minted again with another chain, into a store that already holds its language, gets the new chain's language.
- **`chainaios.persona`** is the front end for a glyph-persona program: its `[VarDefs]` become a GlyphSteer legend
  (`legend.json`), its numbered `⚙️` steps a workflow (`workflow.json`), each step its whole text — the first marker on a line starts a step, any other there is text, a step is everything up to the next one's, and the last ends at a line that opens on the close of a tag the step never named, or at a header the program is read by — with its control flow read from its first line, the line it is marked on, its `[ROLE]` header a `SKILL.md`, and a
  legend chain is gated through GlyphSteer's grammar. A text holding none of the three is refused. The workflow is walked: `Workflow` is a cursor over the steps
  that follows their control flow — a step marked `🔁` with a range sends the walk back to the range's first step
  and counts a round, and the step after it, the terminal one, is reached only when the user confirms and only
  after a whole round; a step marked `🔁` is a loop whatever its range names, and a loop never leads on: where the
  workflow has no step of the range's first number up to the loop, the walk goes back to the first one it has past it up
  to there, and to the workflow's first step where there is none — and `chaincompiler persona-step <folder>` keeps a walk in the persona's folder between an
  agent's turns, saying which step to perform now. The agent performs each step; the walk holds the order. It lives
  in the agent tier because it needs GlyphSteer, and the base imports nothing from beside the tiers (§2). The
  compiled persona's body is `GlyphPersonaSyntax` filled (§6), written in the glyph language, which `chainaios.persona`
  registers in APE at its first import with its gate: a run of glyphs joined by one arrow (`→` or `⇒`), nothing else
  between or around them, so prose hidden between glyphs is a violation.
- **`roll_up_algebra(domain, atoms, persona=)`** mints one or more attention chains, a CoR (the BANDIT
  specialized to the domain, or the given persona), the skill-chain rollup, and a persona folder
  (`CLAUDE.md`, `PersonaAiosSyntax` filled, §6, whose legend section is the rune chain's; GlyphSteer's grade vocabulary,
  `legend.json`, which the `CLAUDE.md` names its grade vocabulary so the two are never one word; `kb/`), then organizes
  them as a SkillTree and validates it. The
  result is a `BanditChainSystem`, and it is **closed** when every artifact is a skill dir and the tree
  can be walked with zero violations. The persona carries two standing instructions: keep a graded knowledge
  base of every run, and read it back through GlyphSteer to recall the best-graded chains — filing a
  goldenization request (§9) for a chain that earns the top grade twice, never promoting it itself. The folder is
  written once, when the system is minted, and re-applying a GBA never writes it again, so a change to the writer
  reaches every committed persona folder — under `personas/` and under each GBA's `.<name>.src/personas/` — only by
  writing each again from the inputs it was rolled up from. `scripts/tests/test_persona_aios_texts.py` reads every
  persona folder the git tree holding this repository tracks — the source home's whole tree, the writer's folders in
  other projects among them, or the repository alone in a clone — reads each `CLAUDE.md` back to the inputs it was
  written from, writes the folder again from them in a scratch folder, and refuses, naming it, a folder whose three
  written files differ from that fresh write by a byte, or whose text reads back to no inputs; since the writer writes
  `legend.json` and names the grade vocabulary only where glyphsteer, chainaios's optional extra `legend`, is
  installed, the test is skipped without it, naming why.
- **`hierarchicalize(workdir=)`** applies that roll-up to every component the system is made of — accc,
  corcc, sccc, glyphsteer, skilltree, si, honeyc, rulecatcher — and assembles one master tree: the
  system's own granular view of itself. `components=` gives it another thing's parts, each with what it is and its chains,
  and `chaincompiler parts <file> --out <folder>` reads them from a JSON file, so anything made here has such a view by a
  command.
- **`chainaios.detectors`** registers five detectors under SkillTree's entry-point group `skilltree.detectors` — an
  AIOS, a skillchain, a chain of reasoning, an attention chain and a syntax (§10).
- **`chainaios.record`** keeps the record of every agent `make_gba` makes on a machine — one JSON file,
  `chaincompiler-aioses.json`, under Claude Code's configuration folder, or the path the environment variable `CHAINCOMPILER_AIOS_RECORD` names — which the
  navigator reads (§14). A row names its agent by its domain — what it was made to be — and by its folder's name only
  when it has none, since an agent made at `<project>/agent` is not named `agent`. Every agent made is on it, whoever
  made it and from wherever: a record that cannot be written
  never fails a make — `make_gba` reports whether its row was recorded — and `carry` takes the rows of another record
  file into the user's, which is how what a seated agent makes reaches it (§20). The record holds only agents that are
  there: a read leaves out every row whose folder no longer holds its manifest (`aios.json`, or a GBA's `gba.json`), and
  each write of the file leaves it out too, so a removed agent leaves the record with its next write. A row also says
  when its agent was made (`at`), so an agent made again at its folder is told from one that was there. Many programs
  write the record at once — every make, each launcher, each call — so each write is one writer's, by the
  market package's `onewriter` (§15): no row is lost to another writer, and no reader finds a
  part of a file; where its folder takes no new file the file itself is written, and a name that is no file on
  disk (`/dev/null`) keeps no record. What the file holds that is no row of the record's, and what another program put in a
  row, stay as they stand, and a file that is no list of rows is put aside beside itself, never written over.
- **`chainaios.slot`** is the agent slot: the binding, the launcher and the call (§20).
- **`chainaios.aios`** is the general AIOS, the one object every maker calls: what every agent shape of §8 is a case of
  (§8, THE GENERAL AIOS). With it chainaios is the SDK of this layer — every operation an instance offers is a function
  of it, and the repository's scripts that do SDK work call it instead of holding the work themselves (§17). Its file
  is `packages/chainaios/src/chainaios/aios.py`: `Aios.make`, `adopt`, `load`, `check`, the two places, and the
  choice points read through `sccc.choice_node` (§5); its tests, `packages/chainaios/tests/test_aios.py`, adopt a
  folder someone else made and prove every law of THE GENERAL AIOS (§8) on it, the choice point in a nested tree
  among them.
- **`chainaios.maker`** makes an agent out of the folder of its sources, and makes it again over itself: `Sources.read` and `make`, and
  `chaincompiler build <folder>` over them (§8, AN AGENT OUT OF A FOLDER).
- **`chainaios.tree`** (`packages/chainaios/src/chainaios/tree.py`) is the door any instance builds a tree from
  source folders through — `build_tree` roots the folders under one node and materializes the tree with
  coordinates, refusing a source with no skill or no description, each child under what an `order` says it is a part of (§10) — which `scripts/build_dev_skills.py` calls (§17);
  `packages/chainaios/tests/test_tree_door.py` proves it and the GBA rebuild from its own manifest that the scripts
  call.

**The files.** `design/files-tiers.md` — the files of the base, the chain compilers, the roll-up writer and the agent
tier, their tests among them.

## §8 The agent shapes — GBA, COG, HBA and the lattice

An agent shape is a folder an agent goes to and becomes: reading a file inside it makes Claude Code inject
that folder's `CLAUDE.md`, rules and skills (`.claude/rules/02-the-autoload-mechanism.md`). There are
four, each made from the one before it.

**Stage 1 — the GBA** (General BanditAgent, `chainaios.gba`). `make_gba(domain, root, atoms=, persona=,
role_block=, rule_blocks=)` writes a persistent folder: `CLAUDE.md` (the role), `.claude/rules/` (the
loop, the law, the knowledge-base reward record, self-expansion), a coordinate-addressed SkillTree of the
gated chains, `kb/`, the `bandit-chain-system` skill, a rebuildable search index that names each page from the agent's folder, and `gba.json` — the
manifest, which names every gated body relative to the folder. The bodies live in the sibling folder
`.<name>.src/`, so a GBA rebuilds wherever it is copied together with that sibling, and a rebuild refuses
when a body is missing rather than writing a stub in its place.
`construct_into` is the explore arm made to persist: it mints a new chain system, adds it to the tree,
re-materializes and re-indexes. `search` is BM25 over the tree, scoped by coordinate. Every tree change
goes through one path (`_apply_tree`), which keeps the knowledge base, the agent definitions, its registry with the trust each entry holds, and the
identity across the rebuild. A rebuild keeps the agent's folders in place: SkillTree writes the tree over the one that
stands (§10) — a folder both hold kept, a page replaced, what it wrote for the old tree and the new one has not taken
away last, a file it did not write left, the `kb/`, the registry and the seats' definitions never touched — and
ChainCompiler takes away what is its own, the `CLAUDE.md` of a lord whose branch is gone and a rule the profile no longer
holds; so the agent's folder and every node of its tree are the same folders afterwards, and
a shell standing in any of them keeps its working directory across a construct. A seat that cannot be seated is
refused before anything is written. `seats=` gives
`make_gba` every further chain of reasoning the agent holds beside its own: each is seated as a branch of its own
(`seat_persona`, §6). The identity is the manifest's profile: `role_block=` and `rule_blocks=` persist
there, and a custom `rule_blocks=` REPLACES the four default blocks, so `default_rule_blocks(domain)` returns
them for a caller to extend (`{**default_rule_blocks(domain), "<its own>.md": …}`). `check_gba` — the
`chaincompiler gba check <root>` door — reads `closed` again on disk at any time: every body the manifest names
present; the materialized tree (`skilltree.json`) having the manifest's shape and walkable with zero violations;
every `SKILL.md` in the folder a node of that tree or the `bandit-chain-system` copy, so a skill written into it by
hand is listed as unlisted; every `SKILL.md`'s frontmatter parsing; and every node's `SKILL.md` equal, byte for byte, to what its source
materializes to — the manifest's tree written again into a scratch folder — so a body edited by hand inside the tree
is listed as edited; and `CLAUDE.md`, the lords' pages and the rules equal to the sums the last writing left (§4), so one changed since
is listed as changed by hand. It exits non-zero when any fails. **What a person changes in their agent stays.** `gba give`, `gba
construct`, `gba mint` and `gba rebuild` refuse an agent with such a file, nothing written. `chaincompiler gba keep <root>`
(`keep_by_hand`) takes the words in: the role, a lord's page and a rule go into the manifest whole as they stand, inside the role and
outside it, and every writing after gives them back word for word. A page of the tree is made from its source and is not taken in: that is
said, with the source its words belong to. `gba rebuild --keep-mine-beside` writes the agent as it was made and leaves each changed file
beside itself. An agent made inside the folder, with its `.<name>.src/`
beside it, is checked on its own.
- **Named chains.** Every attention chain is made once, under the name given to it: an atom written `<name>=<chain>`
  is the chain `<name>`, and one written alone is `<domain>-attention` (`-<n>` when several are unnamed).
  `named_atoms` reads the names, for `make_gba`, for `construct_into` and for `chaincompiler gba new`, `gba hba`,
  `cog new` and `gba construct`, the first three taking one `-a` per chain. A name given twice, or one the agent already
  holds — its root, a reasoning chain, its loop, or any chain or persona an earlier make or construct put in its tree —
  is refused, a name given or not, since every one of them is one folder beside the agent and two of one name would be
  one folder; so is a construct under a name constructed before, and a seat of a name another node has, before anything
  is written. What follows a name opens the chain with a bracket, a bar, a brace or a glyph: a bare word, number or quote
  there, as in `x = 1 ⇒ |B|`, is an assignment to the notation and is refused, never read as a chain that lost its first term.
- **An agent made whole by one command.** `gba new` takes the agent's own chain of reasoning (`--persona-json`), who it is
  (`--role`, a text, which `personacc role` writes from a persona's file, §6) and its rules (`--rules`, a folder, each file
  beside the four default blocks or in place of the one whose name it has). `gba new`, `gba hba`, `cog new` and `aios new` make nothing
  in a folder that holds anything (§4), nor where another's file has the place of an agent's sources beside it; `make_gba`,
  `make_hba` and `make_cog` refuse it as well. Where an agent of ours stands, its tree would be written from the chains named this
  time, and every part it was given since would be gone: they say what it holds, and the ways on: `gba construct`, `gba give`,
  another folder. A forge that makes its own agent again from its own sources calls `make_gba`, which writes over an agent of ours in place.
- **A skill given.** `construct_into` makes attention chains; whatever another compiler made — a ritual, a compiled skill
  chain, a compiler (§5) — is given: `give_skill`, `chaincompiler gba give <root> <skill folder> … --under <node> --why <reason>`, whose place somebody has to say (§10, HOW SKILLTREE IS SET UP). The
  page is copied among the agent's sources, in `.<name>.src/given/`, so the agent rebuilds without the folder it came from,
  and becomes a node of its tree. Under a node named with `--under`, made when there is none, the skills given are what a
  skill chain chooses among (`[choice:<node>]`), so an agent that makes agents holds such options as any other AIOS does,
  and so does a sibling it mints. A tree carries pages, so the files beside a page are named and left. A folder that holds
  no skill that loads and a name the agent holds are refused; `--again` puts a skill in the place of one given before, and
  of nothing else. All that is asked for is given or nothing is, and an agent a give failed on is as it was, byte for byte.
  A chain that says what its steps require and make says it on its page too, and what a choice in it chooses from, so an agent
  asks how it stands and hands in from inside its own tree, where `chain.json` does not go (`steps_on`, §5).
- **A refusal leaves nothing.** A make refused or failed on its way — a GBA, an HBA or a COG — leaves nothing where
  nothing stood, a folder that was there and empty empty again, and a COG's chains are judged before its flow is
  written; a folder that held something is never cleared. Every command over these doors says a refusal in one line and
  exits 2 for what it was given, 1 for what is or is not on disk, naming the folder that holds no agent or the manifest
  that cannot be read.
- **The sibling mint.** An agent that needs another agent makes a sibling, never a chain inside itself:
  `spawn_sibling` (`chaincompiler gba mint <root> <name> <chain> …`) makes a whole GBA in the folder beside the minter's —
  its own role, loop, chains, index and `kb/` — and places one skill in the minter's tree, the route, whose body says
  where the sibling is and that reading into its folder is becoming it. Nothing of the sibling is copied into the
  minter; `construct_into` keeps its own job, growing an agent's own chains. A name whose folder already stands beside
  the minter is refused, and a mint that fails while making leaves nothing there.
- **The grant.** Minting is granted, never an agent's by default and never its maker's to give: `spawn_sibling`
  refuses an agent that has no grant file — `.<name>.mint-grant.json` beside its folder, never inside it — which only
  an accepted `mint-grant` request writes (§9). A seated agent's commands write only inside its own folder and the
  project it was given, so it cannot write its own grant; nothing inside an agent's folder counts as one. A person
  files the request and a person accepts it, the two under different names; a grant stays through every rebuild; a
  minted sibling is made without it. An agent whose commands can write the folder beside its own — one run with no
  sandbox — is past what this guards.
  `chaincompiler gba new` stays the plain door a person makes an agent through, and the default rule blocks send an
  agent that needs another one through the mint.
- **Done is a check.** A task handed to agents — one, or siblings passing work across their routes — is finished when
  a check passes against what was made, never when it feels finished. The check is one command kept with the project
  it is about (`chainaios.done`, `chaincompiler done set|show|check`): `done check` exits 0 when the task is done and
  anything else when it is not, 2 when the project carries no check, while `done show` only prints the check, or that
  there is none, and exits 0; every run
  is kept in the check's own record, and the agent slot's call runs it once the agent has ended and reports `done`.
  The check file sits in the project the agent writes in, so the call reads the check before the agent has the
  project and runs the one it read, whatever the file holds afterwards: a file that is gone is written again as the
  check that ran, one that cannot be read is left as it stands, and a run of another command than the file holds says
  which it ran. `done set` reads its own options up to the check's first word; from there on every word is the check's.
  Which agent runs next is judgment; the stop is the check.
- **Lords.** A sub-domain constructed with its own persona gets its own `CLAUDE.md`, scoped to its
  branch, with the way back up to the domain frame — reading into it seats that persona. A sub-domain
  without one stays in the root's region. Lords grow on warrant, never one per leaf.
- **The role blocks.** A GBA's `CLAUDE.md` and each lord's are persona syntaxes filled at every rebuild (§6): the
  bandit's role when no persona is seated, a seated persona's when one is, a lord's from its `_lord` entry. A persona
  seated at the root with no role given is kept in the manifest's profile as its data — its name, its blurb and its
  moves, `_profile.persona` — and its role block rendered from them at every rebuild, so a change to the syntax reaches
  every GBA when it is rebuilt; a role given as plain text (`role_block=`) is kept as given and written through the
  given-role syntax (`as_role`), and a role already rendered through a syntax is written as it is. `role_texts(root)`
  gives the persona texts every rebuild writes — the role block and each lord's `CLAUDE.md`, by their paths in the
  folder — from the agent's own manifest alone, a lord's coordinate the one SkillTree gives its node in the manifest's
  tree, so an agent whose sources are gone, which is never rebuilt, and one whose folders were pruned are still
  answered; `scripts/tests/test_gba_role_texts.py` reads every GBA the git tree holding
  this repository tracks — the source home's whole tree, or the repository alone in a clone — and refuses, naming it,
  an agent whose role or lord text differs from what `role_texts` gives by a byte, save an agent under a folder whose
  `CLAUDE.md` says of it, in a line that begins so, that it is an archive, read and never edited: what a build made on its day, kept as evidence.
  `packages/chainaios/tests/test_persona_texts_on_ape.py` proves every syntax chainaios declares naming its language and
  carrying its legend, the bandit, seated, lord and given roles, the persona AIOS `CLAUDE.md`, the HBA's role and seats
  and the COG's role read back to their sections, a rebuild giving back the same seated role, `role_texts` what every
  rebuild writes and so with the sources gone, and the glyph persona's body written in the glyph language.
- **The `bandit-chain-system` skill** every GBA receives is package data of `chainaios`
  (`data/bandit-chain-system/SKILL.md`), read through `importlib.resources` (`gba.py`'s `_BCS_SKILL`) and written into
  the GBA byte for byte, so an installed `chainaios` carries it as an editable one does. The plugin's `skills/` copy equals it, a file and not a link, and
  `scripts/check_versions.py` refuses a copy that differs (§16). `test_make_gba_is_a_persistent_aios` finds it in a GBA
  and compares its bytes with the package data's, whichever way `chainaios` was installed.

**THE GENERAL AIOS** (`chainaios.aios`). An AIOS is one kind everywhere: a folder that carries a devdir is an AIOS, a
program its harness runs by reading it (§10). `Aios` is that kind as an object, and every agent shape here is a case
of it.
- **A reflective folder, held as one class.** An AIOS is a reflective folder, a term the PAIA builder's registry defines
  (`../../application/paia-builder/design/terms.md`): the object is read from the folder and the folder is what the
  object holds. `Aios` specializes the PAIA builder's base class `AIOS(Package(ReflectiveFolder))`, held there beside
  the specs that validate it, as OnionMorph's `Onion` does, and `GBA`, `HBA` and `COG` are specializations of `Aios`,
  each adding only what is its own (⚠ DIFFERS: `Aios` stands on no class of the PAIA builder's, and `GBA`, `HBA` and `COG` are classes beside it that share its base, `Folder`; §22 says what it waits for). Every read, write and check of an AIOS's folder goes through that one class, its
  check run on every edit, and an operation it lacks is added to it. The paths in the folder and every listing of it are the
  class's base, `Folder`, which stands for any folder a session is started in or works in as well: it holds the walk of what is the
  AIOS's own (`_walk`), and beside it the wider one of what Claude Code takes from a folder (`devdirs`), which asks for no manifest
  and so enters an AIOS made inside. The seat and the call (§20) judge what these find and find nothing themselves. This is part of how an AIOS works here, no step
  beside it, and every layer above takes its AIOS from this one. An AIOS changed while it runs is the ordinary work of
  a runtime above it, never of this class.
- **Two places, two chains.** An AIOS has a workspace, where its main skillchain runs and what it makes is saved, and a
  dev space, where its development skillchain runs and its own program changes: a worktree of its repository, made by
  whoever develops it, never the folder in use. The bandit's two arms are those two places: exploit is a run of the main
  skillchain in the workspace, and explore is a change made in the dev space, which reaches the workspace only as a
  version. A GBA is the case where the two places are one folder, so its explore arm, `construct_into`, writes into the
  agent's own tree.
- **Choices inside the one main skillchain.** The main skillchain is one chain, and a step of it may be a choice point:
  a node of the AIOS's tree whose children are the proven options for that step, named in the chain as
  `[choice:<node>]` — found by the rule the chain compiler resolves the step by (§5), so `Aios.options`, `grade` and
  `check` see the choice point the chain was compiled with. At that step the agent recalls the options under that node's coordinate (the scoped search),
  reads each option's grade from `kb/`, and runs the best fit; when none fits, the gap is written down for the dev
  space and nothing is built inside the run. Every run writes its graded note against the option it ran, so the grades
  a choice point reads are its own options'. A GBA's loop is the case of a chain with one choice point at its top.
- **Make or adopt.** `Aios.make(folder, …)` makes a new one — its `CLAUDE.md`, its `.claude/{rules,skills,agents}`, its
  manifest `aios.json` — and `make_gba` makes the case that owns its folder. `Aios.adopt(folder)` takes a folder that
  already exists as it stands: it reads the folder's skills through SkillTree's skill type and its kinds through the
  detectors (§10), writes only its own manifest, `aios.json`, which names the folder's starting skillchain, its
  development skillchain, its choice points and its two places, and records the folder (§7) — its choice points, unless
  given or kept in `aios.json` as given, are the choice steps of its starting skillchain's `chain.json`, read again with
  each new walk of the folder, so a check judges the steps that file holds when it runs, and written into `aios.json`
  marked `choices_from: "chain.json"`, so a later adopt or load of the manifest follows that file too, and the
  manifest it holds — the one `aios show` prints — names the list it follows; it writes, moves or
  removes nothing else, ever, and a later call on an adopted AIOS keeps to the same — a rebuild writes only what the
  manifest says it wrote. `Aios.adopt(folder, write=False)` reads the folder the same way and writes nothing, not even
  the manifest, returning the AIOS as adopt would record it — the form a viewer measures a folder through. `Aios.load(folder)` opens either, `Aios.check()` runs the detectors' checks on it and the
  manifest's own (every chain and choice point it names exists), and the agent slot seats any AIOS with a manifest
  (§20). The record lists every AIOS whose folder carries `aios.json` or `gba.json`.
- **An AIOS reads its own folder.** Its skills, its kinds and the chains its detector finds it holding are read from
  its folder and the folders under it, down to a folder that carries a devdir — an empty `.claude/` included, since a
  folder that carries a devdir is an AIOS: that folder is another AIOS, read and checked on its own (`Aios.adopt(<its
  folder>, write=False).check()`, or `Aios.load` when it holds a manifest), and none of what it holds is the outer
  one's — so a viewer measuring every AIOS of a tree counts each finding once, at the AIOS it belongs to. A folder
  inside a tree the AIOS holds — under a `skilltree.json` or a `gba.json` of its own, every node of which carries
  `.claude`, the AIOS's own root included when it holds one — is the tree's, and read with it; a folder inside it that
  carries its own `aios.json` or `gba.json` is an AIOS made inside it, read on its own. A name the AIOS itself gives —
  its starting and development skillchains, which its `CLAUDE.md` or manifest names, and the choice points its main
  skillchain names — resolves under its whole folder, through every folder inside it that carries a devdir, since the
  AIOS refers to that skill wherever it lies: a starting or development skillchain stops only at an AIOS made inside it
  (its own `aios.json` or `gba.json`), and a choice point is found by the chain compiler's own rule for a choice step
  (§5), which stops at none; a skill found that way is resolved, never counted among the AIOS's own. The folders no
  program's source lives in (`.git`, `node_modules`, `__pycache__`, `.venv`, `.pytest_cache`, `dist`, `build`) are read
  by none of these walks — nor by the resolution of a skill step a skillchain names in its skills folder (§5), nor by a
  GBA's check — and neither is a folder strictly below the AIOS's own that holds a `.git` of its own — a file or a
  folder: a git worktree's checkout, or a repository nested inside — since it is another copy of a repository, its
  skills never the AIOS's and no name the AIOS gives resolved inside it, a choice point and a skill step included; a
  skill folder that is itself such a checkout, or a link to one, is one of these folders and is never read, while a link
  to any other folder is read through the link as the folder it names; an AIOS
  whose own folder is such a checkout reads it as any AIOS reads its folder. Every finding `check` returns carries the finding's own words: what is wrong, why it is wrong
  and what fixes it, and `chaincompiler aios check` prints all three. An AIOS is measured from one walk of its folder:
  its own skills, its kinds, every name it gives and the chains the AIOS detector finds it holding are all read from
  that walk, made the first time a reader needs it and kept with the AIOS, each folder listed once and each `SKILL.md`
  read at most once by the AIOS's own readers (the detectors read a skill's kind through SkillTree, on their own) and a name looked up by its
  folder's name before its file — so a viewer that adopts an AIOS and checks it walks its folder once, and the detectors
  `check` runs read the folders that walk holds as the AIOS's own. What lies below a folder inside it that carries a
  devdir is walked when a name is looked for and no folder before it, in the walk's order, carries the name; until then
  it is passed by, so an AIOS that holds many others costs what its own folders cost. The measure keeps the paths of the
  folders it met, their times and the skills it was asked for, and nothing of any other file, so its memory follows the
  number of folders and never of the files in them; a `SKILL.md` removed between the walk and its reading is no skill, and stops no
  reader. A caller may name folders below the AIOS's own that no walk of it
  is to enter (`leave_out`, of `adopt` and `load`; a dev space full of checkouts and environments): what lies in them is
  no skill, no name and no choice point of it while that object is held, the manifest does not carry them, and a path
  that is not below the AIOS's own is refused. The walk is kept until `refresh`, and a check that
  finds the folder changed since the walk was taken — a folder, a skill, a manifest or a `.git` added or removed, a
  `SKILL.md` or a manifest the walk reads (a `chain.json`, a `skilltree.json`, a `gba.json`, an `aios.json`) edited,
  in place or not — takes it again, so a check judges the folder as it is when it runs; between checks, an AIOS held
  while its folder changes answers its skills, its kinds, its names and the choice points it read from `chain.json`
  from the walk it took. The AIOS kind's row, and
  ChainCompiler's requirements of an AIOS with it, is the AIOS's own folder's alone: every other folder of that walk
  that carries a devdir is a node of a tree the AIOS holds, read with its tree and never checked as an AIOS of its own.
- **The general makes nothing particular.** The patterns a particular system requires of its AIOSes — a design, a
  board, a map — are that system's detectors, plugged into SkillTree beside ChainCompiler's (§10); `Aios.check()`
  runs whatever is installed and names none of it.

**Stage 2 — the COG** (`chainaios.cog`). `make_cog` writes a Challenger · Generator · Observer flow: a
flow skill in the COG's tree, a role and a rule, and three seats `C/`, `G/`, `O/` — each a GBA — around a
shared `workspace/`. The Challenger mints the frames the Generator needs and places them in its tree, the
Generator uses them to produce, the Observer records what happened for the next cycle. There is no
runtime engine: the agent walks the folders. The flow's source stands beside the COG in `.<name>.src/`, as an agent's do, so its tree is written again wherever the two are copied together; a make
is refused where that folder holds anything already. The COG's `CLAUDE.md` is `CogRoleSyntax` filled (§6).

**Stage 3 — the HBA** (`chainaios.hba`). `make_hba` writes a GBA whose loop dispatches instead of acting
inline: `.claude/agents/select-agent.md` decides between running a proven chain and constructing one, and
`.claude/agents/construct-agent.md` builds the missing chain in its own context window, so the
dispatching agent's context never fills with the material needed to build it. Claude Code's Agent tool
does the delegation at run time. The HBA's `CLAUDE.md` is `HbaRoleSyntax` filled, and each seat's agent definition is
its frontmatter, which Claude Code reads, then `HbaSeatSyntax` filled (§6).

**Stage 4 — the lattice.** `make_cog(seats=)` makes any of the three seats an HBA — the eight `PATTERNS`,
from all GBAs to all HBAs.

**AN AGENT OUT OF A FOLDER.** An agent that is handed on, and made again whenever its maker changes something, has sources: a folder with each of its
parts in a file, and one file, `agent.toml`, that names them and holds none of them. `chaincompiler build <folder> --out <place>` makes the agent of them,
`chainaios.maker` in Python.

| key | what it names | |
|---|---|---|
| `domain` | what it is an agent of; its folder is called so unless `--name` says otherwise, and its families of chains begin with it | has to be there |
| `unit` | the published unit it was made for, by the unit's name and never by a folder | |
| `persona` | a JSON file: its name, a line on who it is, its moves | has to be there |
| `role` | its `CLAUDE.md`, in which `{{PERSONA}}`, `{{MOVES}}`, `{{DOMAIN}}` and `{{NAME}}` are filled in | has to be there |
| `[chains.<family>]` | `examples`, a file of two chains or more, one to a line, the first the one the agent holds; `when`, the line it stands in its tree by | one or more |
| `rules` | files `rule-<two digits>-<name>.md`. One called like a rule every agent gets stands in its place, one with a number of its own beside them; the number of one with another name is refused | |
| `given` | a folder of finished skills, each with its page alone; what lies beside a page does not go along, and the report names it | |
| `order` | the file that says what each of them is a part of, in the form `chaincompiler build <folder> --question` prints (§10); or `as-given`, side by side under the root. Unsaid, nothing is made | with `given` |
| `definition` | what Claude Code calls it by as a subagent, the same four words filled in. Unsaid, one is written: who it is, and when each of its families is wanted | |
| `asked` | what somebody can ASK THE AGENT for: families of its chains and finished skills, by name; its own flow always comes first. Unsaid, it is the finished skills it was given, or, with none, every family | |
| `asks` | what THE AGENT ASKS whoever installs it for: names of files they fill in and give by `--with <file>`; they stand among its rules | |
| `needs` | the first version of ChainCompiler that will do | |

- **The folder says by what lies in it what `build` makes of it.** One word for one act: a file tells a thing of a kind (§5), a folder with an `agent.toml` an
  agent, and what is neither is refused with the ways there are.
- **It is tried before anybody sees it.** Each example is held to a language made from the OTHERS of its family, since a chain held to a language made with
  itself in it passes whatever it says. The agent is made in a folder beside its place and moved in only when every check holds: its examples, its
  tree, each part it was told, its rules and its role to the letter. What `agent.toml` says wrongly is named, all of it at once, and so is what it names outside the folder.
- **Made again it stays itself.** `--replace` keeps its `kb/` and every definition in its folder but its own; the folder as it was, and its sources, are moved whole into
  `.<name>.before-<date and time>/` beside it, for no program can know what somebody changed there. Has it grown chains its sources don't hold, it is refused with their names, until `--discard-grown` says they may
  stay in the old folder alone. At a place where something else stands it is refused whatever is said.
- **Its folder says by name what it was made for, what one can ask it for and how it is called.** `unit` and `asked`, the latter by the names its skills have in its tree, stand in the `_profile` of its
  `gba.json`, which every rebuild keeps, and in what `Aios.load` gives; the definition in `.claude/agents/<its name>.md`.
- **It is on the record of made agents by its place,** never by the folder it was made in, and one that was not placed is on no record.

CompiloApe, the agent that knows ChainCompiler (§20), is made so from its own folder; `examples/lighthouse` is another, quite unlike it, and the one to copy.

**Worked agents.** `personas/chainforge` (diagram construction: a root persona and six branch lords) and
`personas/systemic-archive-narrator` (a root and five) are built through these doors, their bodies kept beside them in
`personas/.<name>.src/`. `examples/nutrition` is the worked example of a whole domain made by ChainCompiler, and the
template for the next one: the dietc compiler as an agent. What must execute stays Python — the arithmetic, the reading
and writing of files, the typed state — as tools the chains call; how to think becomes attention chains (gaps, caps,
safety); the decision which module to recommend becomes a chain of reasoning; and the pipeline becomes a flow the agent
walks, each step calling its tool. A prompt never computes a number, and the agent carries a rule of its own that it is
no medical advice and that the safety check runs before anything is recommended. Its test builds the agent, observes it
closed, and compiles a real day through the tools (`examples/nutrition/README.md`).
`examples/keeper` is a trial piece, no example of all that ChainCompiler does. It takes one thing from a compiler nobody had
to an agent a person talks to: a
compiler of rituals and one of rehearsals, the family of the two and a third made by it, the rituals, the keeper that leads
a person through one step at a time and writes down a wish it has no ritual for, the maker that holds the compilers and
makes what is missing, the view of its own parts, an instance to give away, and the start command. Each floor is one
command, `make.sh` runs them in order, and its test makes it whole and uses it short of asking a model
(`examples/keeper/README.md`).

**The files.** `design/files-tiers.md` — the files of the base, the chain compilers, the roll-up writer and the agent
tier, their tests among them.

## §9 Goldenization — goldenreq

A gauge may detect quality; it may never certify itself. **goldenreq** (`packages/goldenreq`, stdlib only)
is the gate between them. A gauge files a request — kind `chain-golden`, `rule-adopt`, `template-promote`,
`pack-grade-bump` or `mint-grant` (below), the candidate, the evidence, the promotion asked for — onto an append-only queue. A
handler accepts or rejects it; a rejection must carry a reason; every verdict is appended to a verdicts
file in the acceptance-verdict shape, so the verdicts can later train an acceptance model. Only an accept
fires an effect, and none grants more than its request asked for: `chain-golden` appends an `ACCEPTED-BY` line to the
knowledge-base note; `pack-grade-bump` returns the grade asked for, which must be the one step above the grade the
candidate holds, any other refused — the handler states that grade, read on the pack entry (`--held`), since the gate
imports no pack, and the command files such a request only with a grade to be raised to; `rule-adopt` adopts the rules its candidate names (`<rulecatcher store>#<rule id>,…`)
through rulecatcher's own adopt path, so a rule adopted before for the same prefix is displaced and the change is a
decision in the rule's history, made by the handler and sourced to this gate; `template-promote` copies its
candidate, a skill folder, into the canonical set — a folder of skill folders with one index, `canonical.json`,
naming who accepted each and on which request — and refuses a candidate whose name the set already holds with other
bytes. An effect that cannot reach its target raises, and the request stays pending. rulecatcher is imported only
when an adopt is ruled (`goldenreq[rules]`), so the gate itself installs with nothing.

A fifth kind, `mint-grant`, asks that an agent be allowed to mint sibling agents (§8): its candidate is the agent's
folder by its absolute path, its effect writes the grant file beside that folder, and a request that names no asker,
or an accept by the one who asked, is refused, the request staying pending; who asked is known by the name alone,
whatever prefix it is written with (`agent:maker`, `human:agent:maker`), and the agent the grant is for never accepts it,
whoever asked. `goldenreq file <kind> <candidate> --requester <who>` files a request from the command line,
beside `list`, `accept` and `reject`.

**The files.** `design/files-archetype-goldenreq.md` — every code file of archetype and goldenreq.

## §10 Organization — SkillTree and the tree law

SkillTree is its own package and project (`agent-skilltree` ≥ 1.7.3 on PyPI, import `skilltree`).
ChainCompiler uses it to materialize trees, to ask whether a model can walk them (`walkable`: every node loads, every breadcrumb leads somewhere;
`skilltree validate` is the same look, typed), to address every node with a coordinate (`0` →
`0.1` → `0.1.1`) and to search them (scoped by coordinate). SkillTree is a program
beneath ChainCompiler: it holds what its papers describe, lists nothing and names nothing built on it
(`../skilltree/DESIGN.md` §10). **ChainCompiler teaches SkillTree its own kinds by
plugging in a detector** (`../skilltree/DESIGN.md` §4): an AIOS is one kind everywhere — "a folder that carries a devdir
(`.claude` · `.heaven` · `.agents` · `.cave` · `.onionmorph` · `.starsystem`) is an AIOS: a program its harness runs
by reading it" (`../onionmorph/explorer/src/aios.ts`, lines 1–2) — and ChainCompiler's detector adds to that kind
what ChainCompiler requires of one: that it holds a chain of reasoning, attention chains and a skillchain, each a
check whose finding says what is missing and how it is made. Its detector also teaches SkillTree a skillchain, a
chain of reasoning, an attention chain and a syntax — a skillchain by its `chain.json`, a chain of reasoning and an
attention chain by the kind its frontmatter states, a syntax by a folder of example chains. The detectors are
`chainaios.detectors`, registered under SkillTree's entry-point group, so installing ChainCompiler is what teaches a
SkillTree on the same machine. That detector is how ChainCompiler is linked into code for AIOSes and trees: one
SkillTree serves every layer, each layer adds its own detector, and SkillTome adds its own beside ChainCompiler's
(§15). A skill is SkillTree's type (`skilltree.Skill`, `../skilltree/DESIGN.md` §2): every package here that reads or
writes a `SKILL.md` — the detectors, `check_gba`, the market package's metadata gate, the plugin proof's grade, the
chain compilers' step resolution — does it through that type, and none parses the file itself. `scripts/tests/test_skill_files_through_skilltree.py`
holds the fifteen to it: no package's source finds a frontmatter or writes a `SKILL.md` itself, and what the doors
write and the gates judge is what it was before the type carried it. A tree is portable: each breadcrumb names its child relative to the node's own
folder, and the manifest names its sources relative to itself; `skilltree relink --localize` writes
absolute paths after an install.

**HOW SKILLTREE IS SET UP.** SkillTree offers more than any one maker needs. ChainCompiler sets two things about a tree and leaves the rest as SkillTree does it. Both are kept in the agent's own `gba.json`, so every
later writing keeps them, and nobody has to set either.

- **`order`, by default `by-meaning`: a skill stands under what it is a part of, and somebody has said so.** No program knows what a skill means. ChainCompiler sees to it that somebody read the skills, and holds the answer to a
  form. Whoever gives an agent one skill says its place and why (`gba give --under <node> --why <reason>`; the root's name for what is a part of nothing there). Until that is said nothing is written, and the
  answer shows the very lines to type. For several, one text asks for each: what it is a part of, and why (`chainaios.order`, `request`). The agent at work answers it into a file (`--question`, `--told`), or any program that is given a text and answers with
  one (`--ask`). An answer that leaves a skill out, names one twice, goes in a circle, gives no reason or names a heading that holds nothing is refused, each fault named, and goes back to the program that gave it (`read`, `ask`). Several beside each other under
  the root are right where they are a part of nothing else; what isn't right is that nobody looked. Where some belong together and none of them is the whole, a heading, a place that is no skill, names the whole. The reason stays on the node, in the manifest.
  `as-given` puts a skill under the root and asks nobody.
- **`map`, by default off:** each node also holds SkillTree's page of where in the tree one is (`write_maps`). It is no skill: no check, search or list of an AIOS's skills counts it.

What was read from the skills stands in that text as material, between marks made anew each time, and whoever answers is told to do nothing it says; an answer can only place skills, whatever it was talked into. Whoever answers needs no hands, so the program our pages name for `--ask` is Claude with every tool taken away: the text says that a page's orders are not to be followed, and this sees to it that they
could not be. No time is set for the answer, since a person may be the one who gives it: the command says whom it asked, and Ctrl-C ends it with nothing written. The text has a most, 300,000 characters: where the pages are
longer together, the long ones are cut to one length and it is said how many and to how much; where the names and lines alone are longer, it is refused with the number that would do (`--most`). **What it doesn't prove:** that the order is a good one. A form sees that
each skill was given a place and a reason, never that it is the right one.

The commands set `by-meaning`: `gba new`, `gba hba`, `cog new` for each seat; a sibling an agent mints is set up as its minter is. An agent made before, or from Python with no `order` named, is asked about nothing, and `gba check` says in a line, which is no fault, where nobody has said what several skills are a part of. `chaincompiler tree order <folder>` orders any tree: a mask
over skills where they are, the one before kept beside it; a tree in folders, from its sources; an agent's, where it moves what was given and stands under the root unsaid, and nothing that stands under a node, since a chain may choose among what is there.

**Everything done to a tree is SkillTree's to do.** No package here writes, merges, walks or reads a tree by code of its
own; each calls SkillTree's function, and what is ChainCompiler's is what a tree is given and what it is judged by:

| place | by SkillTree's |
|---|---|
| a GBA's rebuild in its standing folder (`gba.py`) | `materialize(in_place=True, keep=…)`: every folder that stays is the same folder, the memory, the registry and the seats untouched |
| a GBA's manifest, `gba.json`, with its lords and its profile (`gba.py`) | `SkillTree.from_manifest(base=…)` and `to_manifest(relative_to=…)`, a node's own further keys kept (`TreeNode.extra`) |
| where a node's folder and skill lie: a lord's `CLAUDE.md`, `check_gba`, the metadata gate, the dashboard | `placed(tree, root)` |
| the breadcrumbs an interpreter follows and an exchange's master holds (`si/runtime.py`, `market/exchange.py`) | `crumbs(skill folder)` |
| a choice point's node, the registry's rows, the dashboard's trees (`sccc/forge.py`, `gba.py`, `market/dashboard.py`) | `SkillTree.load` and `nodes()` |

What stays ChainCompiler's, since it is no tree: how far an AIOS's folder reaches and which folders no walk enters (§8);
the roles, the rules and the lords' texts; which skill a step names; what `closed` means; and an exchange's own format.

The law is `.claude/rules/01-everything-is-a-tree.md`: no bare forest — every set is rooted and every
region reachable from every other. The substrate fact it rests on is `.claude/rules/02-the-autoload-mechanism.md`:
Claude Code loads one layer of `.claude/skills/`, and descending is a Read into the child's folder.
This repository's own dev skills keep that law: they are one tree, `cc-skills/tree/`, eight skills under one root,
and the repository's `.claude/skills/` holds one skill, the entry that names the tree's root (§17).
SkillTree's search, from its 1.0, reads any query — one with no word in it finds nothing, and an operator word is a
word; ChainCompiler's doors to it, `si_search` and `chaincompiler gba search`, ask by one road (`chainaios.found`): the query's words alone,
lowercased, a query with no word answered with nothing, and a name written together, `FindTheDeadWood`, found by its single words as well as by the whole. What the words find as they are
written is always given, in its order; what is found only in a name taken apart stands among it where its rank puts it.

## §11 Retrieval steering — glyphsteer

**glyphsteer** (`packages/glyphsteer`) annotates a corpus with a compiled glyph
vocabulary that steers retrieval twice over — lexically, as a rare ASCII tag that becomes an exact facet,
and densely, as an emoji whose embedding direction nudges the chunk — and strips the markers from the
returned text. Its built-in `GRADE` vocabulary is the grade legend the agent tier writes into every
persona. Its own design is `packages/glyphsteer/README.md`, `implementation_plan.md` and
`packages/glyphsteer/.claude/rules/`. A vocabulary may hold a glyph that is part of another (a skin tone, a variation
selector): one matcher takes the longest glyph first and never two that overlap, and every reader of a code or a text
goes through it — parsing, stripping, the hide check, the HoneyC bridge and the grammar's order check. Stripping removes
the separator with its space and repeats until nothing is left to remove; the HoneyC bridge keeps the code's own order;
merging legends keeps the last author on a clash of name, glyph or derived tag and every entry that clashes with
nothing; the grammar's `lint` refuses whatever in a code is neither a vocabulary glyph nor
the separator before it builds the tag chain rulecatcher reads; and a search reads its query and its facet as text, never as search syntax: a query with no word, and a facet that is
neither a glyph nor a tag of the vocabulary, find nothing.

**What the dense regime is for.** Whether the glyph lifts retrieval in embedding space is a measurement, kept so that it
can be made again: `packages/glyphsteer/experiments/dense_retrieval_lift.py` runs `eval.retrieval_lift_dense` over a
corpus of real reviews, arm by arm, and keeps its result beside it (`experiments/results/dense_retrieval_lift.json`).
What it says decides the design: the glyph's direction in an embedding space is real and too weak to steer a ranking,
the anchor reshape buys the facet only by giving up the topic, and the annotation used as a filter — the lexical
regime's tag — is what steers. A filter ranks only documents that carry the facet, so its facet share is fixed by its
making: the result names it so (`by_construction`), and the filter is judged by its ranking alone. So GlyphSteer steers by
the tag, and the dense regime stays a measurement. It needs no container: the `dense` extra runs the model in the same
Python, and `serve/` holds it behind a small server, a plain program or, where containers run, an image, which answers other machines
only when it is told to and asks nobody who they are.

**The files.** `design/files-glyphsteer.md` — the files of GlyphSteer, its sidecar and its tests.

## §12 The archetype compiler

**archetype** (`packages/archetype`) compiles an archetype as a state machine rather than a name: Persona,
Shadow (the persona's denied inverse), Self (holding both), Odyssey (a succession of journeys, one per
other archetype met, ending in a post-return journey) and Becoming (the next archetype). From one seed it
infers the missing aspects, builds the Odyssey, validates constraints C1–C6 and emits readable text,
triples, Prolog, Cypher, JSON or a `SKILL.md`, every one of them a lens of `emit`. A Self that is its seed's own phrase
is written to hold both Persona and Shadow; any other must carry a word that says so (`HOLDS_BOTH` in `validate.py`), and
one that is the Persona's own phrase is refused (C2). A name holding a quote or a backslash stays one name in Prolog and in Cypher alike.
Its statement language (`parser.py`) is a file of `archetype`, `chain` and `triangulate` blocks: `compile_source`
compiles every statement in order — a chain's Becomings each the next name, a triangulation's three anchors giving the
fourth aspect — and refuses by name what it cannot compile; `archetype run <file>` is its door, beside `archetype
compile <name>`, and both write a skill with `--emit skill --out <folder>`.
Its specification, `packages/archetype/ARCHETYPE-COMPILER.md` (cited throughout the package by section), and its
companion, `packages/archetype/ARCHETYPE-MUSIC-CORRESPONDENCE-MAP.md`, which grades each of its music
correspondences, are in the package's folder. They hold the compiler's own theory and nothing of any system built
above ChainCompiler (§0).

**The files.** `design/files-archetype-goldenreq.md` — every code file of archetype and goldenreq.

## §13 The chapter rung — SkillTome's

A chapter, a volume and a tome are SkillTome's things, and a layer holds nothing of the layer above it. The chapter
rung — the package `skill2framework`, its chain and its six stage skills — is SkillTome's (`../skilltome/DESIGN.md`),
which takes them from this repository's history. This folder holds none of it: no package, chain or skill of the
rung, and the plugin carries nothing of it.

## §14 The self-interpreter — si

**The SI is the one way an agent uses every compiler.** It gives back the steps of using them, bit by bit; it takes what the agent wrote,
compiles and verifies it, and answers with the result or with what is wrong and how to mend it. It is an SDK: three functions of
`chainaios.si`, the same for every thing that can be made. The terminal calls the same three (`chaincompiler how`, `make`, `check`), and a TreeShell makes its
places from the SI's one list, so that entering a place brings up its instructions.

| function | what it gives |
|---|---|
| `how(what="", step="", where=".")` | with nothing, the groups and the things; with a thing, when one wants it, what it is and the first step with an example; with a step, that step |
| `make(what, text="", into="", where=".")` | without a text, the first step; without `into`, whether the text is right so far and what comes next, and nothing is written; with `into`, the thing checked, written, checked again where it lies, and its whole path |
| `check(folder)` | each thing of the list that lies there: right, or what is wrong and where |

Each answers with a text. They print nothing, never end the program, and keep nothing between two calls: the text the agent sends holds everything. What was not done begins with ❌. A wrong text is an answer
and never an exception. The steps are those of using a compiler; the SI never tells an agent to do a step of the chain it made. It takes a text and a name and never a program: one that joins many calls, or carries a check of its own, is written
in Python over the packages.

**One list.** `data/si.json` in the package `chainaios`, plain JSON that is read without importing anything: the three functions once at its head, the groups, and each thing with its name, its line, the
text `how` gives first, its steps, a whole text that passes, its package, its skills for use and for recovery, whether making it starts a model, and which thing it lies over. It is written out from the library, `how` reads this same file, and a gate refuses a stale one.
**A higher level adds its own and can lay it over ours.** The entry-point group `chaincompiler.si`: an entry names a top-level package whose `data/si.json` has the same form, found without importing it; ChainCompiler registers itself there too.
A thing that says `over: "chaincompiler:agent"` takes the name `agent`, and ours stays, unchanged, as `chaincompiler:agent`, so that the higher one can use it. Of two with one name and no `over` the first stands, ours before the others by their entries' names, and the second is named as left out.
**So each syntax ChainCompiler checks by is a setting, and what it ships is the default:** a thing of the list by `over` (`chainaios/si.py`, `Lists.take`), a persona's syntax and its language under a name of their own (the prompt builder's `register_syntax` and `register_language`, carried by `chaincompiler/syntax.py`), a language of chains by its examples (`accc.forge`).
What is laid over never changes the default beneath it. Two things are no setting: the text of plain lines that `make` takes, and which persona syntax each of ChainCompiler's own makers writes in.
A compiler somebody made (§5) that lies where the caller works is known to the three functions too: in that folder, in one below it or one below that, and anywhere in an agent's.
personacc and archetype bring a list each that way, and what a list needs is one module, `chaincompiler.answer`.

**A thing is tried before it is written.** `make` runs it in a folder that is gone afterwards, and writes where it was told only what passed there. An agent's folder as `into` takes the thing into its tree, once the text says of what it is a part and why (`under:`, `why:`, §10).
All of it is written or none: where a maker breaks off, what it had written is taken back, and a file that stood there is again what it was. A page that somebody changed since is never written over; it is told, and stays.
A thing made says in one line where it can go next, from the list (`next`): a chain into a skill chain or an agent, a compiler to the things of its kind.

**A rule, a CLAUDE.md and a prompt are checked as a skill is,** each in the syntax its author wants that kind of document in. ⚠ DIFFERS: a rule is not checked yet, since which parts a rule has, by name, is its author's to say.
- **A prompt is the prompt builder's:** an ordered row of its blocks, with no part that has to be there. `make("prompt")` takes them as the builder tells one, `{"type": ..., **fields}`, and keeps them as its prompt template, a folder whose
  `render_template` gives the same text every time. What the builder lets through is refused here (`chaincompiler/prompt.py`): a field no block has, a slot nobody filled, a block that says nothing, a chain that is none, as a block or in the words of one.
- **A `CLAUDE.md` is a prompt that lies in a folder.** `make("claude_md")` writes it from the same blocks, over nothing that somebody else wrote or changed. `check` looks at every `CLAUDE.md` below a folder, whoever wrote it: each line that sets out to be a chain
  has to be one. Plain words stay plain words. One without a chain is right where it was made here, and counted as not looked at where it was not.
  A broken chain is told with its own words put right, never with a sample, which somebody would take for the mend.
- **A chain in such a text** is a line that begins with a bracket and goes on by an arrow, or any line of a `rune` fence; its steps are in brackets, or a sign alone. A sentence with an arrow in it is none, and neither is code.

**Each thing says by which file its folder is known** (`file`, a skill's page where nothing is said), and `check` goes by it, for the things of a list above ours too. Only a skill goes into an agent's tree; anything else is refused there with where it goes instead. An agent that lies inside another without its sources beside it is a copy somebody packed: it is told as one, and not looked at.

**The navigator** (`packages/si`, the server `si.server`, console command `si-server`, which the plugin's launcher starts through uv, §16) moves among what is made, at the user's own agent, and builds nothing: `si_walk` and `si_reachable` traverse a materialized tree by its
breadcrumbs, resolving each relative breadcrumb at its node's folder; `si_read_skill` finds a skill by name
anywhere in the tree; `si_search` searches it; and `si_aioses` lists the record of every AIOS that person has made (§7), so
the caller never has to know a tree's folder beforehand. A skill, the root among them, is found with or without its coordinate prefix — one that starts at
`0`, as a tree's coordinates do, so a folder named `2024-review` is no `review` — and a folder of exactly the name first.

**A tree handed on.** `tree_to_mcp` writes a tool server's launcher for a tree, which names the tree by its whole path, or, with `relative=True`, from where its own file sits, as one that is handed on has to. `scaffold_repo` stamps an instance of ChainCompiler from a tree;
a person runs it as `si-stamp <name> <a tree's folder or an agent's> --out <folder>`, which checks what it stamped.
What it stamps carries ChainCompiler itself: a `requirements.txt` pinning `chaincompiler-si` at the release, which
brings the library; a `.mcp.json` registering the navigator through uv; and a launcher, `serve_mcp.py`, that finds its
tree from where the folder sits and fails with an error naming what is missing when the tree is gone. It writes the
instance's own registry and, given a parent registry on disk, registers the instance there; given a name, it records it
as the parent's, and it refuses a repository reference or a file that is not there, since a marketplace admits a child
only when the child names it by its own name (§15). An agent in the instance
is bound, launched and called through the agent slot (§20).

**The files.** `design/files-si-personas.md` — the files of the self-interpreter, personacc and personapack, their
tests and evidence among them.

## §15 Exchange, marketplace and federation

An exchange holds several skill trees under one master (the market package's exchange format). The marketplace is a
git repository: `registry.json` lists entries that point at trees, each `unverified` or `verified`. A
contribution is a pull request that adds an entry; `contribute.yml` runs the base branch's copy of the market package's
gate against the PR's data, read-only and without secrets — `registry.py` run by its path, on the standard library
alone, so no install and no outage of a package index can fail it — which admits a valid entry as `unverified`, and refuses one that
holds a secret of a shape it knows, or a field that names a credential, saying which and never the secret, or that changes an entry a maintainer has promoted, whose trust
was given to what it pointed at. An entry the gate admits is accepted as every change to this repository is (§18): it is
written into the source home's `registry.json`, the pull request is closed naming the release that carries it, and it
is public from that release; merged on the public repository, it would be gone at the next publish. Only a maintainer promotes one (`ccmarket promote`). A registry entry can itself
be a child registry, so marketplaces federate into a tree (the market package's `walk_federation`); how it is
held safe is `design/federation.md`. A hosted endpoint, discovery across users and a reputation tier are no part of ChainCompiler:
they are the network's that encloses its marketplace. No entry of the repository's own registry points at a
folder of one machine, which `scripts/check_versions.py` refuses.

**What ChainCompiler's marketplace lists.** Each layer keeps the marketplace of its own kinds. ChainCompiler's lists
what an instance of it makes and holds — an AIOS, a skillchain, a chain of reasoning, an attention chain and a syntax —
beside the kinds its registry already takes (a skill, a tree, an exchange, a tool server, a child registry), each of
them part of the same system. An instance publishes what it makes to its own marketplace by itself, and a stamped
instance's registry joins under its parent's. SkillTome's platform encloses this marketplace and shows it as one filter
of its own; ChainCompiler's never knows it is enclosed. The marketplace's code — the local list, the registry with its
trust levels and its gate, the walk from a registry to its children — is ChainCompiler's, in a package of its own,
and so are the exchange (several trees in one repository under one master) and the reports queue (the record of a
skill that was needed and missing, or should have been used, which whoever improves a tree reads and closes). That package is
`chaincompiler-market` (`packages/market`, import `ccmarket`, command `ccmarket`): its modules are `exchange`,
`reports`, `registry`, `federation`, `marketplace` and the writer they share, `onewriter`, and beside the reports queue it holds the rest of what keeping a tree
takes: `usage` reads the log the plugin's usage hook writes (§16) — how often each skill was used, in how many
sessions, when last, and which skills of a folder were never used (`ccmarket usage`); `dashboard` writes one static
page of a folder's skills — the tree in its order with each skill's uses, the usage table, the skills never used
and the open reports, each with the command that marks or closes it (`ccmarket dashboard`); `metadata` is the gate
on what a skill must hold — frontmatter that parses, a name Claude Code accepts that equals its folder's, a
description of 1024 characters at most, and a stated `domain` or `subdomain` that is its tree's own
(`ccmarket check-metadata`, exit 1 on a finding). The registry's contribution gate and its promotion are the package's
too — the gate is `gate` in `registry.py`, which `ccmarket validate-registry` calls and `contribute.yml` runs from that
one file, and `ccmarket promote` — so no script of the repository holds the registry's logic;
`packages/market/tests/test_contribution_gate.py` proves the gate through the command and through `registry.py` run
alone on the standard library, and the promotion. Publishing writes the one registry document and never a second
local list, and an entry published again at another path points there whole, its `repo` too unless one was given of its
own. The reports queue and every registry are files several programs write at once, so each write — a report filed or
closed, an entry published or promoted, a child registered — is one writer's from its read to its end and lands whole
(`onewriter`): a lock on the file's folder, which leaves no lock file in a repository, then a new file put in the old
one's place; a write whose turn does not come within a minute is refused, saying so; a report's id is one past the highest there, never a count of the rows. An exchange takes a tree with coordinates or without; a child registry is admitted to a federation only when it names, as its parent, the registry that lists it
(`validate_federation`) — one naming no parent is refused like one naming another, since either could be listed under
any registry; `ccmarket exchange validate` exits 1 on an error. A layer that lists kinds of its own gives
them to the same functions (`kinds=`, of `publish`, `validate_registry` and `validate_contribution`), so it keeps no copy of
the check; the repository's own gate takes ChainCompiler's. A registry and an entry whose name is empty are refused. Every
agent `make_gba` makes keeps a `registry.json` of its own beside its `gba.json`, listing itself and each chain it
holds, an entry keeping its trust level across rebuilds. SkillTree, a
program with nothing to list, keeps only what its papers describe (`../skilltree/DESIGN.md` §6).

**The files.** `design/files-market.md` — the code files of the marketplace package and its tests.

## §16 The plugin

**What the plugin carries, in the design.** The plugin delivers ChainCompiler to whoever installs it: its capability
skills and its library, and the Skill OS over the installer's own skills — a usage hook (`hooks/hooks.json` runs
`hooks/log_skill_use.py` through uv after every use of the Skill tool: standard library only, one line per skill opened into
`skill-usage.jsonl` in Claude Code's configuration folder — the one the session's transcript is in — never a failed
tool call), an agent (`agents/skill-improver.md`,
which works the open reports: it makes or fixes one skill per report, checks it, and closes the report) and two
skills for whoever asks by name (`improve-skills`, which hands that agent the queue, and `skill-dashboard`, which
checks a folder's metadata and writes its dashboard, §15); it has no slash commands, since a skill is called the same way, `/chaincompiler:improve-skills`. The agent and the two skills carry no version pin: each
runs `ccmarket` the way the shipped `report-missed-skill` skill says to. It carries nothing of the chapter rung, which is
SkillTome's (§13).

`.claude-plugin/plugin.json` and `marketplace.json` make the repository its own marketplace: the plugin, and the base skill
package it depends on.
The payload is `skills/`: the eight capability skills generated from the compiler build-functions by
`scripts/build_meta_ape_skills.py` (APE's four and the four `*CC`), `make-agent`, `bandit-chain-system`, `glyphsteer`
and `glyphsteer-dense`, `report-missed-skill`, `improve-skills` and `skill-dashboard`, the two style chain systems minted through the doors
(`adam-curtis-narration-style`, `explain-something-fractally`, each with its parts and its tree),
and `bigdog`; `.mcp.json` registers the navigator (below). `make-agent` is the one page that makes an agent: its chains and its role, `gba new`, `gba check`, what comes out, and how the
person starts it, for which `chaincompiler` has to be on their machine for good, since `run.py` lends it for one command only.
Every other page on a chain, a language or a persona leads there, and each page that packages a skill says to describe it by WHEN it
is wanted. Each capability skill opens the base skill package's
`understand-something` before it makes anything, where that package is installed. `plugin.json` names the package as
a dependency, so installing the plugin installs it. Claude Code looks a dependency up in the marketplace the plugin
was installed from and refuses to load a plugin whose dependency that marketplace cannot supply, so this repository's
own `marketplace.json` lists `paia-base-kit` beside the plugin, at its public repository, and the public install list
carries both. `plugin.json` also names the plugin's icon, `assets/icon.png`, rendered from `assets/icon.svg`: an
attention chain, two foci and the held focus. The plugin's
version (`plugin.json`, `marketplace.json`) is the release version (§18), so it moves on every release: an installed
plugin updates only when it does.
`skills/bigdog/build.py` exports rulecatcher's scope with no time in it — no decision's `created_at`, no rule's
last-hit stamp — so two builds of the same inputs are the same bytes, as a compiled skillchain carries no compile
date; `rulecatcher import-scope` reads an undated decision as the oldest (§3).

`plugin.json` names the base skill package by a version range, `{"name": "paia-base-kit", "version": ">=0.2.0"}`:
Claude Code installs a dependency named with a range only from the tags `<plugin name>--v<version>` the dependency's
repository carries, the highest one the range admits, and refuses the install when none does; scalable-publishing's
absorber tags each publish of a plugin unit so (`../../scalable-publishing/DESIGN.md` §2, THE PLUGIN TAG). Claude Code
lists those tags with `git ls-remote` against the dependency's source: a `github` source is read over SSH unless the
installer's environment sets `CLAUDE_CODE_PLUGIN_PREFER_HTTPS`, so a person with no SSH key to GitHub could not install
it, while a `url` source is read at the address it names. So `marketplace.json` lists the base package as a `url`
source, `https://github.com/sancovp/paia-base-kit.git`. The range is the base package's own, never the release's
number: `scripts/set_version.py` moves only the plugin's own version, and `scripts/check_versions.py` refuses a
`plugin.json` whose dependency is named otherwise than this paragraph states.

The plugin carries no `CLAUDE.md` at its root — a plugin install does not load one. An agent the plugin delivers
(an AIOS — an agent in its own folder) ships as an **install skill**: the agent's `CLAUDE.md` is one of the skill's
resources, and the skill's script makes a new folder, named by whoever installs it, that holds that `CLAUDE.md`, and
injects the rules and skills the agent needs. The folder is that installer's own instance, filled out by its
configuration (§20).

**How a plugin install gets its Python: its own packages from its own folder, their libraries through uv.** An install of
the plugin holds the whole public repository, the fifteen packages under `packages/` among it, so what a skill or the
server runs is the code the plugin came with, and a version of the plugin works before its packages are on PyPI and
whatever PyPI holds. uv is the plugin's one prerequisite, and nothing is installed into the user's own Python:
- `run.py`, at the plugin's root, starts all of it, by any `python3`: `run.py --with <package> … python3 <file>` for a
  Python, `run.py --with <package> … <command> …` for a console command. It puts the source folders of the named packages,
  and of every package of ours they need, on that Python's path (an extra's needs with it), and has uv bring the outside
  libraries alone, at the bounds the build files state. A package whose folder is not there is asked of PyPI at the
  plugin's own version. With no network, what an earlier run brought serves. What cannot be had — uv itself, or a library —
  is one plain sentence that says what to do, exit 4, and nothing is started. Everything the plugin starts
  by itself or through `run.py` — the launcher, the server, the usage hook, a command, a skill's Python — starts with `uv tool
  run`, in uv's own environment for tools, and a command imports no file of the folder it is started in (`python -P`), so
  neither an environment, a setting nor a file of a person's project changes what runs.
- `.mcp.json` launches the self-interpreter through the plugin's own launcher, `server/launch.py`, as
  `uv tool run --quiet --python '>=3.11' python ${CLAUDE_PLUGIN_ROOT}/server/launch.py --with chaincompiler-si si-server`
  (`scripts/uvline.py`'s `server_launch`). Claude Code gives a server thirty seconds to answer `initialize`, a plugin
  cannot lengthen that, and the real server cannot meet it on a new machine: there uv first installs the
  libraries it needs, so `si-server` can answer more than a minute after it is started. The launcher needs nothing but the standard
  library, so uv starts it at once, and what it answers before the real server is up is what the real server would
  answer: `initialize` with the protocol version the client asks for when it is one the real server speaks, else the
  real server's newest — the versions are a set, never an order, so a date between two of them is none of them, and a
  client handed a version nobody speaks must disconnect — and the one capability it serves, its tools, as the real
  server states it; `tools/list` from the stored list; `ping`. An `initialize` whose params are not whole — no version,
  no client named, half a character — is the real server's to refuse: it is passed on as it came and answered once that
  server is up. What the launcher answers from, `server/initialize.json`,
  `server/tools.json` and `server/protocol_versions.json` (the versions the real server's `initialize` accepts), is the
  real server's own, written by `scripts/build_server_tools.py` (whose `--check` refuses a stale one), and `si`'s build
  file bounds `fastmcp` to the major they were written under. The real server states the release as its version (`FastMCP("self-interpreter",
  version=si.__version__)`), the version the launcher answers with too, so the stored `initialize` answer moves with the
  version line — `set_version.py` writes it, `check_versions.py` refuses one that differs — and a `fastmcp` release
  inside the bound changes it only by changing a protocol version or a capability. The probe a newer Claude Code opens with, `server/discover`, is refused at once, so it
  goes straight to `initialize` instead of waiting out the probe. The launcher starts the real server behind it as
  `run.py --with chaincompiler-si si-server`: the plugin's own `packages/si`, its libraries in an environment uv resolves
  from PyPI, compiles once and caches; where they cannot be had, `run.py`'s sentence is what every held request is answered
  with. Once the real server has answered its own `initialize`,
  every message passes through unchanged, both ways, as bytes — the real server's transport is UTF-8 and nothing in the
  launcher decodes what passes, so no locale or Windows code page touches it — written to the server by one thread in
  the order it came, never by the thread reading the server's answers. A request that arrives before then waits for it;
  every request the launcher cannot deliver is answered with an error naming why — the server ended before it answered,
  the client closed first, the server's input refused it — and a line that is not one JSON object is answered with an
  error; a server that ends after serving ends the launcher with it.
- Every shipped skill that has an agent run code from one of the fifteen, or from an outside distribution they rest
  on (`agent-prompt-engineering`, `agent-skilltree`), names how a plugin install runs it, once, before its first code
  block, covering every block and command in the skill: `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with
  <package> python3` for its Python, and `… --with <package> <command>` for a console command (a command a
  distribution installs); Claude Code writes the plugin's folder in when it loads the skill. A package of ours is named
  by its name alone, never with a version, which PyPI may not hold yet. A line that needs only an outside distribution
  asks PyPI directly (`uv run --no-project --with …`, `uvx --from …`). The line names every distribution the code it runs imports, a lazy or optional import
  included (`roll_up_algebra` writes its legend only with `glyphsteer` present), an outside one at its lower bound —
  `agent-prompt-engineering>=0.3.0` (§4), `agent-skilltree>=1.7.3` (§10), the bounds `scripts/check_versions.py` holds
  every build file and every uv line to. The same line says that in a clone where `./install.sh` ran, the clone's `python3` runs it, and that a copy
  of the skill outside both — one an agent carries (§8) — has uv bring the newest release from PyPI, so it is true in all
  three places. The wording is `scripts/uvline.py`'s, which the two skill generators
  (`scripts/build_meta_ape_skills.py`, `skills/bigdog/build.py`) write from and the hand-written skills carry.
- A step that needs this repository's source — a script under `packages/*/experiments`, the dense sidecar's compose
  file, a package's test run — says it needs a clone of the public repository.
- A `SKILL.md` under a `.claude/skills/` folder or a package's own folder that carries a shipped skill's name (the
  glyphsteer package keeps one in its own `.claude/skills/`) equals that shipped skill byte for byte, a file of its
  own and not a link nor reached through a linked folder. The dev skills' tree carries four shipped skills as nodes
  under their coordinate names, generated from the shipped files and held to them by `build_dev_skills.py --check`
  (§17).
- The plugin's manifests describe how it gets its Python — its own packages, their libraries through uv — and not as
  `./install.sh`.
- `scripts/check_versions.py` (§18) refuses a shipped skill whose code has no such line, or whose line misses a
  distribution the code it runs imports — the lazy reaches it knows are in its `LAZY` table — gives a package of ours a
  version, or has the installed plugin ask PyPI for one.

**The proof of the plugin**, `scripts/plugin_proof.py`, given the task `scripts/plugin-proof-task.md`, runs on every
release once its packages are on PyPI (§18). Its seat is the base skill package's clean seat, `clean_seat.py`, and its
structure check that package's `plugin_check.py` (`../paia-base-kit/DESIGN.md` §9), found in the installed copy of the
base package — the `installPath` `claude plugin list --json` gives, or a folder `--base-kit` or `PAIA_BASE_KIT` names —
and imported from there, the listing read once a run; a listing that could not be read (the command failing, not
answering within a minute, or answering no list) is refused as unread, with what it did, and never as a base package
not installed; the seat's own listing, read by `install` and `run`, is read through the base package's `read_listing`
where its copy has one (0.2.3 and newer), so a seat's listing it could not read is refused as unread and is a failed
check of `install`, never a plugin not installed — and where its copy is older and cannot tell an unread listing from an
empty one, `install` makes no check of a read and says so in its report; a session's seat takes the base package at 0.2.1 or newer, the first whose seat keeps the tool
servers of the plugin a session is given, and `plugin_proof.py` refuses an older one, naming it. `plugin_proof.py`
keeps only what is this plugin's own — its install checks beyond the general ones (the release's version, every shipped
skill nested ones included, the launcher's files, the server's own package at the release), the check that the session's `python3` imports
none of the fifteen, the seat's own uv cache and usage log, and the grade. The structure check runs on the files the
public repository receives — the publish dry run's clone before the merge, the clone at the publish commit after it —
since this plugin's root is the whole source folder, which also holds what never publishes; its ledger of each
release's payload digest is `workspace/releases/plugin-versions.json`, where the publisher leaves things out, so
recording a digest never changes the payload it records, and the release's digest is recorded there from the clone at
the publish commit. It keeps the seat's discipline: a marked seat in scratch space outside
any folder holding a `CLAUDE.md` or a `.claude/rules/`, an environment holding only `HOME`, `USER`, `LOGNAME`, `PATH`,
`LANG`, `TERM` and `TMPDIR` — the seat's own `UV_CACHE_DIR`, empty, added — the user's settings out, every grade read
from a transcript and the files, never from the session's account.
- **The install** — with an empty `CLAUDE_CONFIG_DIR`, signed out: `claude plugin marketplace add sancovp/chaincompiler`
  and `claude plugin install chaincompiler@chaincompiler` exit 0, `claude plugin list` names the plugin enabled at the
  release's version, and its cached copy holds every shipped skill, the launcher with its `initialize.json`,
  `tools.json` and `protocol_versions.json`, `run.py`, the server's own package at that release, and a `.mcp.json`
  launching it.
- **The run** — a headless session on the user's own login (the install's configuration is signed out), whose only
  additions are that cached copy and its dependency's (`--plugin-dir`, once each, since Claude Code refuses a plugin
  given by its folder whose dependency is not loaded beside it; a seat where either is not installed, or is installed and
  switched off, is refused before the session, naming which), and whose `python3` imports none of the fifteen (checked in the same
  environment before the session). The plugin's server connects — the session's start lists it connected, or still
  connecting (`pending`) and the session is then offered or answered one of its tools, and no note of Claude Code's,
  in a tool search's result, says it failed to connect; that proves the launcher answered, and only one of the
  server's tools answering without an error proves the self-interpreter behind it. Any other MCP server Claude Code
  loads at the seat is named in the proof and granted no tool. The session calls one of the server's tools and gets a
  result that is not an error — on the seat's empty uv cache, after uv installs the server, the seconds from the
  session's start, which `run` records beside the transcript, to that answer recorded with the grade — and it follows one of the eight capability skills, whose Python runs through
  its uv line into the skill dir the task asks for, as that capability packages it — its name, its kind and its chain
  — written by no tool, shell write or Python of the session's own.
- **The grader's negative controls** — `scripts/tests/test_plugin_proof.py` (§19): a baseline transcript passes, and
  so do one whose server was still connecting at the start and then answered and one that also read the plugin's own
  README; one whose server failed to connect or timed out connecting, whose server never came up behind the launcher,
  whose tool call returned an error, whose skill ran its Python without its uv line, whose skill dir was written by hand
  (a tool, a shell write or a write from Python) or is not the capability's output fails exactly that check. Beside
  the grade it holds what `plugin_proof.py` keeps of the base package: the base package found where it is named, a
  folder that is not it refused, a session's seat refusing one older than 0.2.1 and taking one at or past it; each of
  the plugin's own install checks failing alone on its planted fault; and the structure check passing a plugin folder,
  recording its digest, and refusing a planted finding and a payload changed at a recorded version. The
  launcher's own tests, `scripts/tests/test_server_launch.py`, run it against a fake `uv`: it answers before a slow
  server is up and then passes a call through; refuses `server/discover` at once; answers the version the real server
  would; relays text unchanged under a Windows code page and a C locale; delivers held input larger than a pipe to a
  server that answers one message at a time; delivers a burst across the moment the server is ready once each, in
  order; answers with an error a request held when the server ends first or the client closes first, and a line that
  is not one JSON object; and its stored answers are the real server's.

**The files.** `design/files-release-and-plugin.md` — the files at the repository's root, the plugin's manifests, the
workflows, the server and the release's scripts with their tests.

## §17 The project surface

`README.md` is the public face, and nothing is written in it by hand: `scripts/build_readme.py` makes it from its two homes,
`REFERENCE.md`, whole, and `CHANGELOG.md`, whose entries fill the reference's `## Changelog` section. Whatever reads the history reads
`CHANGELOG.md`, and the README where that file holds no version of ours, as in the public repository, whose own `CHANGELOG.md` the
publisher writes until its entry names ours the history. The seven sections before §0 say the same project to a stranger, in the
form the publisher's page template asks for, with the header image `assets/banner.svg`; the page is drawn from them once the
publisher's entry for this project names its template and this `CHANGELOG.md` its history (`"changelog": "own"`). The page links the
reference and the changelog, so it takes the README's place with nothing lost: `README.md` and `scripts/build_readme.py` leave the
folder with that entry, and the two homes stay. Each version's line there is
the one `design/ids.md` has for it. `roadmap.json` is the source of the phases;
`scripts/update_site.py` renders it into `assets/roadmap.svg` and `site/data.json` — generated files are never edited by
hand, and `deploy.yml` fails a push whose generated files are stale. A phase carries in `roadmap.json` what shows each step it
has reached (`shown`) and the version that ships it (`version`); `update_site.py` refuses a phase whose `status` and `shown`
disagree, and leaves both out of `site/data.json` (its test, `scripts/tests/test_update_site.py`). The board,
`.claude/rules/chaincompiler_states.md`, is written by hand and is no source of the site: one table to each flow, each naming
the page that states its steps, the ids of `design/ids.md` in the phase where the thing stands. The flows of making are
`.claude/skills/how-to-make-with-chaincompiler/SKILL.md`, those that change ChainCompiler itself
`.claude/rules/22-seq-change-chaincompiler.md`. `site/` is the GitHub Pages site (the roadmap, a workbench whose
archetypes `scripts/build_pantheon.py` writes from the archetype compiler's own, and the development log built by
`scripts/build_blog.py`, each post stating its day); its home page shows only what is this project's, a count of tests
or a measurement only as the README states it, the way down a tree as the Read tool, never `cat` (§10), and examples that do
as shown when they are typed, which a test runs. `hooks/` and `agents/` hold the plugin's usage hook
(`hooks.json`, `log_skill_use.py`) and its agent, the Skill OS's own (§16); a file in
`agents/` is an agent, so that folder carries no index of its own.
`.github/workflows/` holds the public repository's three workflows — `checks.yml` (§19), `deploy.yml` and
`contribute.yml` (§18 · §15). `server/` holds the plugin's server launcher and its tool list
(§16). `scripts/` also holds the release's own tools — `set_version.py`, `check_versions.py` and `upload_release.py`
(§18), `uvline.py`, `build_server_tools.py` and `plugin_proof.py` (§16), `whereimport.py` (§19), and `release_check.py`,
which a release runs on its tip before its PR is opened: the generated files regenerated in a copy and compared, the
frontmatter of every `SKILL.md`, the greps for every reading the release replaced, for a descent written with `cat` —
searched in `.claude/` and in every package's import roots as its build file declares them — the folders
`packages.find` and `package-dir` name, each package folder a `packages` list names (the flat layout), and a module at a
package's own folder (`skillchain-compiler`'s `skillchain.py`) among them, and a package's `src/` where none of what its
build file names is there, every file it searches read as UTF-8 with a
byte of another encoding replaced, so such a file is searched like any other and stops nothing — and for a machine path, a
dated record under `workspace/records/` keeping the readings it recorded; every proof the release rests on that ran
before it (`--proofs`: its name, the commit it ran on, the paths whose code it reads), refused when that code changed
after it ran; the publish dry run into a local bare copy, and the tee probe of the plugin's launcher (§16, §18) — with their tests in
`scripts/tests/`, each listed in `scripts/CLAUDE.md`. `.claude/` is the working surface for an agent
developing this repository: the rules named in §0 and one skill, `cc-dev`, the entry to the dev skills. Those are one
tree in `cc-skills/`: `cc-skills/src/` keeps the four dev-only skills by hand — `chaincompiler` (orientation),
`archetype-compiler`, `metaformal-self-test` (test by observing real runs) and `skilltree` (a copy of SkillTree's own
skill, naming nothing outside this folder: the papers and the design it would point to are SkillTree's, so it points
to SkillTree's commands' own help) — and `scripts/build_dev_skills.py` materializes `cc-skills/tree/` from them and from four shipped skills
(`bandit-chain-system`, `glyphsteer`, `glyphsteer-dense`, `report-missed-skill`), eight skills under one root, and
writes the entry, through chainaios's door for a tree built from source folders, the one any instance uses; its
`--check` builds the tree again in scratch space and names every file that is not what its sources make, which the release check runs and `scripts/tests/test_build_dev_skills.py` proves on a planted edit.
`assets/` holds the roadmap image, the plugin's icon and its source, and the README's figures.

**The files.** `design/files-site-examples.md` — the files of the site, the worked example outside the packages and
the scripts that write the site's data · `design/files-release-and-plugin.md` — the files at the repository's root,
the plugin's manifests, the workflows, the server and the release's scripts with their tests.

## §18 Home, versions and publishing

The source home is the `base/chaincompiler` folder of the author's monorepo. `github.com/sancovp/chaincompiler`
is its published output, re-synced after every merge that touches the folder by a checksum-compared,
delete-enabled copy: anything that exists only in the public repository is removed at the next publish,
so every change is made at the source home. The copy is made by the source home's absorber, the one publisher, at its
next run on the author's own machine (scalable-publishing's `DESIGN.md` §1 · §2), which then tags the publish commit
`v<version>`, the version `plugin.json` states. ChainCompiler's unit is marked `release_per_publish`, so the absorber
publishes the folder only once that version differs from the one the public repository holds — read at the commit its
newest publish names — and fails its run otherwise: a merge into the folder that is not a release reaches no public
commit. The public repository runs its own workflows — `deploy.yml` (on every push to `main`: require a new changelog
entry, regenerate the site's data and the roadmap's image and fail if either is stale, then publish Pages) and `contribute.yml` (§15). A
branch of the public repository is never merged there: its work is ported to the source home, and the branch is then
closed.

The folder holds only what publishes. What the author keeps out of the public repository lives in the source home
outside this folder and is never published: the steward package is its own project, `not-unified/steward`, and the
internal design, with the public repository's history from before its rewrite and the histories of its closed branches
as git bundles, is `not-unified/chaincompiler-internal`. The public repository holds `main` alone; work found on it is
ported home and its branch closed.

Each package's distribution is named for its folder, save four whose bare names belong to other projects on PyPI:
`accc`, `archetype`, `market` and `si` publish as `chaincompiler-accc`, `chaincompiler-archetype`,
`chaincompiler-market` and `chaincompiler-si`; import names do not change (`market` is imported as `ccmarket`, and
`skillchain-compiler` as `skillchain`). In a clone, `install.sh` installs the fifteen editable with `--no-deps` and their outside dependencies —
`pydantic-stack-core`, `agent-prompt-engineering` ≥ 0.3.0, `agent-skilltree` ≥ 1.7.3 — from PyPI; before them it
removes each editable install of a ChainCompiler checkout's `packages/<folder>` whose distribution the checkout no longer
builds — the name a renamed package carried before, which would otherwise shadow the release in that environment —
named by `scripts/superseded_installs.py` — in the environment whose `python3` runs it, from this checkout or any
other ChainCompiler checkout on the machine, each package's name read from its build file's `[project] name` as TOML,
and nothing from a checkout one of whose package folders has no name that can be read, nor any install of anything
that is no ChainCompiler checkout's package (its test, `scripts/tests/test_superseded_installs.py`, names an old name
beside its rename and a package gone; names no live package however its build file writes its name; and names nothing
installed from elsewhere, nor from a checkout read in part, nor from an install record that is no object); a failure of
that script is reported and never stops the install. A release is proven
by its release flow (`.claude/rules/22-seq-chaincompiler-release.md`): a clean clone of what publishes with
`./install.sh`, the wheel proof before the merge, and after it the install from PyPI and the plugin proof (§16, §19).
A release is whole only when PyPI holds every one of the fifteen at that release's version. A version no part of which is
public may be passed over: a later one merges over it, and publishes its changes and its changelog entry with its own.
Once any part of a release is public, the next merges only when it is whole. A known gap that a proven version mends is
never published first.

**One version line.** A release's version, its changelog entry, is every package's `version`,
every `__version__` a package defines, the plugin's version in `plugin.json` and `marketplace.json`, and the pin in
`.mcp.json` and in every shipped skill's uv line (§16) — the copies of the `bandit-chain-system` skill outside the GBAs
among them, the release re-applying every GBA under `personas/` so each carries the same bytes (§8). Every dependency
among the fifteen, an optional extra's included, is pinned to it exactly (`==`), so one pinned distribution brings the
whole release and nothing newer. Every build file declares every distribution its source imports — a lazy import as an
optional extra — and a build file that declares `agent-prompt-engineering` or `agent-skilltree` declares it at the
lower bound `install.sh` states (`>=0.3.0`, `>=1.7.3`); every other outside dependency keeps the bound its own build
file gives it. `scripts/set_version.py <version>` writes the version into every one of those places, and
`scripts/check_versions.py` refuses a tree in which any of them differs from the newest changelog entry, a dependency
among the fifteen is not pinned to it, a build file leaves an import of its source undeclared (an AST walk of each
`src/`, its outside modules mapped through the gate's `OUTSIDE` table), a build file does not give its package's page on
PyPI its folder's `README.md` (`readme`) and the repository's MIT license (`license = "MIT"`, under a `setuptools` build
requirement of at least 77, the first that reads a license written that way), a package folder lacks the repository's
`LICENSE` (each wheel ships it), a shipped skill's uv line is missing or incomplete (§16), or a copy of a shipped skill
differs; `scripts/tests/test_check_versions.py` plants each refusal. Every
release moves the whole line, whether or not a package changed.

**Publishing to PyPI.** Each of the fifteen is a unit of the publishing manifest — `chaincompiler-pkg-<folder>`, its
folder as `subdir`, `pypi` set, no public repository of its own (scalable-publishing's `DESIGN.md` §4). Nobody uploads by hand, and
nothing here uploads: the absorber does, in the run that has made the release's publish commit. It builds each of the fifteen from a clone
of the public repository at that commit and uploads it, through its own `publish_package.sh`, which refuses a version PyPI already
holds. The order is the manifest's list, which is the order of dependence, and it stops at the first that fails, so nothing goes up before what it
needs: a package whose sibling is missing installs for no one, and names in its metadata a sibling anyone could publish. The next run goes
on at the first that PyPI lacks. PyPI lets one account create four new projects in any 86,400 seconds, and refuses some names outright; a version of a
project it already holds uploads at once, so only a release that brings a new package can meet either. Once a release's upload has begun, the
next one merges only once PyPI holds this one whole, or holds every package of it but one whose name
PyPI refuses, that package renamed in the next release, which is then the line's next whole version. Whether PyPI holds the release is read from each
package's version JSON, never the project's JSON, and the install from PyPI starts only once both forms of the simple
index list the release's files — its HTML page and the JSON form pip and uv ask for first, which PyPI's cache keeps apart
(`Vary: Accept`) — and every package was uploaded longer ago than the index's cache life, its `cache-control` max-age
(600 s): `upload_release.py --whole` reads all of it. Each of PyPI's pages is served through a cache, so in the minutes
after an upload one reader can be served a page's answer from before it while the next is served the new one — the
simple index for up to its max-age, each form apart. So a version that reads 404 in the minutes after its upload
is read again before it is uploaded again (scalable-publishing's `DESIGN.md` §4). Then a fresh environment installs the release from PyPI alone — pip's install report showing every
one of the fifteen downloaded from PyPI — and §19's checks pass from a clean clone at that commit, against those
installs; then the plugin proof runs (§16). In every proof against an install, each package the checks import
resolves into that environment, never into the clone's source.
Before the merge, the release is proven from wheels: from the publish dry run's clone, each of the fifteen is checked
by `publish_package.sh --dry-run` and built by `python -m build` — the same build — into a folder the proof keeps; the
fifteen are installed non-editable from those wheels with the outside dependencies from PyPI, and §19's checks pass
from that clone against them. So a packaging defect, such as a file a package reads
that its wheel lacks, is found before PyPI is asked to hold it.

## §19 Tests and proofs

| check | proves |
|---|---|
| `pytest packages` | each package's own suite |
| `pytest examples/_all/test_all.py` (or `python examples/_all/run_all.py`) | one domain through every package of the fifteen, end to end — persona, compile, gate, construct, organize, steer, interpret, library, archetype, roll up, promote, publish — and a package whose code the run never executes is refused |
| `python examples/_all/bandit_self.py` | the roll-up closes on a domain and on the system's own components |
| `pytest examples/nutrition` | the dietc rebuild: the agent closes, and a real day computes through the tools |
| `pytest examples/keeper` | the keeper, a trial piece, made floor by floor by its own script: both agents close, what is said finds its ritual, a missing one is written down, made by the maker's compiler and given, and another agent is minted only once a person accepts |
| `pytest scripts/tests` | the version gate's planted refusals, the site's archetypes and posts against what makes them, `examples/wisdom_world.py` run to the end of its own check, the plugin grader's negative controls, the server launcher against a fake `uv` and its tool list against the real server, every Python block of the eight capability skills, `bandit-chain-system` and the README above its changelog run alone in an empty folder, the README's roadmap naming every phase, the upload driver against a stand-in PyPI, and the release check's planted findings |
| `python3 scripts/check_versions.py` | the one version line, the build files' declarations, the skills' uv lines and every copy (§16, §18) |
| `lint-imports` | the layer contract of §2 |

`examples/` sits outside `packages/`, so `pytest packages` alone does not run the examples; the nutrition example finds
its fixtures from its own file, so it runs against an installed dietc as against an editable one. A test reaches the
package under test through the environment's install, never a path insert into a clone's `src/`. Each release's counts
are in its changelog entry, and every check passes with no failure, with SWI-Prolog on the path, at the counts the
README's `## Status` states for the release.
Two proofs run these checks against installs, on every release (§16, §18): **the wheel proof**, from the publish dry
run's clone against the fifteen installed non-editable from their wheels, before the merge; and **the install from
PyPI**, from a clean clone at the publish commit against the fifteen installed from PyPI, after it — in each,
`scripts/whereimport.py` prints, inside the test session, where every package resolved, never in the clone, and names each one the install
lacks, failing the session. **The
plugin proof**, `scripts/plugin_proof.py`, follows the install from PyPI: the install into a clean Claude Code and a
headless session there, graded from its transcript and files.
The public repository runs them too: `.github/workflows/checks.yml`, on every push to `main` and every pull request, installs a
clean clone with `./install.sh` on Python 3.11 and on the newest, and runs `pytest packages`, both examples under
`examples/_all`, `pytest examples/nutrition`, `pytest examples/keeper` and `lint-imports`. Every action the three workflows use is at a release
that runs on Node 24. A release is still proven by its release flow, run from the source home.

A release's proof runs a test again only when what the test tests changed: a test whose subject is the same bytes the
release before proved — the plugin's launcher, its stored tool list and the release check that probes them, for the
tee probe — stands from that release, named in the proof, and the rest of the proof runs beside it; a test that must
run again and needs a Claude Code session runs as a subagent (the release flow, `.claude/rules/22-seq-chaincompiler-release.md`).

## §20 The agent that knows ChainCompiler

ChainCompiler's own agent — the agent that knows ChainCompiler and makes agents and projects with it — is CompiloApe
(`base/compiloape` in the source home, its design `base/compiloape/DESIGN.md`): a separate project and a plugin of its
own that depends on this one. Its folder is built through ChainCompiler's own doors — a persona whose moves are this
package's operations performed on a task (Forge → Gate → Package → Compose → Arrange → Validate → Place), seated by
`make_gba` (§8) over five chains the chain compilers mint (§5), with `default_rule_blocks` extended by its user's
binding — and it climbs SkillTome's agent ladder: the folder, the agent definition in it, the launcher beside it that
runs it, its plugin, and the install wizard that teaches a base Claude to install all of it. The wizard is that
plugin's install skill, the delivery shape of §16: it installs this package from a checkout through `./install.sh`
into a Python environment it names, and runs the agent's forge,
so whoever installs it gets their own folder of the agent, filled out by their configuration. A host Claude makes use
of it through a skill the same plugin carries, which hands the installed agent a task and returns what it made, never
seating its persona in the host; the agent checks what it made with `chaincompiler gba check`, which asks whether the tree can be walked (§10).
Its worked example is AEGIS, an agent made this way that mints further agents, whose personas personapack carries (§6).
CompiloApe is this layer's maker agent, and it works through the self-interpreter (§14).
**The agent slot** is ChainCompiler's own, general for any agent `make_gba` makes, and CompiloApe is its default
filling. `chaincompiler agent seat <folder>` (`chainaios.slot`) is the install: it refuses a folder that is no AIOS
with a manifest — made, or adopted (§8, THE GENERAL AIOS) — writes the launcher and the settings beside the agent, and records the binding — which agent an instance uses,
and where — in `chaincompiler-agents.json`, in the project's `.claude/` folder (scope `project`) or the user's configuration folder.
`chaincompiler agent call "<task>"` finds the binding from the project it is called in, hands the bound agent the
task through its launcher with the caller's environment left out, and returns what it made; when the project carries
a done-check, it runs the check once the agent has ended and reports `done` (§8).
**Who calls names the model, or leaves it.** `agent call --model <name> --at <address> --key-from <variable>` says which model
the agent runs on, where that is reached and which variable of the caller's holds the key for it; what is left out is the
agent's own choice, and a model's name that only stands in the caller's shell never reaches it. An address the caller names is
given the key he names for it and nothing else: his login and his other keys are left out, and where he names no key a word
that is none stands in its place, since Claude Code would else send his own login there. An agent whose own settings name an
address or a key, or whose seat's file does, is not called at another. The answer says in `reached` where the model was and by
whose word, in `model` which model gave the answer, by that model's own word, and in `model_asked` which was asked for. A proxy of the caller's own shell stays, since a company's network may let nothing out
without it, and `reached` names it in `through`. The seat's own settings file is the person's to fill, but where the caller names an address it may say no more than an agent's folder may
(`_MAY_SAY`): a header or a helper in it would go along to that address.
**A program that calls can hold how the call stands.** The answer's `state` is `answered`, `failed` or `stopped`, or for a call
that never began `refused` or `busy`, and its `wants` lists what only a person can give: a `login`, a `payment`, or a
`permission` for one tool, the last also of a call that was answered, since the agent may have gone on without it. They are read
from Claude Code's own events and never from its prose (`chainaios.asked`). While a call is going, `chaincompiler agent state`
says so to any other program, starting nothing: since when, how long the agent has been quiet, and what it wants already, as a
login refused is tried again for minutes before the call ends; `left` where the program that called has ended and the agent
is still at work. An agent at work takes no second call, whoever is left to wait for the first: the launcher holds the call's lock until it has ended and the keys are taken out, and never hands it to the agent; the
caller holds it too until his last word is written, and a second one by which he is known to be there. The system itself lets both go when who holds them ends, so no process number is asked, and none misleads after a
restart. Only a launcher killed by itself, with force, lets go of an agent still at work. `answered` and the rest are told of a call that ended, and `unknown` of a newest call that a version before 0.8.11 made, which left no word of it. A refused call says in `wants` what makes it go: `login-to`, with the address, or `admit-settings`; and nothing where no word of a person's would, as of settings that a folder may not say at all.
**What was asked and answered is the caller's alone.** The folder of an agent's calls is open to nobody else, and a key that a
server says back in an error is taken out of the transcript once the agent has ended, by the launcher, which holds the key and outlives the
program that called, and by the call before it reads anything there: as it is, as JSON or an address writes it, and with a line broken in it. One said in pieces or in another code is not found, a named key of fewer than 8
characters is refused, and one that short in the caller's shell is not looked for. The cleaned transcript is a new file, so what a child of the agent's writes later stands in none; the child itself is left alone.
Claude Code's own record of the session, in its configuration folder, is not cleaned, and `--key-from` says so. Until then, and of a call whose caller ended first, `agent state`
tells Claude Code's own word for an error and nothing that was said.
**A call never takes a person's own configuration for a project's.** The search for the binding passes over the home
folder's `.claude/`, and over the one of the account's own home where `HOME` names another, since a program given a home of
its own, as a test or a trial is, still stands beneath the real one. `CHAINCOMPILER_AGENTS_UNDER` keeps a run to one
folder: a call whose launcher lies outside it is refused, the launcher named, before anything starts; every test of the
agent tier runs under it, standing in a temporary folder of its own (`packages/chainaios/tests/conftest.py`).
**A seated agent's session loads no tool server but its seat's.** The launcher keeps out every other, on every seat:
the user's own, a folder's above, and one in the agent's own folder; a file of servers whoever starts the launcher names
himself, with `--mcp-config`, is loaded as he says.
**It is never given its own home to work in.** The folder it is given is where its commands may write, and its launcher, its
settings and the grants of what it may do stand beside its own folder. So the launcher refuses a folder that holds that
place, by whatever name it is given, in one line that says what to do, as the call does. The folder is the one
`CHAINCOMPILER_PROJECT` names, else its desk, else the one it is started from; `agent seat --desk <folder>` gives it a desk,
which it works at wherever its starter stands, and the launcher says so in one line to a person who stands elsewhere, with how
to work there instead; a call, which names its folder, is not told.
**It never writes the list that says what a call starts.** The binding names the launcher a call starts, outside any sandbox,
and it may lie in a folder the agent works in. So the seat's settings deny the agent every file of the binding's name,
wherever it lies, to Claude Code's file tools and to its sandboxed commands; the seat's own binding and its desk's are named
whole beside the pattern, since the sandbox takes no pattern on Linux. The search for the binding takes a file of exactly
that name, since a disk blind to capitals gives another for it. The agent may still move the folder another agent's list lies
in, so a list holds each path whole and names the same launcher wherever it is moved, and the seat says to keep a project's out of git; an agent moved with its place is seated
again there. An agent seated by an earlier version is given this by being
seated again.
**It has the commands its rules name.** Where an installer gave the agent an environment of its own, `.<name>.venv` beside its
folder, as CompiloApe's does, the launcher puts it first on the agent's PATH. Where none stands, the seat links
`.<name>.tools` to the commands of the virtual environment it is itself run from, and the launcher puts that last: an agent
seated by a `chaincompiler` that is on nobody's PATH finds it all the same, and whatever else it calls, its `python3` among
them, is what its starter has. A later seat moves the link to its own.
**It is given the tools the slot names, and runs no hook.** The launcher names the session's tools of Claude Code's own
(`slot.py` `GIVEN`): files, commands, skills and helpers, which get the same ones, so a tool that reaches past the
agent's folder and its project, or one a later Claude Code brings, is not the agent's until it is named there. The seat's
settings switch hooks off, over every folder's own and by nobody's yes: a hook runs outside the sandbox the agent's commands run in, and in the folder the
session stands in at that moment, so no sum and no shut folder holds what it runs. With them goes what Claude Code switches off by the same setting, a status line and a file
suggestion of the folder's. The seat names where a folder brings any: its guards that are hooks don't run here. **For an AIOS that needs its guards in a seat,** the way is this:
the seat copies the programs an admitted hook runs into a place beside the folder, where the launcher lies and the agent may not write, and names them there by their whole path; a hook
that needs more than its own file is not taken. **A program that starts a seated agent and has to hear of its session,** as a page in the browser does, asks `slot.py`'s
`with_hooks` for the settings of that one start and gives them to the launcher (`--settings`): the seat's, with its own hooks on. Claude Code has one switch for all hooks, so that is
refused where the agent's folder, a plugin in it, a folder above it in its repository or the project brings any, or where one of the caller's names something in the agent's folder or the project, which the
agent could change, or anything by a relative path; and the `.claude` folders of both are shut to the agent while it runs, since a page it wrote there could bring one. It is asked right before the start: the launcher
doesn't look for hooks again, so a page somebody else lays there in between isn't seen; and whoever gives the launcher settings of his own making starts the agent by his own word.
**The settings in an agent's folder say words and limits, and nothing else** (`slot.py` `_MAY_SAY`, each with why): what it is called and how it writes, which model it takes, an address with its key, and what
takes away. Every other setting is refused by its name at the seat and at every start, and no yes lifts it: one that runs a program, as a key's helper does, one that opens the sandbox or lets more be done, a plugin switched on,
a variable for programs, and any that nobody here knows, since a list of what is bad would miss the next one. What a person wants to hold himself goes into the seat's own file, `<name>.settings.json`, where the
agent can't write. An agent whose seat leaves hooks on, as an earlier version's may, is not started until it is seated anew, and every start tells what of a folder's own doesn't run.
**A call looks at what holds the agent** before it starts it: the launcher against the sum the seat kept, and the seat's settings for the two switches, the sandbox and all they shut. Where less stands
there than the seat wrote, nothing starts; what a person changed beside that is theirs. The launcher can't ask that of itself, so one started by hand isn't asked.
**A folder that brings something of its own for Claude Code is seated only when that is admitted.** What is known to be only
words to a model passes, a few kinds (`slot.py` `_WORDS`, `_PAGES`): rules, a helper's memory, and the skills, commands and helpers' pages
whose head starts and gives nothing, with the files beside a skill. A head gives something (`slot.py` `_gives`) by its tool servers, a tool
that writes among its `allowed-tools`, which then writes in any folder unasked, a mode that asks less than the seat's, the memory kept for all
of a user's projects, and any field nobody here knows that holds more than words; one that holds words is told by the seat and passes, since Claude
Code does nothing with it. **No seat lets a command in a page's text run:** in skills and commands Claude Code runs one in backquotes after an exclamation mark, or a fence opened with one, as the page
loads, before a model reads a word and without asking (§5 refuses the same in every page made here). Its switch for that, `disableSkillShellExecution`, stands in every seat's settings, over every folder's own, and no yes turns it off, since it holds for a
whole session and not for one page. The seat names each page of the agent's that has one, so that it is written as a step the agent does. A Claude Code that doesn't know what a seat's settings say passes over it without a word, so before every start its
version is asked: before 2.1.153 nothing is started, and where it doesn't say one, that is told. What a start holds back is told by the launcher and stands in what a call returns, `notices`. A page is one by whatever capitals its name has, since a Mac's disk takes `skill.md` for the same, and so are a `.claude`, a `.claude-plugin`, a settings file and a file of hooks (`aios.is_named`). One list says into which folders nobody looks (`aios.NOT_LOOKED_IN`), no folder that a link outside a `.claude` leads to is entered, and the seat says both, in `not_looked_into`. What cannot be read is refused by its name. Everything else under the folder's `.claude` is asked about, hidden, linked
or of a kind not named there, since a list of what is bad always misses the next thing. An agent made here has
none; a folder adopted from elsewhere may, so the seat refuses it, names each thing and what it holds — its settings
file, its file of tool servers, a plugin or a marketplace in it, a page whose head gives something — and takes it with `--admit-settings`, for whoever has
read them; what its settings may say holds then, while its hooks stay off and a tool server it brings is kept out all the same. The seat keeps
their sums, a plugin's and a link's over all that lies in it, and no start takes such a file that came or changed since: nobody has admitted it, and Claude Code runs a program it
names outside the sandbox. **A person's yes to a link holds:** a skill, a page or a rule that he linked in and that gives nothing but words is asked about once, and no
later seat of that folder asks again as long as the link leads to the same thing, unchanged; anything that gives more, or holds what would be asked about in the agent's own folder, is asked about at each seat. Whoever is asked is shown where the link leads
and what lies there, and a yes covers nothing else. The yes stands in the person's own configuration folder,
`chaincompiler-admitted.json`, which no seated agent may write, since a folder of somebody else's could bring what lies in it or beside it. `Refused.asks` names what still needs a yes, each thing with its sum, `Refused.says` tells it in
words, and `seat(admit_settings=…)` takes that back as a yes to those very things and no other. This is asked first, and a seat of an earlier version, which kept no sums, is asked for once whatever its
folder brings. The refusal tells the command that seats the agent again with the options it had.
**No start of an agent sends a person's login to an address that isn't its own.** Claude Code signs in with the person's login at whatever
address it is told, by the caller's shell, by the settings in the agent's folder, which may be somebody else's, or by the seat's
settings file. So before anything starts, `slot.py`'s `look` asks these places: a key goes only to an address that stands
beside it in the same place, the address's key helper counted as its key, the login only to Anthropic's own, and a start that would send either elsewhere is refused, with the
address and where it stands. `--login-to <that very address>` is the caller's word that it may go there, for a gateway that takes the
person's own login. A call and the launcher ask by that one function, the launcher through `chaincompiler agent look`, with
`CHAINCOMPILER_LOGIN_TO` for its starter's word; it hands on the rest of its starter's shell and says which variables it leaves out, and it starts nothing where none can say. **It asks the ChainCompiler that seated the agent, and no other:** the seat writes into it the Python it ran on
and each folder its packages were loaded from that this Python alone wouldn't look in, since a program may bring newer code by its path over an environment that holds an older one, as SkillTome does. The seat tries it
the way the launcher will, adds the folder of a package that is missing, and refuses where no answer comes. Python is kept from every other place (`-I`); of those folders ChainCompiler's own packages are taken first and all else
last, so that nothing beside them stands in for what the Python has. An end without an error is no answer: `agent look` says `looked 1` in its last line, which one that doesn't know the question can't. One renewed where it stands is
asked as it is then; one that is gone, or too old, is told, with the whole command that seats the agent again as it was, and nothing starts; an environment beside the agent (`.<name>.venv`) is told from the launcher and moves with it. An agent seated before 0.8.10
has a launcher that asks nothing until it is seated again. Of settings files a session takes the folder's `settings.json` and the seat's, and no `settings.local.json`: that one Claude Code reads
at the root of the repository the folder lies in, however far above. A launcher of an earlier version still asks for it, so a call refuses
the agent while one that brings anything lies in either place. `CLAUDE.local.md` goes with it, and the seat says so of both. Of the project it works in Claude Code takes one thing more, the plugins its settings name: the
look gives the launcher the seat's settings with a no to each of them, and where those cannot be read there is no start. Where a page
outside the folder has a writing tool among its `allowed-tools`, the look adds Claude Code's own block on writing outside the working folders to
that start's settings, and to no other, since elsewhere a person at the terminal may say yes to such a file; a Claude Code before 2.1.314, which
doesn't know the block, and an earlier version's launcher, which takes no such settings, are refused then. A tool server in a page outside is kept out by the
launcher's `--strict-mcp-config`, as one in the folder's is. A settings file that names a proxy, or has Claude Code trust any answer, is taken the same way, and one that
cannot be read is refused.
**What a seated agent makes is on its user's record.** A seated agent's commands write only in its folder and the
project it was given, and the record of made agents is in the user's configuration folder. So the launcher names the
record, for the run, as `kb/made-agents.json` in the agent's own folder — which every rebuild keeps — and when the run
ends the launcher, which is outside the agent's sandbox, carries its rows into the user's record
(`chaincompiler agent record <file>`); the call carries them too and names the agents made in its report, one made again
at its folder among them. A record that could not take them is said: the launcher on its error output, with the file that
lists them and the command that carries it, and the call in its report (`record_error`).
**The launcher outlives its agent, and passes on what it is asked.** At a terminal the agent holds the terminal, which
gives an interrupt or a hang-up to both. With no terminal the agent runs beside the launcher, which hands it its own
input, passes on a request to end or a hang-up sent to the launcher alone — an interrupt as a request to end, since a
program a shell runs beside itself starts deaf to one — and waits until the agent has ended, whose exit is its own.
An agent working in this repository gets the dev skills' tree (§17), the orientation skill `chaincompiler` and the
`bandit-chain-system` skill among its branches.

## §21 Its versions

A version is released whole, by the release flow, and holds everything its line below names.

- **0.4.0 — the code brought to this design.** Everything the sections above state that the program does not yet do,
  in one version: the base skill package opened first by every maker, the plugin installing it and carrying no copy
  (§0); the detector that teaches SkillTree an AIOS, a skillchain, a chain of reasoning, an attention chain and a syntax,
  and SkillTree 0.5.0 required by every package (§10); the chapter rung gone from this folder, with every mention of a
  tome or a volume (§13); the self-interpreter as two tools, the plugin registering the navigator alone, the navigator's
  record of every AIOS a person has made, and the stamper stamping an instance that carries ChainCompiler itself, finds
  its tree from where it sits and registers with its parent (§14 · §16); the exchange, the reports queue and the
  marketplace's code in a package of ChainCompiler's own, their known faults fixed, the registry taking the five kinds
  an instance makes, and an instance publishing what it makes to its own marketplace (§15); the agent slot — the
  binding, the launcher, the call and the install wizard — general for any agent `make_gba` makes (§20). `BACKLOG.md`
  P11 and P4 hold its tasks.
- **0.4.1 — what a seated agent makes reaches its user's record.** The record never fails a make; the slot's launcher
  and call carry a seated agent's makes into the user's record (§7 · §20).
- **0.4.2 — every chain an agent starts with carries the name given to it.** `<name>=<chain>` names an attention
  chain wherever chains are given: to `make_gba`, to `construct_into` and to the commands over them (§8).
- **0.5.0 — on SkillTree 1.0, with every defect and unbuilt part closed that code could reach.** SkillTree 1.0
  required by every package (§10); `gba check` comparing every body with its source, and a rebuild keeping the
  agent's folder in place (§8); the record naming an agent by its domain (§7); bigdog's export with no time in it
  (§16); a step resolving to its package (§5); a merged snapshot leaving a rule at its latest decision, and the
  strict gate pinning a language's words, the constructors strict by default (§3 · §4 · §7); the base importing
  nothing from beside the tiers and the import contract over every package (§2); the public repository's workflows
  running the checks (§19); the archetype compiler's specification in its folder (§12); the plugin's hook, agent
  and commands, and the Skill OS's usage log, dashboard and metadata gate (§15 · §16); goldenreq's two last effects
  (§9); every CoR of a bundle seated (§6); a persona's workflow walked (§7).
- **0.5.1 — the sibling mint, its grant, done as a check, and the build tool at a seat.** A minted agent is a
  sibling with one route to it in its minter's tree, and minting is granted through goldenreq's fifth kind (§8 · §9);
  a project's done-check, run by the agent slot's call (§8 · §20); a seat that asks for the build tool (§14 · §20);
  `gba search` printing the file the Read tool opens and `gba check` naming an edited body (§8); the usage hook's log
  in the session's own configuration folder (§16); the public checks on `main` and pull requests (§19).
- **0.6.0 — the list emptied.** The dev skills as one tree in one folder (§10 · §17); the plugin's icon, and the base
  skill package installed with the plugin as its dependency (§16); the persona pack's evidence in the package's
  folder, each grade the one that evidence supports (§6); the dense regime measured on real text (§11); APE 0.2.1
  required, whose skill writer escapes a description (§4); `done show` answering 0 when a project carries no check
  (§8). What is held, and what reopens it, is §22.
- **0.6.1 — the plugin proof hands its session the dependency.** The session is given the plugin's installed copy and
  the base skill package's, so the plugin loads as an install loads it (§16).
- **0.7.0 — chainaios the SDK.** On SkillTree 1.1.0 and the base skill package 0.2.0, every package requiring them:
  the general AIOS, `chainaios.aios` — make, adopt, load and check; a workspace and a dev space, exploit run in the
  one and explore in the other; choice points inside one main skillchain, each with its options' grades; the record
  and the agent slot taking any AIOS with a manifest (§7 · §8 · §20); the chain compilers' sequence grammar and
  roll-up taking a choice step (§5); every reader and writer of a `SKILL.md` through SkillTree's skill type (§10); the
  registry's gate and promotion moved into the market package (§15); the dev skills' tree built through chainaios's
  door (§17); the plugin proof on the base package's clean seat and release check, keeping only its own checks and
  grade (§16). Proven as every release is: and an existing project folder adopted, `Aios.check()` run on it, and every
  file of it outside `aios.json` the same bytes before and after.
- **0.7.1 — an AIOS reads its own folder.** `Aios`'s reading stops at a folder inside it that carries a devdir, save
  one inside a tree it holds, so an AIOS's findings are its own and a viewer measures each AIOS once, while a name the
  AIOS gives resolves anywhere under its folder (§8, an AIOS reads its own folder); every finding `check` returns
  carries its `why`, and `aios check` prints it; `install.sh` removes the editable installs a renamed or dropped package
  left behind (§18); the plugin proof refuses a plugin listing it could not read as unread (§16); the release flow
  installs this machine's environments again after the merge. The documents a public reader is given name the host
  AIOS's design gate and its law as the host AIOS's, never as files of this repository, and the chain compilers'
  comments on a default description say what the code does. Proven as every release is, the walk by its own flow
  (`.claude/rules/22-seq-aios-reads-its-own-folder.md`): every AIOS of the source home's bands measured before and
  after, no name an AIOS gives lost and no skill read by no AIOS.
- **0.7.2 — an AIOS measured once.** An AIOS's own skills, its kinds and every name it gives are read from one walk of
  its folder, each `SKILL.md` read at most once by the AIOS's own readers, kept until `refresh` and taken again by a
  check that finds the folder changed, and the AIOS detector's chain check reads that walk and the AIOS's own folder,
  never its first skill folder, and a node of a tree the AIOS holds is never checked as an AIOS of its own (§8); no walk
  of an AIOS, of its choice points, of a skill step in its skills folder or of a GBA's check enters another checkout
  below it, a folder holding its own `.git` (§8); the plugin proof reads the seat's listing through the base package's
  `read_listing`, so a listing it could not read is refused as unread, and with an older copy, which cannot tell an
  unread listing from an empty one, `install` claims no read (§16). The README names the agent slot, the two
  places and choice points, that `adopt` writes only `aios.json`, and CompiloApe, and its roadmap runs through P15, the phase
  0.7.2 closes; the release flow has a fresh reader read the README whole against this design before the merge. Proven as every release
  is, the walk by its own flow, and a viewer's measure of every AIOS of a tree timed against its dev flow's budget.
- **0.7.3 — a manifest changed in place is seen.** The measure's stamp holds every manifest the walk reads — a
  `chain.json`, a `skilltree.json`, a `gba.json`, an `aios.json` — so a check after one is edited in place judges it as
  it is, and the choice points an AIOS read from its starting skillchain's `chain.json` are read again with each new
  walk, while those given or kept stay (§8); the release check's search for a descent written with `cat` reads every
  package's import roots as its build file declares them, `skillchain-compiler`'s `skillchain.py` among them (§17).
  Proven as every release is, the walk by its own flow, and on a constructed AIOS a held `Aios` whose `chain.json` gains
  a choice step reporting `missing-choice-point` at its next check.
- **0.7.4 — what the review of the SDK sprint found.** The release check's import roots read a build file's `packages`
  given as a list of package folders — the flat layout — as well as `find`, `package-dir` and `py-modules`, and a
  package's `src/` where none of what its build file names is there, so every package's own source is searched (§17); a federation's child registry is admitted only when it names its parent, a
  child naming none refused like one naming another (§15); the record of made AIOSes, when it is written, leaves out
  every row whose folder no longer holds a manifest, so a removed agent leaves the record with its next write (§7); the
  dev copy of SkillTree's skill points at nothing outside ChainCompiler's folder, the papers it named being SkillTree's
  (§10 · §17); the release check reading every file it searches as UTF-8, a byte of another encoding replaced, so such
  a file stops nothing (§17); and the state the design's fenced passages hold written as rows of the board's backlog,
  each fence left where it stands until everything its passage describes is built. Proven as every release is, each law by a test that
  fails on 0.7.3.
- **0.8.0 — the persona on APE.** On APE 0.3.0, required by every package whose source imports APE, the version gate
  refusing a build file that imports it without requiring 0.3.0: every persona text ChainCompiler writes renders through
  APE's persona template, never as text of its own (§6, where the persona stands) — a `PersonaBundle` declared as a
  persona syntax, its description blocks the syntax's kinded blocks and its chains its chain sections; corcc's
  `PersonaSpec` made APE's one chain-of-reasoning type, its moves with their cue phrases, its blurb, and a decision it
  gains, the held move when none is given; personacc's language registry moved down onto APE's, `register_lang_gate`
  registering through APE's `register_language` and so refusing a name registered already, and every block graded and
  gated by APE's registry; every syntax ChainCompiler declares naming the one language its persona is written in and
  carrying that language's legend in a section of its own; and each persona text a syntax ChainCompiler declares and
  fills — corcc's chain-of-reasoning skill and prime, personacc's skill and role block, the GBA builder's role blocks
  for the bandit, a seated persona and a branch lord (§8), the bandit's persona AIOS `CLAUDE.md` (§7), the HBA's role
  and its select and construct seats and the COG's role (§8), and the glyph persona's body (§7). Every agent made from
  those texts is made again by its own flow — the GBAs under `personas/` re-applied, and CompiloApe by its forge flow.
  Proven as every release is: each persona text rendered from the same input before and after, every difference one the
  template brings (its markers, the mode instruction, a section's own heading, a legend) or the version line brings,
  and the text after read back through its syntax to the sections it was made from; every persona of the persona pack
  seated by its package's own test and its agent closed; a block drifting out of its language melting through APE's
  gate; and each law by a test that fails on 0.7.4.
- **0.8.1 — what the review of 0.8.0 found.** A persona whose moves share a name carried to APE's chain of reasoning and
  back with every move's own cue phrases, in its paragraph too (§5); `role_texts` giving a lord's text from the manifest
  alone, so a pruned tree gives the same (§8); personacc's documents saying what grades a rune block and that a chain of
  reasoning of one move is refused, the refusal tested at every door (§5 · §6); the board written by id, each cell what
  shows its step (§17); the release check refusing a proof older than a change to the code it reads (§17), and the
  release flow saying what an environment whose other projects carry broken requirements must show. Proven as every
  release is, each law of the code by a test that fails on 0.8.0.
- **0.8.2 — what covering the design found.** The design's pages holding every file of the code (READ ORDER); one domain
  taken through all fifteen packages by the whole-stack example (§19); the registry's gate refusing a contribution that
  holds a secret or changes a promoted entry (§15, `design/federation.md`), and the registry's own entry on the version
  line (§18); archetype's `SKILL.md` form beside its others, a name escaped in both graph forms, its statement language
  reached by a command, its built-in archetypes well-formed by its own check, and its tests each able to fail (§12); the
  site's archetypes and posts written from their one source (§17); GlyphSteer's server and its container on one list
  (§11); a skill step the given skills folder holds resolved without reading the user's own folders
  (§5); and every comment saying what the code beside it does. With it, what the late reviews of 0.4.0 to 0.6.1 found: a
  refusal said in a line and leaving nothing, at every door of the agent tier; one name one node, constructed twice or
  not; a looping step a loop whatever its range names; a done-check that keeps what it finds (§8 · §7); the record of made
  agents written whole and by one writer at a time (§7); the launcher passing on a request to end and saying when a record
  was not carried (§20); a persona's receipt followed from an install (§6); an exchange of trees with coordinates, a
  republished entry, a trust floor and a stamped instance's parent made right (§14 · §15); and the plugin proof refusing a
  seat whose plugin or dependency is switched off (§16).
- **0.8.3 — what the late reviews of the first releases found.** The plugin's launcher answering only a protocol version
  the real server speaks, and its tools as the real server states them (§16); the upload driver never reading a page of
  PyPI's that did not answer as a new name, and a version PyPI does not hold named so while its index is silent (§18);
  GlyphSteer's search reading a facet, and a query holding a NUL, as text and never as search syntax (§11); the import
  reporter naming every package, the ones an install lacks among them, and the capability skills written at their own
  tree's release (§18 · §19); and a seated agent's session loading no tool server but its seat's, given the
  tools the slot names, and running no hook but an admitted folder's (§20). Proven as every release is, each law of the code by a test that fails on 0.8.2, the tee
  probe run again, since the launcher changed.
- **0.8.4 — what reading the code against the design found.** goldenreq's grade bump granting the grade asked for and
  never one above it (§9); the archetype compiler's Cypher naming each archetype met by a variable of its own, so a graph
  store takes the statement (§12); the reports queue and the registry written whole and by one writer at a time, as the
  record of made agents is (§15 · §7); the receipt of a persona pack's entry a script that runs (§6); the plugin proof
  taking a capability's uv line at the lower bound the version gate holds (§16); and the site's home page saying what is
  this project's and what was measured (§17). Proven as every release is, each law of the code by a test that fails on
  0.8.3.
- **0.8.5 — the plugin runs the packages it carries.** Every skill's line and the self-interpreter's server started through
  `run.py`: the packages in the plugin's own folder first, PyPI only where that folder is not there, one plain sentence
  where neither can be had (§16); so the plugin works before its packages are published. Every shipped skill's example
  runs as its page says (§19). Proven as every release is, and by every line of every shipped skill run as it is written,
  from a copy of an install and from outside one.
- **0.8.6 — an AIOS measured without the AIOSes inside it.** The walk an AIOS is measured by passes by what lies below a
  folder that carries a devdir until a name is looked for there, keeps no file's name and no text of a skill that is not
  the AIOS's own, and enters no folder its caller leaves out (§8). Proven as every release is, by both versions giving
  the same answers on made-up AIOSes of every shape and on the real ones, and by the memory each takes.
- **0.8.7 — the deep compilers, and every tree by SkillTree.** A compiler made from one file and a family of compilers
  made from its members, each by one command (§5), accc made again by both; and every write, merge, walk and read of a
  tree done by SkillTree's own functions (§10), the SkillTree that has them required. Proven as every release is; by a
  kind nobody had written, made, tried and set in a skill chain; by accc's, corcc's and sccc's own tests on the accc made
  again; and by every agent made before it loading, checking and rebuilding the same bytes.
- **0.8.8 — what any compiler makes, any agent can hold.** A skill made elsewhere given to an agent, so the agent that
  makes agents holds a ritual, and its siblings too (§8); a made compiler a skill itself, given like any other and used
  from its page (§5); a seated agent finding the `chaincompiler` that seated it (§20); an agent made whole by commands, its persona, its role and its rules among them, a skill chain, a
  thing's view of its parts and an instance each by one (§5 · §6 · §7 · §14); the complete example,
  `examples/keeper` (§8); one who asks for the mint grant known under every prefix, and the agent it is for never accepting it (§9); an agent never
  given its own home to work in, and a desk of its own (§20); and the registry's check taking a
  layer's own kinds and refusing an empty name (§15). Proven as every release is, each law of the code by a test that fails
  on 0.8.7, and by a person's words typed to the keeper and a ritual led to its end by a model.
- **0.8.9 — no agent says what the next call starts.** The binding out of the reach of every agent seated, and found by its
  very name alone (§20). Proven as every release is, by tests that fail on 0.8.8, and by the real Claude Code driven to
  write one in every way at hand, a call made after each. And a chain written in acts: the rule carried to every place where
  one is written, every example a reader copies in acts, and a word of advice on a chain of topics (§5); no command and no call writes
  over a file it did not make, nor over one of its own that a person changed since, whose words are taken in or kept beside (§4 · §8); and the plugin's own skills lead to an agent made whole (§16). Proven by tests that fail on 0.8.8.
- **0.8.10 — a thing of a kind nobody has coded.** A kind told in a file, a thing of it made and given by one command, and no page
  made here holding what Claude Code acts on by itself (§5); and no agent's start sending a person's login elsewhere (§20). Proven as every release is; by two kinds of quite different make through the
  same code; by the marks tried on the real Claude Code; and by a model that wrote a kind of its own from a page alone.
- **0.8.11 — who calls names the model.** A call says which model, where, and with which key, or leaves it to the agent; the answer
  names the model that gave it; and how a call stands is told in words a program can hold, while it goes and after (§20). Proven
  as every release is, by the real Claude Code answered by a stand-in for the model, and by an agent called on a model of another maker's.
- **0.8.13 — an agent's text names the other personas it carries.** Each persona text's `modes` section names, after APE's mode
  instruction, the other personas the agent carries (APE's `Modes.others`), each with the page that is read to become it: a GBA's root its
  branch lords, a lord those below it, a COG its three seats (§6). An agent made before takes them in when it is next written again; a text that a person changed and kept stays as it is.
  Proven as every release is, by tests that fail on the version before.
- **0.8.14 — what an agent's folder holds is found in one place.** `Folder` of `chainaios.aios`, which `Aios`, `GBA`, `HBA` and `COG` are:
  every path in an agent's folder and every listing of one, for the seat and the call as for the check (§8). The names it looks for
  count whatever their capitals. Proven as every release is, and by a test that fails when a module of the package lists such a folder by itself or puts the path of a `.claude`, a `CLAUDE.md` or a `.mcp.json` together.
- **0.8.15 — what a stranger reads first, said by the design.** Seven sections before §0, in words for somebody who has never seen this: what it is, the problem it solves, a
  first use, its interface, how it works, what it needs and its versions; and a header image. A publisher's page is drawn from them
  (§17). The README's reference and changelog in files of their own, which that page links and the README is made from. Proven by a test that does what they say.
- **0.8.17 — a chain says what it requires and what it makes.** A step names the parts that have to be there and
  the parts it leaves; what no step makes is asked for from outside, who may give it stands beside the chain, and whose answer it was said to be is kept (§5). Proven by one chain answered by a person, then by a model, its files the same; by each way
  an answer could be taken that nobody gave; from an agent's sandbox on a Mac, which hands in a part and cannot answer.
- **0.8.18 — a tree is asked whether it can be walked.** Every maker here asks SkillTree `walkable` of the tree it made (§10). Proven by the
  whole suite, and by a test that holds every package to that one word.
- **0.8.19 — `make <file>` is `build <file>`.** One word for one act in all our systems: the Tower and SkillTree say `build` for bringing a whole thing into being out of a file (§5). Proven as every release
  is, and by a test that whoever types the old word is told the new one and nothing is done.
- **0.8.20 — a flow keeps its steps inside an agent, and nothing made says where.** A chain given to an agent says every step from its page, where its `chain.json` does not go (§5 · §8); a chain told with its own line stands in the agent's tree by that
  line. No file of an agent or a COG names a folder of the computer it was made on (§8). A file `rulecatcher normalize`
  rewrites is whole at every moment (§3). A caller may keep a skill's name to the letter (§4). The plugin's two commands are skills (§16). Proven as every release is, and by tests that fail on the version before.
- **0.8.21 — a tree ordered by what its skills mean.** SkillTree is set up from here by two settings, and by default a skill stands under what it is a part of, said by somebody with the reason; the map of where one is, when asked for (§10). A name written together is found by its
  single words (§10). What differs from this design is marked where it says so (§0). Proven as every release is, and by a real model that ordered made-up piles, held against an order written down before: 38 of 39 parts stood under what they are a part of, over nine throws of MiniMax-M4.
- **0.8.22 — it writes and checks, and runs nothing it made.** The commands that kept how a chain stands and who had answered are gone, with their two files, and so is the tool server that ran any Python it was sent, with the seat's option for it (§0 · §5 · §14). A chain's page
  says to stop and ask instead. Whoever types a word that is gone is told what to do now. And `gba give` says where each skill went and why. Proven as every release is, by tests that hold each word gone, and by the page of a chain that asks.
- **0.8.23 — one way to every compiler, which says the steps.** The SI's three functions and its one list (§14). Proven as every release is; by each thing of the list made from its own whole text, and refused with one letter wrong; by a list of another package laid over ours, ours unchanged beneath it; and by a model
  that was given a task and the SI, and no command.
- **0.8.24 — a prompt and a CLAUDE.md, checked as a skill is.** Both by the prompt builder's own blocks, checked where they lie (§14). **A rule isn't checked yet.** Proven as every release is, and by reading the real pages of the host AIOS: every chain in them found, none blamed.
- **0.8.25 — an agent made from its own files.** Its sources in a folder, made and made again (§8); the file by which Claude Code calls it, what it was made for, and what one can ask it for, by name in its folder. Proven as every release is, by CompiloApe made again so and the same.

## §22 Held ideas

An idea held here is no task: nothing is built for it until what reopens it has happened.

- **Every persona checked against the PAIA builder's persona spec** before it is seated (§6). Reopened when the PAIA builder publishes the package that holds it, the layer above APE that ChainCompiler then requires.
- **Every agent shape an AIOS of one class.** `Aios` made a specialization of the PAIA builder's base class `AIOS`, and `GBA`, `HBA` and `COG` specializations of `Aios` (§8), the functions callers use today kept as doors to them. Reopened by the same
  package.
- **An agent that reads its own folder and what it is given, and nothing else.** HEAVEN, OnionMorph and cave-teams have it where it is needed. Reopened when CompiloApe is
  packed into SkillTome, where the three are met: they are looked at first, and what they have is used.

- **Search over the tree for composing a chain.** A tree search (Monte Carlo tree search, as LATS 2310.04406 uses it)
  that chooses which skills go into a skill chain and in what order, in place of the agent's own judgment; never for
  looking a skill up, which coordinates and the index already do. Reopened by recorded cases — kept in an agent's
  `kb/` or the reports queue — where the agent's own choice of skills produced a chain that failed its done-check and
  a different choice from the same tree passed it.
- **What compilers share below a whole text.** A family compares each text of its compilers whole (§5), so two that write
  a chain nearly alike share nothing of how they write it. Comparing texts by their pieces, each piece in which they
  differ a blank of its own, would give a family more to give. Reopened when a family's forms are filled in with the
  same piece of a text again and again.
- **Signed entries.** An entry of the registry carries its publisher's signature, and the gate checks it
  (`design/federation.md`). The signing is the trust layer's, which the gate can depend on only once it is on PyPI, and
  the gate itself runs on the standard library alone, so the check belongs to promotion. Reopened when the trust layer
  is published.
- **A short paper on GlyphSteer.** Its material is §11's measurements: the lexical lift on the toy corpus, the three
  dense probes, and the dense regime's result on real text. Reopened by its author.
