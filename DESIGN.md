# ChainCompiler — DESIGN

## READ ORDER

This level is ChainCompiler: one design, no child design beneath it. ChainCompiler is the layer that makes cognition
skills and agents and replicates itself as an instance another person fills. It stands on the base skill package for
Claude Code (`../paia-base-kit/DESIGN.md`) and on SkillTree (`../skilltree/DESIGN.md`), and it holds nothing of what is
built on it: SkillTome encloses it, and CompiloApe (`../compiloape/DESIGN.md`) is its maker agent.

- for what ChainCompiler is, what it is for, the three parts of its layer and the law of its layer → §0
- for the one type and the layers → §1 · §2
- for the engine, the base and the three chain compilers → §3 · §4 · §5
- for personas, the agent tier and the agent shapes → §6 · §7 · §8
- for goldenization, organization on SkillTree, retrieval steering and the archetype compiler → §9 · §10 · §11 · §12
- for the chapter rung, which is SkillTome's and is no part of this project → §13
- for the self-interpreter — the maker's build tool and the navigator — and the stamped instance → §14
- for its marketplace: what it lists, and that its code is its own → §15
- for the plugin, the project surface, the home, versions and publishing, and the tests → §16 · §17 · §18 · §19
- for its maker agent and the agent slot → §20
- for its versions, and what the next one holds → §21
- for releasing a version → the dev flow `.claude/rules/22-seq-chaincompiler-release.md`; the design, the board, the
  README above its changelog, the roadmap and the notes are documents, rewritten the turn a ruling changes
- for the tasks under each phase → `BACKLOG.md`; the notes of undone work →
  `workspace/chaincompiler_scratchpad.md`; where the phases stand → the board, `.claude/rules/chaincompiler_states.md`
- ARCHIVE AND PROGRAM FOLDERS: `skills/` · `personas/` · `examples/` · `site/` · `packages/` · `workspace/` · `.claude/skills/` · `cc-skills/`

## §0 What ChainCompiler is

ChainCompiler is a compiler-compiler for cognition. A language model thinks in whatever notation it is
given, so the useful machine is not one notation but a factory for them: ChainCompiler mints a notation
from examples, gates text against it so a model cannot malform it, compiles it into a skill any agent
loads, composes those skills, organizes them into a tree an agent walks, and builds agents out of them.
Every check it makes is about syntax and structure. It never judges whether a thought is good — that
boundary is deliberate, and every section below keeps it.

**What it is for: it replicates itself.** ChainCompiler specializes itself and puts out an instance of itself — its
library, its build tool and its agent, with a registry of what that instance holds — which another person fills with
their own syntaxes, chains and agents and runs as their own, without changing what makes it ChainCompiler. A fork is
the same instance with another filling.

**A layer has three parts, and this is ChainCompiler's layer.** A maker agent; the maker's own build tool, used inside
the thing being made; and a navigator at the user's own agent, over everything made at that layer. Here the maker is
CompiloApe (§20), the build tool is the building half of the self-interpreter (§14), and the navigator moves among
every AIOS a person has made.

**A layer knows itself and what is beneath it, never what is above.** ChainCompiler stands on the base skill package
for Claude Code (`../paia-base-kit/DESIGN.md`) and on SkillTree, and adds to the native skill system without replacing
it: every maker opens the base kit's understanding first, then ChainCompiler's own context, then makes the thing with
ChainCompiler's system, and what it makes is a native skill folder. It holds no name, file, import or step of
SkillTome, which encloses it (`../skilltome/DESIGN.md` §3).

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**What it ends as: a PLUGIN.** The public repository `github.com/sancovp/chaincompiler` carries a Claude
Code plugin (`.claude-plugin/`): the skills under `skills/` and the navigator half of the self-interpreter
(`.mcp.json`). The plugin's program is the fifteen Python packages under `packages/`, at one version: a plugin
install runs them from PyPI through uv, with nothing installed by hand (§16), and a clone installs them editable
with `./install.sh`. The repository and the packages are published on every release (§18).

> **END OF STATE FENCE**

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**How to read this document.** One section per part, in dependency order; §2 is the map of the whole.
`ASPIRATIONAL:` marks what is designed and not built. `⚠ OWED:` marks a known defect in what is built,
with its task in `BACKLOG.md`.

> **END OF STATE FENCE**

**How to change it.** Rewrite the section a change touches in the same commit as the change, so this
document always states the current design and nothing else. What changed, what it replaced and why go in
the README's `## Changelog` — the project's one history, gated by `scripts/check_changelog.py`.

**Where work state lives.** `roadmap.json` holds the phases (P0–P18; rendered to the roadmap SVG, the site and
the board `.claude/rules/chaincompiler_states.md`, and mirrored in prose by `ROADMAP.md`) and `BACKLOG.md` holds
the tasks under them. Both move in the same change as the work
(`.claude/rules/00-keeping-roadmap-and-backlog-current.md`); the board is never edited by hand. A question only the
author can answer is a `BACKLOG.md` task marked as the author's call.

**Where the detail lives** — each is reference detail for the section that points to it:

| document | what it answers |
|---|---|
| `README.md` | the public face: the pitch, the quickstart, and the changelog (the history) |
| `ROADMAP.md` · `roadmap.json` · `BACKLOG.md` | the phases and the tasks (§17) |
| `REBUILD-SPEC.md` | the record of the rebuild that produced the layering in §2 |
| `FEDERATION.md` | the plan behind the marketplace federation (§15) |
| `DIETC-AIOS-REBUILD.md` | the record of rebuilding the nutrition compiler as an agent (§8, §19) |
| `.claude/rules/01-everything-is-a-tree.md` | the tree law (§10) |
| `.claude/rules/02-the-autoload-mechanism.md` | what Claude Code loads when an agent reads into a folder (§8, §10) |
| `.claude/rules/21-architecture-diagrams.md` | the stack, the component diagrams and the sequence diagrams of everything below, with every dev flow placed on the stack |
| `.claude/rules/22-seq-mint-attention-chain.md` | the procedure for minting an attention chain or a chain system (§5, §7) |
| `.claude/rules/22-seq-chaincompiler-release.md` | the procedure for cutting a release: one version everywhere, every generated file regenerated, every copy coherent, proven on a clean install of what publishes (§16, §18, §19) |
| `.claude/rules/chaincompiler_states.md` | the board, generated from `roadmap.json` — never edited by hand |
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
(a *forged language*). **Gate**: lint a candidate against that grammar — clean, or a violation with a
suggested fix. **Package**: write the compiled body as `<name>/SKILL.md`. **Prime**: render a block that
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

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

`.importlinter` holds every package of the repository under one contract, an import inside a function included:
`si > personapack > personacc · chainaios > sccc > corcc > accc > glyphsteer · archetype > chaincompiler > dietc >
honeyc · ccmarket · goldenreq > prompt_engineering > rulecatcher`, packages joined by `·` being siblings; `lint-imports`
keeps it. The base never imports a chain compiler, no chain compiler imports the agent tier, and the base imports
nothing from beside the tiers — that is what lets each tier be made from the one below it; so the glyph-persona
front end, which needs GlyphSteer, is the agent tier's (§7), and GlyphSteer's grammar imports the base with no import
coming back. sccc imports accc and corcc inside its functions only. Beside the tiers, personacc imports the chain
tier and the base, personapack imports personacc and corcc, archetype imports the base inside its functions, market
imports SkillTree, si imports SkillTree, market and its server library at its top and the agent tier, the chain tier
and the base inside its functions, and goldenreq imports nothing but rulecatcher, inside the one effect that adopts a
rule (§9); the stack's §4 draws every edge, from the AST walk `scripts/check_versions.py` makes of each package's
`src/`. `skillchain`, the roll-up writer, is one module that imports nothing of the repository's, and the contract
takes packages.

> **END OF STATE FENCE**

The rebuild that produced this layering is recorded in `REBUILD-SPEC.md`; the prompt engine's own account
of it is `META-APE-ARCHITECTURE.md` in `github.com/sancovp/prompt-engineering`.

## §3 The engine — rulecatcher and honeyc

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**rulecatcher** (`packages/rulecatcher`, no dependencies) is the gate. It learns rules from examples into
named scopes in a SQLite store — `next_kind` rules for shape, `next_token` rules for vocabulary — and
lints text against a scope. A violation is **orthogonal** (a known token in the wrong slot: steerable) or
**syntax_break** (a token foreign to the language: fatal). It has its own CLI and README.
A shape-only gate admits any bracketed chain: it enforces form. Vocabulary is the strict gate's, and it does not rest
on rulecatcher's token rules, which are learned only where a token recurs: measured on every corpus under
`packages/accc/examples`, a language of one chain, and the two style corpora, adopt no token rule that pins a focus,
so a chain of the right shape in other words passed them. A strict language therefore refuses, in the base's
`gate_language`, every word its examples do not hold (§4). The same measurement gives where strict is the default:
no chain is refused by the language forged from it, so the constructors, which forge a language from the very chain
they package, forge strict (§7); a strict language of several chains refuses its author's next chain when that chain
brings a new word — a held-out line of two of the five corpora — so the library doors `accc.forge` and
`chaincompiler.forge`, which a caller gives a corpus and then new chains, stay shape-only unless asked.
A scope snapshot imported by merge — `rulecatcher import-scope` without `--replace-scope`, the default — leaves every
rule the snapshot names at the status its latest decision gave it: latest by time across the target's own decisions
and the snapshot's, the later-recorded one on a tie, so a rule's status and its history agree; a rule nothing ever
decided keeps the status the target holds. A decision whose snapshot carries no time — a snapshot built to be the same
bytes on every build leaves it out — is read as the oldest, and importing it twice records it once.

> **END OF STATE FENCE**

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

## §4 The base — the `chaincompiler` package

The base is the machine the chain compilers are made from. It imports APE, rulecatcher and honeyc, and nothing
else of the repository (§2).

- **forge** — `Language(name, scope, db, rule_count, strict)`; `forge(kind, name, examples, db=, strict=)` mints the
  scope `<kind>:<name>`; `gate_language`, `grammar` and `package_skill` gate against it, read it back and
  write a body as `<name>/SKILL.md`. A strict language's gate also refuses every word its examples do not hold
  (`vocabulary`, a `ForeignWord` per word), so a chain of the right shape in other words does not pass it (§3). A
  chain compiler adds only its kind, its parser and its renderer.
- **bridge** — `compile_chain` (a chain through honeyc into its lenses) and the grammar seam
  (`learn`, `gate`, `grammar_lines`, `foreign_tokens`), which lives in APE and is re-exported here.
- **prime** — `build_prime(scope, adopted_rows, example_chain)`, the re-injectable block of §1.
- **skillpack** — APE's `write_skill`, `skill_markdown` and `slugify`, re-exported. APE writes a description as a YAML
  scalar, quoted and escaped wherever plain text would not parse back to itself, so a description holding a colon and a
  space, a quote or a line break makes frontmatter that parses.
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
The console command named `chaincompiler` is installed by the agent tier (§7).

## §5 The three chain compilers — ACCC, CORCC, SCCC

**ACCC** (`packages/accc`) compiles **attention chains**: `[Focus] ⇒ [Focus] ⇒ |Held|` — an inner, silent
template for how to think, converging on the held focus. `forge` (kind `ac`), `gate`, `grammar`,
`package` (a `SKILL.md` carrying the chain and its attention block) and `prime`; seed languages
`generic`, `debug` and `research`.

**CORCC** (`packages/corcc`) compiles **chains of reasoning**: a CoR is spoken — a paragraph that performs
ordered moves and ends in a decision. A `PersonaSpec` is the ordered `Move`s, each with the cue phrases
that count as evidence it was performed; the last move is the held convergence. A move that carries no cue phrase (a
persona recovered without them, as personapack's SamayaReviewer and ParamitaReader are) is cued by its own name in the
paragraph skeleton, so every persona packages and seats. `forge_persona` forges
the move chain as an attention-chain language, and `lint` gates the spoken CoR against it: drift out of
the syntax is the persona *melting* — the melt-gauge. `package` writes the CoR with its paragraph
skeleton (rendered through APE's `cor_skeleton`) and its inner attention chain. A `PersonaSpec` is APE's one
chain-of-reasoning type: `as_cor` carries it to APE's `ChainOfReasoning` — its moves with every cue phrase, its blurb
and its decision — and `from_cor` brings one back, the same spec; its `decision` is the held move when none is given,
and its prime names the decision when it differs from the held move. A rune chain holds at least one focus and a held
move, so `cor_chain` refuses a persona of fewer than two moves, naming it, before any parser meets its chain — and with
it every door that makes a chain from a spec: `package`, `prime`, `prime_text` and personacc's skill. The skill `package` writes and the `prime` are
each a persona syntax corcc declares (`forge.py`'s `CorSkillSyntax` and `CorPrimeSyntax`, §6), filled from the spec's
chain of reasoning and rendered; `prime_text` is the prime's sections joined as text, which personacc's skill carries for
each of its CoRs. `packages/corcc/tests/test_corcc_on_ape.py` proves the spec carried to APE's type and back with
several cues per move, the decision, both syntaxes' language and legend, the skill and the prime read back to their
sections, and a persona of one move refused at every door that makes its chain. Seed personas: **BANDIT**
(`Task → Recall → Decide → Execute → Reward`, the ChainSelector — given a task it exploits a proven chain
or explores by constructing one; the default CoR everywhere), **EINSTEIN** and **FEYNMAN** (flavours: each
one proven chain).

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**SCCC** (`packages/sccc`) compiles **skill chains**: `[ac:x] ⇒ [cor:y] ⇒ [skill:z] ⇒ |Result|` — a
sequence of attention chains, CoRs and ordinary skills, rolled up into one `SKILL.md`. It forges the
sequence grammar (scope `sc:<name>`), lints a sequence, resolves every step to a skill dir on disk (the
given skills folder first, then the user's `~/.claude/skills` and `~/.claude/plugins`) and refuses to
package while any step is missing. The rollup is written by the **skillchain** module
(`packages/skillchain-compiler`, import `skillchain`), which is also a standalone CLI with its own `.chain`
syntax: skill steps, captured results, and reasoning bridges between steps.
A step resolves to the package itself, never to a tree's copy of it: a roll-up writes its organizing tree into the
same skills folder, every node of it a copy of a package under the package's own name, so SCCC reads the folder as
its packages alone — every `SKILL.md` under a folder that holds a `skilltree.json` is left out — and a system minted
again into a folder that holds its tree describes each step by its package. A skills folder that is itself a tree's
root gives its nodes.

> **END OF STATE FENCE**

A sequence may hold a **choice step**, `[choice:<node>]`: it names a node of the agent's tree whose children are the
proven options for that step, so it resolves to that node's folder rather than to one skill, and the roll-up writes it
as the instruction to recall the options under that node's coordinate, read their grades and run the best fit (§8, THE
GENERAL AIOS). The node is found by one rule, `sccc.choice_node`, the one an AIOS reads its options by too: a node of
any tree in the skills folder, its children the options with their coordinates; else a folder of that name — a
materialized node's coordinate prefix ignored — whose skill folders are the options, each named without its
coordinate; a folder no program's source lives in (`sccc.forge.SKIP`: `.git`, `node_modules`, `__pycache__`, `.venv`,
`.pytest_cache`, `dist`, `build`, the one set an AIOS's walks leave out too) holds none. A skill step resolves to its package, and to a tree's node only where no package holds it.
`packages/sccc/tests/test_choice_step.py` proves the step's grammar, its resolution to a folder and to a tree's node with
its coordinate, its roll-up as the instruction to choose, and its refusal of a node that holds no option.

Minting a chain through these doors, never by hand, follows `.claude/rules/22-seq-mint-attention-chain.md`.

## §6 Personas — personacc and personapack

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**personacc** (`packages/personacc`) compiles a whole persona. A `PersonaBundle` is description blocks + a
set of attention chains + at least one CoR that uses them. A `Block` is a kind (any string), a language
and a body; a body that parses as a chain in its language grades `chain` and is melt-gauged like a CoR,
anything else grades `prose` and is reported. `lint` checks the notation, `uses_them` checks that the
CoR's moves appear as foci in the bundle's chains (warnings by default, violations with `strict=True`),
`package` writes one `SKILL.md`, and `seat` returns the keyword arguments `make_gba` takes (§8): the first CoR as
the agent's own chain of reasoning, and every further CoR as a seat — `make_gba` seats each as a branch of its own, a
lord with its `CLAUDE.md`, its CoR and an attention chain of its own moves, so an agent made from a bundle of several
CoRs holds every one, each reached by reading into its branch.

> **END OF STATE FENCE**

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**personapack** (`packages/personapack`) is a library of ready bundles. Each `PackEntry` carries the
bundle, its invocation terms, provenance, an activation grade — `seed` < `proven-in-forge` <
`tested-with-receipt` — the receipt behind the grade, and its domain. It holds ten: the three seed
personas, five proven in the forge (Aegis, SdnaSynth, HormoziAegis, FrameBudgetGuardian and ParamitaReader), and two
tested with a live model (Bodhisattva and SamayaReviewer).
What stands behind a grade is in the package's folder, so a grade is checked from a release: `proven-in-forge` by the
package's own test, which seats every persona through `make_gba` and checks the agent closed; `tested-with-receipt`
by `packages/personapack/evidence/` — for Bodhisattva the script that seats it, the task the seated session was given
and what it wrote; for SamayaReviewer the file it reviewed, the defects planted in it, what it found and what a
session without the persona found. A persona carries the grade the evidence in that folder supports.

> **END OF STATE FENCE**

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
personas the agent carries are named after it — and its own sections in the order given:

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

## §7 The agent tier — `chainaios`

`packages/chainaios` builds on the chain compilers and installs the `chaincompiler` command (`layers`,
`demo`, `persona`, `persona-step`, `gba new|construct|mint|search|check|hba|rebuild`, `aios new|adopt|check|show|choose|grade|gap`,
`cog new|flow`, `agent seat|call|record`, `done set|show|check`).

- **`construct_language(domain, ac_chain=, cor_persona=)`** mints a domain's attention chain, its CoR (the
  BANDIT unless one is given) and a skill chain over both — three skill dirs in one call.
- **The constructors forge strict.** `construct_language` and `roll_up_algebra` — and so `make_gba`,
  `construct_into` and the commands over them — forge each attention chain with its vocabulary pinned and gate the
  chain against the language made from it before it is packaged, refusing a chain its own gate refuses;
  `strict=False` forges the shape alone (§3). That language is made of the chain alone (`replace=True`): a name
  minted again with another chain, into a store that already holds its language, gets the new chain's language.
- **`chainaios.persona`** is the front end for a glyph-persona program: its `[VarDefs]` become a GlyphSteer legend
  (`legend.json`), its numbered `⚙️` steps a workflow (`workflow.json`), its `[ROLE]` header a `SKILL.md`, and a
  legend chain is gated through GlyphSteer's grammar. The workflow is walked: `Workflow` is a cursor over the steps
  that follows their control flow — a step marked `🔁` with a range sends the walk back to the range's first step
  and counts a round, and the step after it, the terminal one, is reached only when the user confirms and only
  after a whole round — and `chaincompiler persona-step <folder>` keeps a walk in the persona's folder between an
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
  validates with zero violations. The persona carries two standing instructions: keep a graded knowledge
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
  system's own granular view of itself.
- **`chainaios.detectors`** registers five detectors under SkillTree's entry-point group `skilltree.detectors` — an
  AIOS, a skillchain, a chain of reasoning, an attention chain and a syntax (§10).
- **`chainaios.record`** keeps the record of every agent `make_gba` makes on a machine — one JSON file under Claude
  Code's configuration folder, or the path the environment variable `CHAINCOMPILER_AIOS_RECORD` names — which the
  navigator reads (§14). A row names its agent by its domain — what it was made to be — and by its folder's name only
  when it has none, since an agent made at `<project>/agent` is not named `agent`. Every agent made is on it, whoever
  made it and from wherever: a record that cannot be written
  never fails a make — `make_gba` reports whether its row was recorded — and `carry` takes the rows of another record
  file into the user's, which is how what a seated agent makes reaches it (§20). The record holds only agents that are
  there: a read leaves out every row whose folder no longer holds its manifest (`aios.json`, or a GBA's `gba.json`), and
  each write of the file leaves it out too, so a removed agent leaves the record with its next write.
- **`chainaios.slot`** is the agent slot: the binding, the launcher and the call (§20).
- **`chainaios.aios`** is the general AIOS, the one object every maker calls: what every agent shape of §8 is a case of
  (§8, THE GENERAL AIOS). With it chainaios is the SDK of this layer — every operation an instance offers is a function
  of it, and the repository's scripts that do SDK work call it instead of holding the work themselves (§17). Its file
  is `packages/chainaios/src/chainaios/aios.py`: `Aios.make`, `adopt`, `load`, `check`, the two places, and the
  choice points read through `sccc.choice_node` (§5); its tests, `packages/chainaios/tests/test_aios.py`, adopt a
  folder someone else made and prove every law of THE GENERAL AIOS (§8) on it, the choice point in a nested tree
  among them.
- **`chainaios.tree`** (`packages/chainaios/src/chainaios/tree.py`) is the door any instance builds a tree from
  source folders through — `build_tree` roots the folders under one node and materializes the tree with
  coordinates, refusing a source with no skill or no description — which `scripts/build_dev_skills.py` calls (§17);
  `packages/chainaios/tests/test_tree_door.py` proves it and the GBA rebuild from its own manifest that the scripts
  call.

## §8 The agent shapes — GBA, COG, HBA and the lattice

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

An agent shape is a folder an agent goes to and becomes: reading a file inside it makes Claude Code inject
that folder's `CLAUDE.md`, rules and skills (`.claude/rules/02-the-autoload-mechanism.md`). The shapes
were built in four stages.

> **END OF STATE FENCE**

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**Stage 1 — the GBA** (General BanditAgent, `chainaios.gba`). `make_gba(domain, root, atoms=, persona=,
role_block=, rule_blocks=)` writes a persistent folder: `CLAUDE.md` (the role), `.claude/rules/` (the
loop, the law, the knowledge-base reward record, self-expansion), a coordinate-addressed SkillTree of the
gated chains, `kb/`, the `bandit-chain-system` skill, a rebuildable search index, and `gba.json` — the
manifest, which names every gated body relative to the folder. The bodies live in the sibling folder
`.<name>.src/`, so a GBA rebuilds wherever it is copied together with that sibling, and a rebuild refuses
when a body is missing rather than writing a stub in its place.
`construct_into` is the explore arm made to persist: it mints a new chain system, adds it to the tree,
re-materializes and re-indexes. `search` is BM25 over the tree, scoped by coordinate. Every tree change
goes through one path (`_apply_tree`), which keeps the knowledge base, the agent definitions and the
identity across the rebuild. A rebuild keeps the agent's folders in place: the tree is materialized into a folder
beside it and merged in — a folder both hold kept and merged, a file replaced, what the new tree no longer has removed
last, the `kb/` never touched — so the agent's folder and every node of its tree are the same folders afterwards, and
a shell standing in any of them keeps its working directory across a construct. A seat that cannot be seated is
refused before anything is written. `seats=` gives
`make_gba` every further chain of reasoning the agent holds beside its own: each is seated as a branch of its own
(`seat_persona`, §6). The identity is the manifest's profile: `role_block=` and `rule_blocks=` persist
there, and a custom `rule_blocks=` REPLACES the four default blocks, so `default_rule_blocks(domain)` returns
them for a caller to extend (`{**default_rule_blocks(domain), "<its own>.md": …}`). `check_gba` — the
`chaincompiler gba check <root>` door — reads `closed` again on disk at any time: every body the manifest names
present; the materialized tree (`skilltree.json`) having the manifest's shape and validating with zero violations;
every `SKILL.md` in the folder a node of that tree or the `bandit-chain-system` copy, so a skill written into it by
hand is listed as unlisted; every `SKILL.md`'s frontmatter parsing; and every node's `SKILL.md` equal, byte for byte, to what its source
materializes to — the manifest's tree written again into a scratch folder — so a body edited by hand inside the tree
is listed as edited. It exits non-zero when any fails. An agent made inside the folder, with its `.<name>.src/`
beside it, is checked on its own.

> **END OF STATE FENCE**
- **Named chains.** Every attention chain is made once, under the name given to it: an atom written `<name>=<chain>`
  is the chain `<name>`, and one written alone is `<domain>-attention` (`-<n>` when several are unnamed).
  `named_atoms` reads the names, for `make_gba`, for `construct_into` and for `chaincompiler gba new`, `gba hba`,
  `cog new` and `gba construct`, the first three taking one `-a` per chain. A name given twice, or one the agent already
  holds — its root, a reasoning chain, its loop, or any chain or persona an earlier make or construct wrote — is
  refused, since every one of them is one folder beside the agent and two of one name would be one folder.
- **The sibling mint.** An agent that needs another agent makes a sibling, never a chain inside itself:
  `spawn_sibling` (`chaincompiler gba mint <root> <name> -a …`) makes a whole GBA in the folder beside the minter's —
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
  project and runs the one it read, whatever the file holds afterwards.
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
  folder — from the agent's own manifest and materialized tree, its sources unread, so an agent whose sources are gone,
  which is never rebuilt, is still answered; `scripts/tests/test_gba_role_texts.py` reads every GBA the git tree holding
  this repository tracks — the source home's whole tree, or the repository alone in a clone — and refuses, naming it,
  an agent whose role or lord text differs from what `role_texts` gives by a byte.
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
  that walk, made the first time a reader needs it and kept with the AIOS, each `SKILL.md` in it read at most once by
  the AIOS's own readers (the detectors read a skill's kind through SkillTree, on their own) and a name looked up by its
  folder's name before its file — so a viewer that adopts an AIOS and checks it walks its folder once, and the detectors
  `check` runs read the folders that walk holds as the AIOS's own. The walk is kept until `refresh`, and a check that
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
runtime engine: the agent walks the folders. The COG's `CLAUDE.md` is `CogRoleSyntax` filled (§6).

**Stage 3 — the HBA** (`chainaios.hba`). `make_hba` writes a GBA whose loop dispatches instead of acting
inline: `.claude/agents/select-agent.md` decides between running a proven chain and constructing one, and
`.claude/agents/construct-agent.md` builds the missing chain in its own context window, so the
dispatching agent's context never fills with the material needed to build it. Claude Code's Agent tool
does the delegation at run time. The HBA's `CLAUDE.md` is `HbaRoleSyntax` filled, and each seat's agent definition is
its frontmatter, which Claude Code reads, then `HbaSeatSyntax` filled (§6).

**Stage 4 — the lattice.** `make_cog(seats=)` makes any of the three seats an HBA — the eight `PATTERNS`,
from all GBAs to all HBAs.

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**Worked agents.** `personas/chainforge` (diagram construction: a root persona and six branch lords) and
`personas/systemic-archive-narrator` (a root and five) were built through these doors, their bodies kept beside them in
`personas/.<name>.src/`; `examples/nutrition`
rebuilds the dietc compiler as a GBA whose chains call dietc's Python tools (`DIETC-AIOS-REBUILD.md`).

> **END OF STATE FENCE**

## §9 Goldenization — goldenreq

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

A gauge may detect quality; it may never certify itself. **goldenreq** (`packages/goldenreq`, stdlib only)
is the gate between them. A gauge files a request — kind `chain-golden`, `rule-adopt`, `template-promote`
or `pack-grade-bump`, the candidate, the evidence, the promotion asked for — onto an append-only queue. A
handler accepts or rejects it; a rejection must carry a reason; every verdict is appended to a verdicts
file in the acceptance-verdict shape, so the verdicts can later train an acceptance model. Only an accept
fires an effect: `chain-golden` appends an `ACCEPTED-BY` line to the knowledge-base note; `pack-grade-bump`
returns the next grade; `rule-adopt` adopts the rules its candidate names (`<rulecatcher store>#<rule id>,…`)
through rulecatcher's own adopt path, so a rule adopted before for the same prefix is displaced and the change is a
decision in the rule's history, made by the handler and sourced to this gate; `template-promote` copies its
candidate, a skill folder, into the canonical set — a folder of skill folders with one index, `canonical.json`,
naming who accepted each and on which request — and refuses a candidate whose name the set already holds with other
bytes. An effect that cannot reach its target raises, and the request stays pending. rulecatcher is imported only
when an adopt is ruled (`goldenreq[rules]`), so the gate itself installs with nothing.

> **END OF STATE FENCE**

A fifth kind, `mint-grant`, asks that an agent be allowed to mint sibling agents (§8): its candidate is the agent's
folder by its absolute path, its effect writes the grant file beside that folder, and a request that names no asker,
or an accept by the one who asked, is refused, the request staying pending. `goldenreq file <kind> <candidate> --requester <who>` files a request from the command line,
beside `list`, `accept` and `reject`.

## §10 Organization — SkillTree and the tree law

SkillTree is its own package and project (`agent-skilltree` ≥ 1.1.0 on PyPI, import `skilltree`).
ChainCompiler uses it to materialize trees, validate them, address every node with a coordinate (`0` →
`0.1` → `0.1.1`) and search them (scoped by coordinate). SkillTree is a program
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

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

The law is `.claude/rules/01-everything-is-a-tree.md`: no bare forest — every set is rooted and every
region reachable from every other. The substrate fact it rests on is `.claude/rules/02-the-autoload-mechanism.md`:
Claude Code loads one layer of `.claude/skills/`, and descending is a Read into the child's folder.
This repository's own dev skills keep that law: they are one tree, `cc-skills/tree/`, eight skills under one root,
and the repository's `.claude/skills/` holds one skill, the entry that names the tree's root (§17).
SkillTree's search, from its 1.0, reads any query — one with no word in it finds nothing, and an operator word is a
word; ChainCompiler's doors to it, `si_search` and `chaincompiler gba search`, send it the query's words alone,
lowercased, and answer a query with no word with nothing.

> **END OF STATE FENCE**

## §11 Retrieval steering — glyphsteer

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**glyphsteer** (`packages/glyphsteer`, roadmap P8, research) annotates a corpus with a compiled glyph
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
the separator before it builds the tag chain rulecatcher reads; and a search query with no word finds nothing.

> **END OF STATE FENCE**

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**What the dense regime does on real text.** The fourth question — does the glyph lift retrieval in embedding space —
is measured by `packages/glyphsteer/experiments/dense_retrieval_lift.py` through `eval.retrieval_lift_dense`, its
result kept beside it (`experiments/results/dense_retrieval_lift.json`): on 13,054 reviews of 232 products from Amazon Fine Food Reviews (926 queries; the annotation each review's own star rating, so a perfect annotator; the model `paraphrase-multilingual-MiniLM-L12-v2`), MRR is 0.410 with no glyph, 0.416 with the facet said in words, 0.413 with the glyph on both sides, 0.411 at best under the anchor reshape (`reshape w=1`) and 0.068 at `reshape w=8`, where the facet outranks the topic; ranking only the documents annotated with the facet gives 0.608. So the glyph's direction in an
embedding space is real and too weak to steer a ranking, the reshape buys the facet only by giving up the topic, and
what steers is the annotation used as a filter — the lexical regime's tag. GlyphSteer steers by the tag; the dense
regime stays a measurement.

> **END OF STATE FENCE**

## §12 The archetype compiler

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**archetype** (`packages/archetype`) compiles an archetype as a state machine rather than a name: Persona,
Shadow (the persona's denied inverse), Self (holding both), Odyssey (a succession of journeys, one per
other archetype met, ending in a post-return journey) and Becoming (the next archetype). From one seed it
infers the missing aspects, builds the Odyssey, validates constraints C1–C6 and emits readable text,
triples, Prolog, Cypher, JSON or a `SKILL.md`.
Its specification, `packages/archetype/ARCHETYPE-COMPILER.md` (cited throughout the package by section), and its
companion, `packages/archetype/ARCHETYPE-MUSIC-CORRESPONDENCE-MAP.md`, which grades each of its music
correspondences, are in the package's folder. They hold the compiler's own theory and nothing of any system built
above ChainCompiler (§0).

> **END OF STATE FENCE**

## §13 The chapter rung — SkillTome's

A chapter, a volume and a tome are SkillTome's things, and a layer holds nothing of the layer above it. The chapter
rung — the package `skill2framework`, its chain and its six stage skills — is SkillTome's (`../skilltome/DESIGN.md`),
which takes them from this repository's history. This folder holds none of it: no package, chain or skill of the
rung, and the plugin carries nothing of it.

## §14 The self-interpreter — si

**si** (`packages/si`) runs the chain dialect: Python with ChainCompiler's operations injected as names
(`forge_ac`, `forge_cor`, `forge_sc`, `construct_language`, `SkillTree`, `materialize`, `walk`,
`build_exchange` — the market package's — `tree_to_mcp`, …). `walk` and `reachable` traverse a materialized tree by its
breadcrumbs, resolving each relative breadcrumb at its node's folder; `read_skill` finds a skill by name
anywhere in the tree, with or without its coordinate prefix. `tree_to_mcp` turns a tree into
an MCP server launcher, and `scaffold_repo` stamps a federated node repository from a tree.
**The self-interpreter is two tools, held by two different agents.** Its building half — `si_interpret`,
`si_tree_to_mcp` and `si_scaffold_repo`, the server `si.build_server`, console command `si-build-server` — is the
maker's own build tool: it is loaded in CompiloApe's sessions and in no host's, since it builds skillchains and below
inside an AIOS that is being made. A seat asks for it: `chaincompiler agent seat --build-tool` registers it for that
agent's sessions, and no other tool server with it (§20). Its moving half — `si_walk`, `si_reachable`, `si_read_skill`, `si_search` and
`si_aioses`, the server `si.server`, console command `si-server`, which the plugin's launcher starts through uv (§16)
— is the navigator at the user's own agent. `si_aioses` lists the record of every AIOS that person has made (§7), so
the caller never has to know a tree's folder beforehand. The stamper `scaffold_repo` is a tool of the building half.
What it stamps carries ChainCompiler itself: a `requirements.txt` pinning `chaincompiler-si` at the release, which
brings the library; a `.mcp.json` registering both servers through uv; and a launcher, `serve_mcp.py`, that finds its
tree from where the folder sits and fails with an error naming what is missing when the tree is gone. It writes the
instance's own registry and, given a parent registry on disk, registers the instance there. An agent in the instance
is bound, launched and called through the agent slot (§20).
⚠ `si_interpret` executes arbitrary Python with the permissions of the process running the server. It is
an execution surface: run only programs you trust.

## §15 Exchange, marketplace and federation

An exchange holds several skill trees under one master (the market package's exchange format). The marketplace is a
git repository: `registry.json` lists entries that point at trees, each `unverified` or `verified`. A
contribution is a pull request that adds an entry; `contribute.yml` runs the base branch's copy of the market package's
gate against the PR's data, read-only and without secrets — `registry.py` run by its path, on the standard library
alone, so no install and no outage of a package index can fail it — which admits a valid entry as `unverified`. Only a maintainer promotes one (`ccmarket promote`). A registry entry can itself
be a child registry, so marketplaces federate into a tree (the market package's `walk_federation`); the plan is
`FEDERATION.md`. A hosted endpoint, discovery across users and a reputation tier are no part of ChainCompiler:
they are the network's that encloses its marketplace.

**What ChainCompiler's marketplace lists.** Each layer keeps the marketplace of its own kinds. ChainCompiler's lists
what an instance of it makes and holds — an AIOS, a skillchain, a chain of reasoning, an attention chain and a syntax —
beside the kinds its registry already takes (a skill, a tree, an exchange, a tool server, a child registry), each of
them part of the same system. An instance publishes what it makes to its own marketplace by itself, and a stamped
instance's registry joins under its parent's. SkillTome's platform encloses this marketplace and shows it as one filter
of its own; ChainCompiler's never knows it is enclosed. The marketplace's code — the local list, the registry with its
trust levels and its gate, the walk from a registry to its children — is ChainCompiler's, in a package of its own,
and so are the exchange (several trees in one repository under one master) and the reports queue (the record of a
skill that was needed and missing, or should have been used, which whoever improves a tree reads and closes). That package is
`chaincompiler-market` (`packages/market`, import `ccmarket`, command `ccmarket`): its five modules — `exchange`,
`reports`, `registry`, `federation`, `marketplace` — came from SkillTree's history with their tests. Beside the reports queue it holds the rest of what keeping a tree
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
local list; a child registry is admitted to a federation only when it names, as its parent, the registry that lists it
(`validate_federation`) — one naming no parent is refused like one naming another, since either could be listed under
any registry; `ccmarket exchange validate` exits 1 on an error. Every
agent `make_gba` makes keeps a `registry.json` of its own beside its `gba.json`, listing itself and each chain it
holds, an entry keeping its trust level across rebuilds. SkillTree, a
program with nothing to list, keeps only what its papers describe (`../skilltree/DESIGN.md` §6).

## §16 The plugin

**What the plugin carries, in the design.** The plugin delivers ChainCompiler to whoever installs it: its capability
skills and its library, and the Skill OS over the installer's own skills — a usage hook (`hooks/hooks.json` runs
`hooks/log_skill_use.py` through uv after every use of the Skill tool: standard library only, one line per skill opened into
`skill-usage.jsonl` in Claude Code's configuration folder — the one the session's transcript is in — never a failed
tool call), an agent (`agents/skill-improver.md`,
which works the open reports: it makes or fixes one skill per report, checks it, and closes the report) and two
commands (`commands/improve-skills.md`, which hands that agent the queue, and `commands/skill-dashboard.md`, which
checks a folder's metadata and writes its dashboard, §15). The agent and the commands carry no version pin: each
runs `ccmarket` the way the shipped `report-missed-skill` skill says to. It registers no build tool for its installer: the building half of the self-interpreter is
registered in the maker agent's sessions and in no host's (§14 · §20). It carries nothing of the chapter rung, which is
SkillTome's (§13).

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

`.claude-plugin/plugin.json` and `marketplace.json` make the repository its own marketplace: the plugin, and the base skill
package it depends on.
The payload is `skills/`: the eight capability skills generated from the compiler build-functions by
`scripts/build_meta_ape_skills.py` (APE's four and the four `*CC`), `bandit-chain-system`, `glyphsteer`
and `glyphsteer-dense`, `report-missed-skill`, the two style chain systems minted through the doors
(`adam-curtis-narration-style`, `explain-something-fractally`, each with its parts and its tree),
and `bigdog`; `.mcp.json` registers the navigator (below). Each capability skill opens the base skill package's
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

> **END OF STATE FENCE**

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

**How a plugin install gets its Python: from PyPI, through uv, pinned to the release.** uv is the plugin's one
prerequisite, and nothing is installed into the user's own Python:
- `.mcp.json` launches the self-interpreter through the plugin's own launcher, `server/launch.py`, as
  `uv run --no-project --quiet ${CLAUDE_PLUGIN_ROOT}/server/launch.py --from chaincompiler-si==<release> si-server`
  (`scripts/uvline.py`'s `server_launch`). Claude Code gives a server thirty seconds to answer `initialize`, a plugin
  cannot lengthen that, and the real server cannot meet it on a new machine: there uv first installs its seventy-odd
  packages, so `si-server` answers more than a minute after it is started. The launcher needs nothing but the standard
  library, so uv starts it at once, and what it answers before the real server is up is what the real server would
  answer: `initialize` with the protocol version the client asks for, or the real server's newest when the client asks
  for a newer one, and the one capability it serves, its tools; `tools/list` from the stored list; `ping`. Both stored
  answers, `server/initialize.json` and `server/tools.json`, are the real server's own, written by
  `scripts/build_server_tools.py` (whose `--check` refuses a stale one), and `si`'s build file bounds `fastmcp` to the
  major they were written under. The real server states the release as its version (`FastMCP("self-interpreter",
  version=si.__version__)`), the version the launcher answers with too, so the stored `initialize` answer moves with the
  version line — `set_version.py` writes it, `check_versions.py` refuses one that differs — and a `fastmcp` release
  inside the bound changes it only by changing a protocol version or a capability. The probe a newer Claude Code opens with, `server/discover`, is refused at once, so it
  goes straight to `initialize` instead of waiting out the probe. The launcher starts the real server behind it as
  `uv tool run --compile-bytecode --from chaincompiler-si==<release> si-server`, in an environment uv resolves from PyPI
  at the release's version (§18), compiles once and caches. Once the real server has answered its own `initialize`,
  every message passes through unchanged, both ways, as bytes — the real server's transport is UTF-8 and nothing in the
  launcher decodes what passes, so no locale or Windows code page touches it — written to the server by one thread in
  the order it came, never by the thread reading the server's answers. A request that arrives before then waits for it;
  every request the launcher cannot deliver is answered with an error naming why — the server ended before it answered,
  the client closed first, the server's input refused it — and a line that is not one JSON object is answered with an
  error; a server that ends after serving ends the launcher with it.
- Every shipped skill that has an agent run code from one of the fifteen, or from an outside distribution they rest
  on (`agent-prompt-engineering`, `agent-skilltree`), names how a plugin install runs it, once, before its first code
  block, covering every block and command in the skill: `uv run --no-project --with <distribution>==<release>
  python3` for its Python, and `uvx --from <distribution>==<release> <command>` for a console command (a command a
  distribution installs). The line names every distribution the code it runs imports, a lazy or optional import
  included (`roll_up_algebra` writes its legend only with `glyphsteer` present), an outside one at its lower bound —
  `agent-prompt-engineering>=0.3.0` (§4), `agent-skilltree>=1.1.0` (§10), the bounds `scripts/check_versions.py` holds
  every build file and every uv line to. The same line says that from a clone where `./install.sh` ran, the clone's `python3` runs it, so the copy
  a GBA carries (§8) is true in both places. The wording is `scripts/uvline.py`'s, which the two skill generators
  (`scripts/build_meta_ape_skills.py`, `skills/bigdog/build.py`) write from and the hand-written skills carry.
- A step that needs this repository's source — a script under `packages/*/experiments`, the dense sidecar's compose
  file, a package's test run — says it needs a clone of the public repository.
- A `SKILL.md` under a `.claude/skills/` folder or a package's own folder that carries a shipped skill's name (the
  glyphsteer package keeps one in its own `.claude/skills/`) equals that shipped skill byte for byte, a file of its
  own and not a link nor reached through a linked folder. The dev skills' tree carries four shipped skills as nodes
  under their coordinate names, generated from the shipped files and held to them by `build_dev_skills.py --check`
  (§17).
- The plugin's manifests describe how it gets its Python — through uv, from PyPI — and not as `./install.sh`.
- `scripts/check_versions.py` (§18) refuses a shipped skill whose code has no such line, or whose line misses a
  distribution the code it runs imports — the lazy reaches it knows are in its `LAZY` table.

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
skill nested ones included, the launcher's files, the pinned server), the check that the session's `python3` imports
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
  release's version, and its cached copy holds every shipped skill, the launcher with its `initialize.json` and
  `tools.json`, and a `.mcp.json` launching it pinned to that release.
- **The run** — a headless session on the user's own login (the install's configuration is signed out), whose only
  additions are that cached copy and its dependency's (`--plugin-dir`, once each, since Claude Code refuses a plugin
  given by its folder whose dependency is not loaded beside it), and whose `python3` imports none of the fifteen (checked in the same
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

## §17 The project surface

`README.md` is the public face and holds the changelog. `roadmap.json` is the source of the phases;
`scripts/update_site.py` renders it into `assets/roadmap.svg`, `site/data.json` and the board
`.claude/rules/chaincompiler_states.md` — generated files are never edited by hand, and `deploy.yml` fails a push
whose generated files are stale — and `ROADMAP.md` mirrors it in prose. `site/` is the GitHub Pages site (the roadmap, a workbench, and
the development log built by `scripts/build_blog.py`). `hooks/`, `commands/` and `agents/` hold the plugin's usage hook
(`hooks.json`, `log_skill_use.py`), its two slash commands and its agent, the Skill OS's own (§16); a file in
`commands/` or `agents/` is a command or an agent, so neither folder carries an index of its own.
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
byte of another encoding replaced, so such a file is searched like any other and stops nothing — and for a machine path, the publish
dry run into a local bare copy, and the tee probe of the plugin's launcher (§16, §18) — with their tests in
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
entry, regenerate the site and the board and fail if either is stale, then publish Pages) and `contribute.yml` (§15). A
branch of the public repository is never merged there: its work is ported to the source home, and the branch is then
closed.

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

The folder holds only what publishes. What the author keeps out of the public repository lives in the source home
outside this folder and is never published: the steward package, which the public repository's release pass removed,
is its own project, `not-unified/steward`; the internal design that pass relocated, the public repository's history
from before its rewrite, and every file of that history the source home holds in no other form are kept in
`not-unified/chaincompiler-internal`.
The public repository's three branches — the two bug sweeps `fix/bug-sweep` and `fix/confirmed-bug-sweep` (its pull
requests #1 and #2) and the backup of its history from before the rewrite — were ported home and closed: the sweeps'
fixes are in honeyc, dietc, glyphsteer and corcc (§3 · §11), each with a regression test, released as v0.1.64; the
whole history of all three, as git bundles, and the files of the backup held in no other form are in
`not-unified/chaincompiler-internal`; each pull request is closed with a comment naming the merge and the publish that
carry its work, and the branches are deleted. The public repository holds `main` alone.

> **END OF STATE FENCE**

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

Each package's distribution is named for its folder, save four whose bare names belong to other projects on PyPI:
`accc`, `archetype` and `si` publish as `chaincompiler-accc`, `chaincompiler-archetype` and `chaincompiler-si`, and
`skillchain` as `skillchain-compiler`; import names do not change. `rulecatcher` is held on PyPI already, as this
project's. In a clone, `install.sh` installs the fifteen editable with `--no-deps` and their outside dependencies —
`pydantic-stack-core`, `agent-prompt-engineering` ≥ 0.2.1, `agent-skilltree` ≥ 1.1.0 — from PyPI; before them it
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
PyPI holds all fifteen names as this project's, every one at v0.3.1, the first whole version of the line, and at each
release merged after it, each uploaded whole after its merge, since the next release merges only once the one before
it is whole; v0.3.0 holds fourteen, short of `framework`, a name PyPI does not allow, which v0.3.1 carries as
`skill2framework`. From v0.4.0 the fifteen hold `chaincompiler-market` in place of `skill2framework` (§13 · §15).

> **END OF STATE FENCE**

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**One version line.** A release's version, its README changelog entry, is every package's `version`,
every `__version__` a package defines, the plugin's version in `plugin.json` and `marketplace.json`, and the pin in
`.mcp.json` and in every shipped skill's uv line (§16) — the copies of the `bandit-chain-system` skill outside the GBAs
among them, the release re-applying every GBA under `personas/` so each carries the same bytes (§8). Every dependency
among the fifteen, an optional extra's included, is pinned to it exactly (`==`), so one pinned distribution brings the
whole release and nothing newer. Every build file declares every distribution its source imports — a lazy import as an
optional extra — and a build file that declares `agent-prompt-engineering` or `agent-skilltree` declares it at the
lower bound `install.sh` states (`>=0.2.1`, `>=1.0.0`); every other outside dependency keeps the bound its own build
file gives it. `scripts/set_version.py <version>` writes the version into every one of those places, and
`scripts/check_versions.py` refuses a tree in which any of them differs from the newest changelog entry, a dependency
among the fifteen is not pinned to it, a build file leaves an import of its source undeclared (an AST walk of each
`src/`, its outside modules mapped through the gate's `OUTSIDE` table), a build file does not give its package's page on
PyPI its folder's `README.md` (`readme`) and the repository's MIT license (`license = "MIT"`, under a `setuptools` build
requirement of at least 77, the first that reads a license written that way), a package folder lacks the repository's
`LICENSE` (each wheel ships it), a shipped skill's uv line is missing or incomplete (§16), or a copy of a shipped skill
differs; `scripts/tests/test_check_versions.py` plants each refusal. The
line starts at v0.3.0, the first version above everything the three lines held before it (the plugin was at 0.2.4), so
an installed plugin moves forward. Every release moves the whole line, whether or not a package changed.

> **END OF STATE FENCE**

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

**Publishing to PyPI.** Each of the fifteen is a unit of the publishing manifest — `chaincompiler-pkg-<folder>`, its
folder as `subdir`, `pypi` set, no public repository of its own, `auto_publish` off (scalable-publishing's `DESIGN.md`
§4) — `rulecatcher` among them, so a hand upload is never again a path. A release's packages go to PyPI after its merge:
as soon as the publish commit naming the merge is on the public repository, each of the fifteen is built from a clone
of the public repository at that commit and uploaded by `scripts/upload_release.py`, through scalable-publishing's
`bin/publish_package.sh`, which refuses a version PyPI already holds. That runs before anything else in the release's
after-merge proof, because between the publish commit and the upload the published plugin pins a version PyPI does not
hold. The driver uploads in dependency order — the self-interpreter's closure, then the packages the shipped skills'
uv lines name, then the rest — and uploads a package only once PyPI holds every sibling it requires, since a package
whose sibling is missing installs for no one and names in its metadata a sibling anyone could publish. PyPI lets one
account, and one address, create four new projects in any 86,400 seconds, counted from the creations themselves (its
`RateLimit-Policy` response header states the quota, `q=4;w=86400`; a refused try counts for nothing), and answers
`429 Too many new projects created` past it, while a version of a project it already holds uploads at once; so a
release that brings names PyPI does not hold yet takes as many runs of the driver as its new names need, each started
at least a day after the last creation of the run before and reading PyPI's state afresh, and reading a refusal of a
version PyPI holds at the release's own version as that package uploaded. PyPI also refuses some names outright — a
`400 Bad Request` on a new project whose build passed `twine check` — as it refused `framework`; no run uploads such a
name, so the package is renamed in the next release. A failed upload is reported by the error lines twine and the
publish script printed — PyPI's own words after an `HTTPError` — never by the output's last line, which is the build's
progress. The next release merges only once PyPI holds this one whole, or holds every package of it but one whose name
PyPI refuses, that package renamed in the next release, which is then the line's next whole version: v0.3.0 is short
of `framework` for good, and v0.3.1 carries it as `skill2framework`. Whether PyPI holds the release is read from each
package's version JSON, never the project's JSON, and the install from PyPI starts only once both forms of the simple
index list the release's files — its HTML page and the JSON form pip and uv ask for first, which PyPI's cache keeps apart
(`Vary: Accept`) — and every package was uploaded longer ago than the index's cache life, its `cache-control` max-age
(600 s): `upload_release.py --whole` reads all of it. Each of PyPI's pages is served through a cache, so in the minutes
after an upload one reader can be served a page's answer from before it while the next is served the new one — the
simple index for up to its max-age, each form apart: v0.3.3's fifteen were named by each version's JSON and the HTML
pages within 72 seconds of each upload, while pip, about five minutes after `chaincompiler-si`'s upload, found no 0.3.3
(the goal `chaincompiler-distribution-whole`'s C26 proof). So a version that reads 404 in the minutes after its upload
is read again before it is uploaded again (scalable-publishing's `DESIGN.md` §4). Then a fresh environment installs the release from PyPI alone — pip's install report showing every
one of the fifteen downloaded from PyPI — and §19's checks pass from a clean clone at that commit, against those
installs; then the plugin proof runs (§16). In every proof against an install, each package the checks import
resolves into that environment, never into the clone's source.
Before the merge, the release is proven from wheels: from the publish dry run's clone, each of the fifteen is checked
by `publish_package.sh --dry-run` and built by `python -m build` — the same build — into a folder the proof keeps; the
fifteen are installed non-editable from those wheels with the outside dependencies from PyPI, and §19's checks pass
from that clone against them. So a packaging defect, such as a file a package reads
that its wheel lacks, is found before PyPI is asked to hold it.

> **END OF STATE FENCE**

## §19 Tests and proofs

| check | proves |
|---|---|
| `pytest packages` | each package's own suite |
| `pytest examples/_all/test_all.py` (or `python examples/_all/run_all.py`) | one domain through ten packages end to end — persona, compile, gate, construct, organize, steer, interpret |
| `python examples/_all/bandit_self.py` | the roll-up closes on a domain and on the system's own components |
| `pytest examples/nutrition` | the dietc rebuild: the agent closes, and a real day computes through the tools |
| `pytest scripts/tests` | the version gate's planted refusals, the plugin grader's negative controls, the server launcher against a fake `uv` and its tool list against the real server, every Python block of the eight capability skills and `bandit-chain-system` run alone in an empty folder, the upload driver against a stand-in PyPI, and the release check's planted findings |
| `python3 scripts/check_versions.py` | the one version line, the build files' declarations, the skills' uv lines and every copy (§16, §18) |
| `lint-imports` | the layer contract of §2 |

> **WARNING: STATE MENTIONED IN DESIGN.MD -- NOT ALLOWED IN DESIGN. THIS MUST MOVE TO STATE FILE WHEN WORKED ON. DO NOT REMOVE THIS FENCE UNTIL THE STATE IS RECONCILED AND EVERY INTENDED THING IS BUILT AS INTENDED. DO NOT SKIP THIS.**

`examples/` sits outside `packages/`, so `pytest packages` alone does not run the examples; the nutrition example finds
its fixtures from its own file, so it runs against an installed dietc as against an editable one. A test reaches the
package under test through the environment's install, never a path insert into a clone's `src/`. Each release's counts
are in its changelog entry, and every check passes with no failure, with SWI-Prolog on the path, at the counts the
README's `## Status` states for the release.
Two proofs run these checks against installs, on every release (§16, §18): **the wheel proof**, from the publish dry
run's clone against the fifteen installed non-editable from their wheels, before the merge; and **the install from
PyPI**, from a clean clone at the publish commit against the fifteen installed from PyPI, after it — in each,
`scripts/whereimport.py` prints, inside the test session, where every package resolved, never in the clone. **The
plugin proof**, `scripts/plugin_proof.py`, follows the install from PyPI: the install into a clean Claude Code and a
headless session there, graded from its transcript and files.
The public repository runs them too: `.github/workflows/checks.yml`, on every push to `main` and every pull request, installs a
clean clone with `./install.sh` on Python 3.11 and on the newest, and runs `pytest packages`, both examples under
`examples/_all`, `pytest examples/nutrition` and `lint-imports`. Every action the three workflows use is at a release
that runs on Node 24. A release is still proven by its release flow, run from the source home.

> **END OF STATE FENCE**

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
seating its persona in the host; the agent checks what it made with `chaincompiler gba check` and `skilltree validate`.
Its worked example is AEGIS, an agent made this way that mints further agents, whose personas personapack carries (§6).
CompiloApe is this layer's maker agent and holds its build tool, the building half of the self-interpreter (§14).
**The agent slot** is ChainCompiler's own, general for any agent `make_gba` makes, and CompiloApe is its default
filling. `chaincompiler agent seat <folder>` (`chainaios.slot`) is the install: it refuses a folder that is no AIOS
with a manifest — made, or adopted (§8, THE GENERAL AIOS) — writes the launcher and the settings beside the agent, and records the binding — which agent an instance uses,
and where — in `chaincompiler-agents.json`, in the project's `.claude/` folder (scope `project`) or the user's configuration folder.
`chaincompiler agent call "<task>"` finds the binding from the project it is called in, hands the bound agent the
task through its launcher with the caller's environment left out, and returns what it made; when the project carries
a done-check, it runs the check once the agent has ended and reports `done` (§8).
With `--build-tool` the seat also registers the building half of the self-interpreter for the agent's sessions: a file
beside the folder, `<name>.mcp.json`, which the launcher names, with no other tool server loaded. Those tools run
outside the sandbox the agent's commands run in, so a seat asks for them on purpose, and a seat made without the
option removes the file.
**What a seated agent makes is on its user's record.** A seated agent's commands write only in its folder and the
project it was given, and the record of made agents is in the user's configuration folder. So the launcher names the
record, for the run, as `kb/made-agents.json` in the agent's own folder — which every rebuild keeps — and when the run
ends the launcher, which is outside the agent's sandbox, carries its rows into the user's record
(`chaincompiler agent record <file>`); the call carries them too and names the agents made in its report.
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
- **0.9.0 — every persona checked against the PAIA builder's persona spec.** Every persona ChainCompiler makes validates
  against the PAIA builder's persona spec before it is seated (§6, where the persona stands), once the PAIA builder
  publishes the package that holds it, the layer above APE that ChainCompiler then requires; and each persona text's
  `modes` section names, after APE's mode instruction, the other personas the agent carries (APE's `Modes.others`) — a
  GBA's root its branch lords (§6) — every agent made from those texts made again.

## §22 Held ideas

An idea held here is no task: nothing is built for it until what reopens it has happened.

- **Search over the tree for composing a chain.** A tree search (Monte Carlo tree search, as LATS 2310.04406 uses it)
  that chooses which skills go into a skill chain and in what order, in place of the agent's own judgment; never for
  looking a skill up, which coordinates and the index already do. Reopened by recorded cases — kept in an agent's
  `kb/` or the reports queue — where the agent's own choice of skills produced a chain that failed its done-check and
  a different choice from the same tree passed it.
- **A short paper on GlyphSteer.** Its material is §11's measurements: the lexical lift on the toy corpus, the three
  dense probes, and the dense regime's result on real text. Reopened by its author.
