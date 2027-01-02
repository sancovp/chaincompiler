# Backlog

The living task list. The phases live in [`roadmap.json`](roadmap.json), drawn on the site and
the board; this is the concrete, checkable to-do under them.

> Convention: `[ ]` todo · `[~]` in progress · `[x]` done. Keep it current — every
> PR that finishes an item checks it here and adds an entry in `CHANGELOG.md`.

---

## P25 — Every agent shape an AIOS of one class (no version announced, `DESIGN.md` §8 · §22)

An AIOS is a reflective folder, and that is part of how it works in this layer, carried up the stack from here:

- [ ] `Aios` a specialization of the PAIA builder's base class `AIOS`: waits on that project's base classes (its board's PA11) and on their package
- [ ] `GBA`, `HBA` and `COG` specializations of `Aios`: each is a dataclass of its own with free functions over it (`chainaios/gba.py` `GBA` · `make_gba` · `check_gba`; `hba.py` `HBA`; `cog.py` `COG`), and none is an `Aios`
- [x] every read, write and check of an AIOS's folder in this layer through the class, the two walks among them (`chainaios/aios.py` `Folder`, `_walk`), and no one-off function that finds an AIOS's files beside it — version 0.8.14
- [ ] an agent's `kb/` in one format, where three are written today (the rule block `03-kb-reward.md`'s graded notes, `aios.py`'s `kb/<node>/<option>.md` marks, `bandit.py`'s `glyphs:` header), joined with how OnionMorph makes an agent — the author's call, talked through before its design is written

## One way to every compiler, which says the steps (v0.8.23, `DESIGN.md` §14 · §21)

- [x] `how`, `make` and `check`, in Python and in a terminal, each an answer in words (§14).
- [x] The one list, `data/si.json`, written out from the library, read without importing (§14).
- [x] A higher package's list beside ours and laid over it, ours unchanged beneath (§14).
- [x] The four makers' pages say when one wants the thing and its steps, from the same text as the list (§16).
- [x] A model given a task and the three functions, and no command: MiniMax-M4, 29 December, on the words as they stand, 24 throws over eight tasks in a person's words: 23 the kind wanted, all 24 right by `check`, and each of the 15 that met a refusal got out of it.

## It writes and checks, and runs nothing it made (v0.8.22, `DESIGN.md` §0 · §5 · §14 · §21)

- [x] The commands that kept how a chain stands and who had answered, taken out with their two files; each word typed says what to do instead (§5).
- [x] A chain's page says to stop and ask (§5).
- [x] The tool server that ran any Python it was sent, and the seat's option for it, taken out (§14 · §20).
- [x] `gba give` says where each skill went and why, and refuses first what the agent would not take (§10).
- [x] CompiloApe's skill for a chain that asks, and its installer, changed with it.

## A tree ordered by what its skills mean (v0.8.21, `DESIGN.md` §10 · §21)

- [x] a skill given to an agent stands under what it is a part of, said by somebody with the reason, and a whole tree ordered so: `gba give`, `chaincompiler tree order`
- [x] the map of where one is, in every node, when asked for
- [x] a name written together found by its single words, by `gba search` and `si_search`
- [x] what differs from the design marked in it

## A flow keeps its steps inside an agent (v0.8.20, `DESIGN.md` §8 · §21)

- [x] a chain given to an agent says every step from its page, and a chain told with its own line stands in the tree by that line
- [x] the pages say which of SkillTree's commands tells what about a tree
- [x] no file of an agent or a COG names a folder of the computer it was made on (§8)
- [x] a file `rulecatcher normalize --in-place` rewrites is whole at every moment (§3)
- [x] `write_skill(…, as_given=True)` keeps a skill's name to the letter (§4)
- [x] the plugin's two commands are skills (§16)
- [x] the pages say what is so: the manifesto's pattern named, no count of tests by package, no version announced that nobody works on, the upload as it runs

## Who calls names the model (v0.8.11, `DESIGN.md` §20 · §21)

- [x] the model, its address and its key named by who calls, and told in the answer
- [x] how a call stands, in words a program can hold: `chaincompiler agent state`, and `state` and `wants` in the answer

## A thing of a kind nobody has coded (v0.8.10, `DESIGN.md` §5 · §21)

- [x] a kind told in a file, and a thing of it made and given to an agent by one command: `chaincompiler build`
- [x] no page made here holds what Claude Code acts on by itself as it loads
- [x] no call and no launcher sends a person's login or key to an address it does not belong to, and none starts an agent whose own settings nobody admitted (§20)

## No agent says what the next call starts (v0.8.9, `DESIGN.md` §20 · §21)

- [x] the binding denied to every seated agent, by its file tools and its commands, and found by its very name alone
- [x] how a term of a chain is written, once in `accc.acts` and carried to every place where one is written; every example a reader copies in acts; a word of advice on a chain of topics
- [x] `gba new`, `gba hba` and `cog new` refuse a folder where an agent stands
- [x] no command and no call writes over a file it did not make, or deletes one: one question before the first write, `chaincompiler.standing`, and every tree written in place; nor over one of its own that a person changed since: `gba keep` takes their words in, or they are kept beside
- [x] the public skill `make-agent`, to which every page on a chain, a language or a persona leads; a skill packaged is described by WHEN it is wanted
- [x] the library's persona for an offer under a name of its own, OfferAegis, as its source has it

## What any compiler makes, any agent can hold (v0.8.8, `DESIGN.md` §5 · §8 · §21)

- [x] a skill made elsewhere given to an agent: `give_skill`, `chaincompiler gba give`, under a node a skill chain chooses from
- [x] a made compiler a skill's folder, used from its page: `chaincompiler compiler use`
- [x] `gba new` with a persona, a role and rules; `personacc role` and `package`; `sccc package`; `chaincompiler parts`; `si-stamp`
- [x] a trial piece, `examples/keeper`, each floor by one command
- [x] who asks for the mint grant known under every prefix, so it cannot accept its own request
- [x] the registry's check with a layer's own kinds, and an empty name refused

## The deep compilers (v0.8.7, `DESIGN.md` §5 · §10 · §21)

- [x] compile a compiler: `chaincompiler compiler new <file>`, a chain compiler from one file, tried before it is written
- [x] compile a metacompiler: `chaincompiler compiler family <name> <compilers>`, what they share and what each fills in, and `compiler new --family`
- [x] accc made again from its file, from a family it is of and from one it is not, by its own tests
- [x] accc refusing a second held term and a term that is no word
- [x] no tree code of ChainCompiler's own: every write, merge, walk and read of a tree through SkillTree
- [x] a call passing over the account's own home, and a run kept to one folder's agents

## An AIOS measured without the AIOSes inside it (v0.8.6, `DESIGN.md` §8 · §21)

- [x] the walk passing by what lies below a folder that carries a devdir until a name is looked for there; no file's name kept, and no text of a skill that is not the AIOS's own; every answer the same
- [x] `leave_out`: folders a caller names that no walk of the AIOS enters, a choice point's search among them

## P26 — The plugin runs the packages it carries (v0.8.5, `DESIGN.md` §16 · §21)

- [x] `run.py` at the plugin's root: the packages in the plugin's own folder first, PyPI only where that folder is not there, one plain sentence when neither can be had; the server and every shipped skill's line started through it, none naming a version of ours
- [x] every Python block of every shipped skill run alone by a test, the dense half's left out; `glyphsteer`'s search over SkillTree and `bigdog`'s grade ladder mended

## P24 — The persona checked against its spec (no version announced, `DESIGN.md` §6 · §22)

- [ ] **The persona checked against the PAIA builder's spec** (`DESIGN.md` §22): every
  persona ChainCompiler makes validates against the PAIA builder's persona spec before it is seated, once the PAIA
  builder publishes the package that holds it
- [x] **The mode section names the agent's other personas** — version 0.8.13 (`DESIGN.md` §21, its line; §6): each
  persona text's `modes` section names, after APE's mode instruction, the other personas the agent carries (APE's
  `Modes.others`), each with its page — a GBA's root its branch lords, a lord those below it, a COG its three seats

## P23 — What reading the code against the design found (v0.8.4, `DESIGN.md` §6 · §7 · §9 · §12 · §15 · §16 · §17 · §21)

What an investigation of every file, held against the design, showed the code owes, each a change of code:

- [x] every shipped skill tells an agent to run its Python from a file: Claude Code refuses some of the scripts piped in as they said, before they run (`scripts/uvline.py`, `DESIGN.md` §16; CompiloApe's FL8)
- [x] goldenreq's `dispatch` hands `bump_pack_grade` the grade asked for as the grade held, so an accepted request for `proven-in-forge` returns `tested-with-receipt`, a grade that needs a receipt nobody gave; and with no promotion named the command files the kind as the grade, so its accept always raises (`goldenreq/effects.py` `dispatch` · `cli.py`). `tests/test_goldenreq.py` `test_pack_grade_bump_via_accept` holds the wrong answer, and its comment on stubs that raise names stubs that are gone
- [x] archetype's Cypher writes `MERGE (m:Archetype …)` once per archetype met, all in one statement, and a graph store refuses the second, `m` being declared (`archetype/emit.py` `cypher`), with a test of an odyssey that meets two
- [x] the reports queue is read, added to and written back with no lock and in place: two programs filing 40 reports each left 40 of 80, one of them ended by a traceback on a half-written file; and an id is the count of rows, so two can share one (`ccmarket/reports.py` `file_report`). `marketplace.py`'s `publish` writes a registry the same way. Both through the writer the record of made agents has from 0.8.2
- [x] `packages/personapack/evidence/siddhi-test/build_siddhi.py`, the receipt of the Bodhisattva persona, ends in a `TypeError` before it builds anything: its `Execute` move gives its cue as a bare string, which `corcc.Move` refuses
- [x] `scripts/plugin_proof.py`'s grade takes an APE capability's uv line only at `>=0.2.1`, where every such line reads `>=0.3.0`: a session that ran one fails the check; the bound read from `check_versions.py`'s `LOWER`, with a test of an APE capability
- [x] `site/index.html` sells Steward, a project of its own, as a part of this one; tells a visitor to `cat` down a tree, which loads nothing; states 185 tests; and promises the right result on the first try from the toy corpus's 0.42 → 1.00, where real text gave 0.410 → 0.413 (§11)

## P22 — What the late reviews of the first releases found (v0.8.3, `DESIGN.md` §11 · §16 · §18 · §19 · §21)

What the reviews run after the merges of 0.1.57 to 0.3.4 found, each read again on the code as it stood. Six were answered
already and are closed with what answers them (#2112 · #2115 · #2217 · #2227 · #2547 · #2774); four still held (#2072 ·
#2326 · #2398 · #2466):

- [x] a seated agent's session loads no tool server but its seat's, on every seat (`DESIGN.md` §20; CompiloApe's FL9)
- [x] a seated agent's session is given the tools the slot names and runs no hook, and a folder that brings settings, tool
  servers or a plugin of its own is seated only when they are admitted (`DESIGN.md` §20)
- [x] the launcher answers a protocol version only when the real server speaks it, from a stored list of those: it compared dates as text, so `0.1` or a date between two versions was handed back, which a client must disconnect on; its tools stated as the real server states them (`listChanged`), where it wrote its own
- [x] the upload driver reads only a 404 as a new name: a timeout or a 429 on a project's page made a package PyPI holds wait for the next day's quota; and `--whole` names a version PyPI does not hold while the index is silent
- [x] GlyphSteer's facet and a query holding a NUL are text to the index: `--facet '"'` and `NOT` ended in a traceback
- [x] what the reader of 0.8.3 found, mended in it: an `initialize` that is not whole passed on to the real server, whose refusal it gets; a version's page with no answer, and a dropped connection, stopping one package and not the upload; half a character in a facet or a query; a module that exits as it is imported named; an index naming an archive among its children exempting none of them
- [x] `whereimport` names every package it is asked about, `NOT IMPORTABLE` and why for one an install lacks, and fails the session: it stopped at the first and lost the session's summary
- [x] the capability skills' uv lines are written at the tree's own release, never at that of whichever `chaincompiler` is installed

## P21 — What the late reviews found (v0.8.2, `DESIGN.md` §3 · §4 · §5 · §6 · §7 · §8 · §11 · §14 · §15 · §16 · §20 · §21)

What the reviews run after the merges of 0.4.0 to 0.6.1 found, each read again on the code as it stood, and each mend held
by a test that fails without it, beside tests that hold what was right already (issues #2996 · #2977 · #2972 · #2926 ·
#2925 · #2887 · #2782 · #2889). Two findings asked for no change: the proof's session is started without
`--strict-mcp-config` because that switch would shut the plugin's own server out, and the base package's seat keeps other
servers out by its environment and its setting sources (`../paia-base-kit/plugin/tools/clean_seat.py`); and 0.4.2's
changelog states the seven tests that release added, where its pull request's text said five:

- [x] `gba hba` and `cog new` refuse a name in one line, and so does every command given a folder that holds no agent; a make refused or failed leaves nothing where nothing stood, a COG's half a folder among them
- [x] one name is one node: a construct under a name constructed before is refused, its chains named or not, and what an agent holds is read from its tree, so an agent made again in its folder takes the names it had; `x = 1 ⇒ |B|` is refused, not read as a chain that lost its first term; a seat of a name another node has is refused before anything is written
- [x] a step marked `🔁` is a loop whatever its range names, so the terminal step is never reached before a whole round
- [x] `done check` answers a check it cannot read and leaves the file as it stands; a file the agent deleted is written again with its task; `done set` ends its own options at the check's first word
- [x] the record of made agents is written whole and by one writer at a time (forty at once left two rows on it), loses nothing it held, and says when each agent was made, so one made again in a run is in the call's report
- [x] the launcher passes on a request to end sent to it alone, with no terminal, and it and the call say when a record could not take what the agent made; `agent record` refuses a file that is not there or cannot be read
- [x] every receipt of the persona pack followed from an install: the evidence in the wheel, `prove` behind `proven-in-forge`
- [x] the plugin proof refuses a session whose plugin or dependency is not installed or is switched off, naming which
- [x] the navigator leaves off only a tree's coordinate, and walks a tree with coordinates from its root's name
- [x] the marketplace: an exchange of trees that carry coordinates valid, a republished entry's `repo` moved with its path, a trust floor that is none refused in a line; a stamped instance refused a parent no marketplace would admit it under
- [x] the gate refuses every malformed chain of the README's own kind: a doubled arrow passed both gates and a dropped one the strict gate, since a rule names one expected thing and a longer or a literal rule put the others aside; a chain is held to its examples' shape, terms and the arrows between them, a skill chain through the same gate, and adopting a second rule never switches a first one off (found by a fresh reader of the README)
- [x] a focus that is not one word refused in one line by the gate and by every door that compiles a chain, where it ended in the parser's traceback; what the gate calls clean, the door compiles
- [x] GlyphSteer's dense regime led with a container and its skill told an agent to start one: the `dense` extra runs the model in the same Python, the server runs as a plain program, and the image stays for a machine that runs containers
- [x] a glyph persona's step kept whole: its first line alone reached the skill and the walk, and a step written `⚙️4.1[…` was no step; the first marker on a line starts a step, a step is everything up to the next, and the last ends where its block closes
- [x] a skill chain compiled whole or refused: its steps were picked out of the sequence by a search, and a word, a missing arrow or a mistyped step fell away
- [x] the dense measurement names the share its filter arm fixes by its own making; the un-ignored persona sources named by file; the 0.1.56 entry's test by its right number

## P20 — What covering the design found (v0.8.2, `DESIGN.md` §2 · §5 · §12 · §15 · §19 · §21)

What reading every file for its line in the design showed the code owes, each a change of code, so of the next version.

- [x] `examples/_all/run_all.py` runs one domain through every package of the fifteen; it runs ten (its own last line), so the README and §19 say ten
- [x] the registry's gate stricter on what a contribution may change and may hold (`design/federation.md`). The signature is a held idea (`DESIGN.md` §22): it waits on the trust layer being on PyPI
- [x] `packages/chaincompiler/src/chaincompiler/bridge.py`'s docstring says what the module does and why, naming no spec that is gone and no move that happened; so does the head comment of `.github/workflows/contribute.yml`, which says the gate is installed from the base branch where it is run from its one file
- [x] archetype: `emit` offers the `SKILL.md` form beside its others, `emit.py`'s Cypher escapes a name as its Prolog does, `packages/archetype/tests/test_archetype.py`'s assertion ending `or True` asserts what it means, and its statement language (`parser.py`) is either reached by a command and designed in §12 or taken out
- [x] `examples/wisdom_world.py` run by a check, or taken out; `site/workbench.js` holding no second pantheon beside archetype's; `scripts/build_blog.py` giving each post its own date
- [x] GlyphSteer's `serve` extra and `packages/glyphsteer/serve/requirements.txt` one list
- [x] `registry.json`'s entry for the self-interpreter at the release's version, moved with the version line
- [x] a skill step the given skills folder holds resolved without reading the user's own folders: SCCC's `_index` parses every `SKILL.md` under `~/.claude/skills` and `~/.claude/plugins` at each roll-up (2,198 of them on the machine this was measured on, over 20 seconds a roll-up while it was busy), though the given folder is read first and wins; the user's folders read only for a step it does not hold, by `22-seq-aios-reads-its-own-folder.md` (`sccc/forge.py` `_index`; `DESIGN.md` §5)
- [x] archetype's built-in archetypes well-formed by its own check: C2 refused five of its eleven and all three of its example world, reading a Self's phrase for a few words

## P19 — What the review of 0.8.0 found (v0.8.1, `DESIGN.md` §5 · §6 · §8 · §17 · §21)

The three findings the review of pull request 3015 named OWED on its last tip (`1814c4f053`), none of which blocked 0.8.0:

- [x] a persona whose moves share a name carried to APE's chain of reasoning and back with every move's own cue phrases: `as_cor` hands APE the cues keyed by move name (`ChainOfReasoning.from_moves`), so two moves of one name keep only the last one's and `from_cor` reads it back twice (`corcc/notation.py` `as_cor` · `from_cor`; `DESIGN.md` §5 says every cue phrase kept), with a test of two moves of one name failing on 0.8.0
- [x] `role_texts` gives a lord's text from the agent's manifest alone, so a tree whose `.claude/skills/` was pruned gives the same text as a whole one: it reads the lord's coordinate from the materialized tree on disk (`chainaios/gba.py` `_lord_texts`; `DESIGN.md` §8), with a test pruning a lord's skills folder failing on 0.8.0
- [x] personacc's README says what grades a rune block: APE's registry of languages, whose rune test is `parse_chain`'s pattern match over `[...]` and `|...|`, not honeyc's parser, so prose that mentions a bracketed tag and a held focus grades `chain` and melts (`packages/personacc/README.md`; `notation.py` `Block.is_chain`)

What a fresh reader of the code 0.8.0 changed found after its release, read against its design:

- [x] personacc's `lint` and `forge_bundle` say what a persona of one move does: `cor_chain` refuses it (`DESIGN.md` §5) and runs outside `lint`'s `try`, so `lint`, `uses_them`, `forge_bundle` and `package` raise `ValueError` where `lint`'s docstring promises a list of issues and `forge_bundle`'s says it never raises on a lint failure (`personacc/forge.py` `lint` · `forge_bundle`), the docstrings rewritten to the refusal, with a test of each door
- [x] the refusal of a persona of one move tested at every door `DESIGN.md` §5 names — `package`, `prime`, `prime_text` and personacc's skill — not at `cor_chain` and `prime_text` alone (`corcc/tests/test_corcc_on_ape.py`)
- [x] `chainaios/tests/test_slot.py`'s comment on the call timeout says why the timeout is that long, without the count of runs it carries (a measurement is a board's)
- [x] `scripts/tests/test_gba_role_texts.py`'s planted role named by what it is, a role written as plain text before the syntax, not by a version
- [x] the release flow's stage 7 says what `pip check` must show in an environment whose other projects carry broken requirements of their own (OM's venv: six lines, none of the fifteen or APE), and how each one is shown to be another project's: its measure before the install, beside the one after (`22-seq-chaincompiler-release.md`, after-merge stage 7)
- [x] a check a release's proof rests on runs again on the committed tip before the merge whenever the code it reads changed after it ran — CompiloApe's forge flow ran at `a95a891d1d`, and the reviews' fixes then changed eleven of the packages' files before the tip (0.8.0's `R12-PROVEN.md`): the release check names each pre-merge proof with the commit it ran on and refuses one older than a change to the code it reads (`22-seq-chaincompiler-release.md` THE PROOF · `scripts/release_check.py`)

What the board's move to ids and this release's own scoping brought:

- [x] the board written by id: `update_site.py` writes a row per phase and per version, each cell what shows its step, from `roadmap.json`'s `shown`, `version` and `versions`, refusing a phase whose status and evidence disagree
- [x] the release check's searches for a replaced reading leave a dated record under `workspace/records/` as it was recorded
- [x] the release check's tests that run the generators skipped, naming what is missing, under a `python3` that lacks this repository's packages

## P18 — The persona on APE (v0.8.0, `DESIGN.md` §6 · §7 · §8 · §21)

- [x] APE 0.3.0 required by the base's build file, `install.sh` and the APE capability skills' uv lines; the version gate refusing a build file that requires less, its planted case failing on 0.7.4
- [x] a `PersonaBundle` declared as a persona syntax (`PersonaBundleSyntax`), read back to the sections it was made from
- [x] corcc's `PersonaSpec` carried to APE's `ChainOfReasoning` and back, every cue phrase kept, gaining a decision, the held move when none is given
- [x] personacc's language registry APE's: `LANG_GATES` is APE's `LANGUAGES`, `register_lang_gate` registers through `register_language` and refuses a name registered already, every block graded and gated through it
- [x] every syntax ChainCompiler declares naming its language and carrying its legend in a section of its own
- [x] corcc's skill and prime, personacc's skill and role block, the GBA builder's bandit, seated, lord and given roles, the persona AIOS `CLAUDE.md`, the HBA's role and seats, the COG's role and the glyph persona's body each rendered through its syntax, before and after compared from one input
- [x] a persona seated at a GBA's root kept in its manifest as the persona's data and rendered at every rebuild; the two committed GBAs moved to it
- [x] every agent made from those texts made again: the GBAs under `personas/` re-applied, CompiloApe by its forge flow (its forge reading the role as 0.8.0 writes it, CompiloApe 0.3.1)
- [x] 0.8.0 released whole by `22-seq-chaincompiler-release`

## P17 — What the review of the SDK sprint found (v0.7.4, `DESIGN.md` §7 · §10 · §15 · §17 · §21)

- [x] the release check's import roots read a build file's `packages` given as a list of package folders (the flat layout), with a test that plants that shape and fails on 0.7.3
- [x] a federation's child registry admitted only when it names its parent; a child naming none refused (`ccmarket/federation.py`)
- [x] the record of made AIOSes, when written, leaves out every row whose folder no longer holds a manifest (`chainaios/record.py`)
- [x] the dev copy of SkillTree's skill (`cc-skills/src/skilltree/SKILL.md`) points at nothing outside ChainCompiler's folder
- [x] the state the design's fenced passages hold written as rows of this backlog (below, § The design's fenced state), each fence left until everything its passage describes is built
- [x] 0.7.4 released whole by `22-seq-chaincompiler-release`

## The design's fenced state — each fenced passage of `DESIGN.md`, as rows

What each passage of `DESIGN.md` that held state said, as rows, each read against the code when it was written. Every
passage is now rewritten to state the design alone, and its fence is gone.

- [x] §0, what it ends as — a plugin: `.claude-plugin/`, the skills under `skills/`, the navigator in `.mcp.json`; its program the fifteen packages under `packages/` at one version, run from PyPI through uv by a plugin install and installed editable by `./install.sh` in a clone; the repository and the packages published on every release
- [x] §0, how to read the design — the passage names `ASPIRATIONAL:` and `⚠ OWED:` marks as the design's way of saying what is built; the design carries no such mark outside this passage, and what is built or owed is this backlog's and the board's: the passage is rewritten without the marks
- [x] §2, the import contract — `.importlinter` holds the sixteen root packages under one layered contract, `si > personapack > personacc · chainaios > sccc > corcc > accc > glyphsteer · archetype > chaincompiler > dietc > honeyc · ccmarket · goldenreq > prompt_engineering > rulecatcher`, and `lint-imports` keeps it; the edges are as the passage gives them, read from each `src/`: `sccc` imports `accc` and `corcc` inside functions only, `personapack` imports `personacc` and `corcc`, `archetype` imports the base inside functions only, `ccmarket` imports SkillTree, `si` imports SkillTree, `ccmarket` and its server library at its top and the agent tier, the chain tier and the base inside functions, `goldenreq` imports `rulecatcher` inside one function alone, and `skillchain` imports nothing of the repository's; the stack's §4 draws the edges from `check_versions.py`'s walk of each `src/`
- [x] §3, rulecatcher and the strict gate — no token rule pinning a focus is adopted from any corpus under `packages/accc/examples`, from a language of one chain or from the two style corpora; no chain is refused by the language forged from it, and a held-out line of two of the five corpora is refused by a strict language of several chains; a merged snapshot leaves each rule at its latest decision, an undated decision read as the oldest and an undated snapshot imported twice recorded once; rulecatcher has no dependencies, its own command line and README
- [x] §5, a step resolves to its package — SCCC reads a skills folder as its packages alone, leaving out every `SKILL.md` under a folder holding a `skilltree.json`, and a folder that is itself a tree's root gives its nodes
- [x] §6, personacc — `lint`, `uses_them`, `package` and `seat`, every CoR of a bundle seated by `make_gba` as a branch of its own
- [x] §6, personapack — `PACK` holds ten entries: three `seed`, five `proven-in-forge` (Aegis, SdnaSynth, OfferAegis, FrameBudgetGuardian, ParamitaReader), two `tested-with-receipt` (Bodhisattva, SamayaReviewer); `proven-in-forge` is checked by the package's own test, `packages/personapack/tests/test_personapack.py`, which seats every entry through `make_gba`; the evidence for the two is in `packages/personapack/evidence/` (`siddhi-test/`, `geom-test/`)
- [x] §8, the agent shapes — all four stages built: the GBA (`gba.py`), the COG (`cog.py`), the HBA (`hba.py`) and the lattice (`make_cog(seats=)`)
- [x] §8, stage 1, the GBA — `make_gba`, `construct_into`, `search`, `_apply_tree` keeping the folders in place, `seats=`, `default_rule_blocks` and `check_gba` as the passage states them — `check_gba` finding every body the manifest names present, the materialized tree of the manifest's shape and validating, every `SKILL.md` a node or the `bandit-chain-system` copy, every frontmatter parsing and every node equal to what its source materializes to, and exiting non-zero when any fails
- [x] §8, the worked agents — `personas/chainforge` and `personas/systemic-archive-narrator` with their `personas/.<name>.src/`, and `examples/nutrition` with `DIETC-AIOS-REBUILD.md`
- [x] §9, goldenreq — the queue, the verdicts file and the four kinds' effects, rulecatcher imported only by `rule-adopt`
- [x] §10, the tree law in this repository — the dev skills are one tree, `cc-skills/tree/`, eight skills under one root, and `.claude/skills/` holds the entry `cc-dev` alone; `si_search` and `chaincompiler gba search` send SkillTree's search the query's words alone, lowercased
- [x] §11, glyphsteer — roadmap P8, research, its own design in `packages/glyphsteer/README.md`, `implementation_plan.md` and `packages/glyphsteer/.claude/rules/`; the one longest-first matcher behind every reader of a code or a text, the stripping, the HoneyC bridge's order, the merge on a clash, the grammar's `lint`, and a search query with no word finding nothing
- [x] §11, the dense regime measured — `packages/glyphsteer/experiments/dense_retrieval_lift.py` through `eval.retrieval_lift_dense`, its result in `experiments/results/dense_retrieval_lift.json`: on 13,054 Amazon Fine Food reviews of 232 products (926 queries, `paraphrase-multilingual-MiniLM-L12-v2`), MRR 0.410 with no glyph, 0.416 with the facet in words, 0.413 with the glyph on both sides, 0.411 at best under `reshape w=1`, 0.068 at `reshape w=8`, and 0.608 ranking only the documents annotated with the facet
- [x] §12, the archetype compiler — `packages/archetype/ARCHETYPE-COMPILER.md` and `ARCHETYPE-MUSIC-CORRESPONDENCE-MAP.md` are in the package's folder
- [x] §16, the plugin's payload — `skills/` holds the eight capability skills, `bandit-chain-system`, `glyphsteer`, `glyphsteer-dense`, `report-missed-skill`, the two style chain systems with their parts and trees and `bigdog`; `plugin.json` names `paia-base-kit` as a dependency and the icon `assets/icon.png`, rendered from `assets/icon.svg`; `marketplace.json` lists `paia-base-kit` beside the plugin; the plugin's version is the release version in both manifests; `bigdog`'s export carries no time
- [x] §18, what publishes and what stays home — the steward package is `not-unified/steward`; the internal design, the public repository's history from before its rewrite and the sweep branches' history, as git bundles, are in `not-unified/chaincompiler-internal`; the two bug sweeps' fixes landed in honeyc, dietc, glyphsteer and corcc, each with a regression test, as v0.1.64; the public repository's pull requests #1 and #2 are closed, each with a comment naming the merge (`6aaa4e81b1`) and the publish (`ae9bf20697`) that carry its work, its other branches deleted, and it holds `main` alone
- [x] §18, the distribution names — the passage names four packages published under another name, `skillchain` among them and `market` not; the build files publish four under a name other than their folder's, `accc` as `chaincompiler-accc`, `archetype` as `chaincompiler-archetype`, `si` as `chaincompiler-si` and `market` as `chaincompiler-market`, and the folder `skillchain-compiler` under its own name, its import `skillchain`: the passage is rewritten to them
- [x] §18, how the fifteen install and what PyPI holds — `install.sh` installs the fifteen editable with `--no-deps` and their outside dependencies from PyPI, after removing what `scripts/superseded_installs.py` names (its test `scripts/tests/test_superseded_installs.py`); `rulecatcher` is this project's on PyPI; PyPI holds fourteen at v0.3.0, short of `framework`, all fifteen at v0.3.1 with `skill2framework`, and all fifteen at each release since, `chaincompiler-market` in place of `skill2framework` from v0.4.0; all fifteen at 0.7.3
- [x] §18, the version line's bounds — the passage gives `agent-skilltree`'s lower bound as `>=1.0.0`; `install.sh` and every build file that declares it give `>=1.1.0`: the passage is rewritten to the bound the build files hold
- [x] §18, APE's bound — two passages give `agent-prompt-engineering`'s lower bound as `0.2.1`, the one on how the fifteen install (`install.sh` installing it at ≥ 0.2.1) and the version line's (the lower bound `install.sh` states); `install.sh`, the base's build file and the version gate give `>=0.3.0`, the first APE holding the persona template (§4 states it): both passages are rewritten to that bound
- [x] §18, the rest of the version line — every build file gives `readme = "README.md"` and `license = "MIT"` under a `setuptools>=77` build requirement, and every package folder holds the repository's `LICENSE`; `set_version.py` writes the line and `check_versions.py` refuses each break of it, each refusal planted in `scripts/tests/test_check_versions.py`; the line started at v0.3.0, above the plugin's 0.2.4
- [x] §18, publishing to PyPI — the fifteen are `chaincompiler-pkg-*` units of the manifest, each `pypi` set, no public repository and `auto_publish` off; uploaded after each merge by `upload_release.py` through `publish_package.sh` in dependency order within PyPI's quota of four new projects in 86,400 s (`q=4;w=86400` in its `RateLimit-Policy` header, `429 Too many new projects created` past it, a refused try counting for nothing), `--whole` read before the install from PyPI, and the wheel proof before the merge; PyPI refused the name `framework` with a `400 Bad Request` though its build passed `twine check` (v0.3.0 short of it, v0.3.1 carrying `skill2framework`); a failed upload reported by twine's and the script's error lines; the simple index's cache life its `cache-control` max-age, 600 s, its two forms cached apart (`Vary: Accept`); v0.3.3's measured lag — each version's JSON and the HTML pages naming the upload within 72 s, pip finding no 0.3.3 about five minutes after `chaincompiler-si`'s upload — is the goal `chaincompiler-distribution-whole`'s C26 proof
- [x] §19, the checks — the wheel proof, the install from PyPI and the plugin proof run on every release; `.github/workflows/checks.yml` runs on every push to `main` and every pull request, installing a clean clone with `./install.sh` on Python 3.11 and the newest and running `pytest packages`, both `examples/_all` scripts, `pytest examples/nutrition` and `lint-imports`; the nutrition example finds its fixtures from its own file; a test reaches the package under test through the install, never a path into a clone's `src/`; every action the three workflows use is at a release that runs on Node 24 (`checkout@v7`, `setup-python@v7`, `configure-pages@v6`, `upload-pages-artifact@v5`, `deploy-pages@v5`); every check passes with no failure, SWI-Prolog on the path, at the counts the README's `## Status` states (542 at 0.8.1)

## P16 — A manifest changed in place is seen (v0.7.3, `DESIGN.md` §8 · §17 · §21)

- [x] the measure's stamp holds every manifest the walk reads — `chain.json`, `skilltree.json`, `gba.json`, `aios.json` — so a check after one is edited in place judges it as it is; the choice points an AIOS read from its starting skillchain's `chain.json` are read again with each new walk, while those given or kept stay
- [x] the release check's search for a descent written with `cat` reads every package's import roots as its build file declares them, `skillchain-compiler`'s `skillchain.py` among them
- [x] (v0.7.3) 0.7.3 released whole by `22-seq-chaincompiler-release`

## P15 — An AIOS measured once (v0.7.2, `DESIGN.md` §8 · §16 · §21)

- [x] an AIOS's own skills, its kinds and every name it gives read from one walk of its folder, kept with the AIOS until `refresh` and taken again by a check that finds the folder changed, each `SKILL.md` read at most once by the AIOS's own readers and a name looked up by its folder's name before its file
- [x] the AIOS detector's chain check reads the AIOS's own folder, never its first skill folder, and the folders the walk holds, never walking the AIOS again
- [x] a node of a tree an AIOS holds, which carries `.claude`, is read with its tree and never given the AIOS kind's row or its requirements: a GBA made by `gba new` checks with no finding at a node of its tree
- [x] no walk of an AIOS, of its choice points, of a skill step in its skills folder or of a GBA's check enters another checkout below it, a folder holding its own `.git` (the owner's ruling, `DESIGN.md` §8); an AIOS rooted in a checkout reads its own folder
- [x] the plugin proof reads the seat's listing through the base package's `read_listing`, so a listing it could not read is refused as unread and is a failed check of `install`; with an older copy `install` claims no read
- [x] the README names the agent slot, the two places and choice points, that `adopt` writes only `aios.json`, and CompiloApe, its roadmap through P15; the release flow has a fresh reader read the README whole against `DESIGN.md` before the merge
- [x] (v0.7.2) 0.7.2 released whole by `22-seq-chaincompiler-release`

## P14 — An AIOS reads its own folder (v0.7.1, `DESIGN.md` §8 · §18 · §21)

- [x] `Aios`'s reading — its skills, its kinds, the chains the AIOS detector finds it holding — stops at a folder inside it that carries a devdir, another AIOS read on its own, save one inside a tree it holds (under its `skilltree.json` or `gba.json`); measured on v0.7.0: `base/onionmorph` adopted held 69 findings, 63 of them its 21 nested AIOSes'
- [x] every finding `Aios.check()` returns carries its `why`
- [x] `install.sh` removes an editable install of a checkout's `packages/<folder>` the checkout no longer builds (`scripts/superseded_installs.py`): `accc`, `archetype`, `si`, `skillchain` and `framework` were shadowing the release in this machine's environments
- [x] the release flow's after-merge stage 7: this machine's environments that run ChainCompiler from the canonical home installed again (our CompiloApe instance, the copy in use's `.venv`), each importing the release
- [x] the public documents name the host AIOS's design gate and law as the host AIOS's; `corcc`'s comment on the persona's description says what `write_skill` does
- [x] (v0.7.1) 0.7.1 released whole by `22-seq-chaincompiler-release`

## P13 — The design covers the code (`DESIGN.md` READ ORDER, the host AIOS's design law)

- [x] every code file named in `DESIGN.md` or a page of `design/` it reaches, with why it exists and what it connects to: ten files pages, `design/files-*.md`, each linked from the section that owns its topic
- [x] every fenced passage of `DESIGN.md` rewritten to state the design, §18's list of the packages published under another name and its two lower bounds as the build files have them
- [x] the written files beside the design absorbed and deleted: `FEDERATION.md` into `design/federation.md`, `REBUILD-SPEC.md` into §2 (why the layers are these), `DIETC-AIOS-REBUILD.md` into §8 (the worked example), `ROADMAP.md` into `roadmap.json`, `design/ids.md` and §21, which already held it; `README.md` is the public face (§17)

## P12 — The SDK (v0.7.0, `DESIGN.md` §21)

- [x] `chainaios.aios`: `Aios.make`, `Aios.adopt` (writing only `aios.json`; with `write=False`, nothing), `Aios.load`, `Aios.check`; `make_gba` the case that owns its folder (§8, THE GENERAL AIOS)
- [x] a workspace and a dev space in `aios.json`: exploit run in the workspace, explore written only in the dev space; a GBA the case of one folder
- [x] the choice step `[choice:<node>]` in SCCC's sequence grammar and roll-up, its options' grades read from `kb/` and written per option (§5 · §8)
- [x] the record and `agent seat` taking any AIOS with a manifest (§7 · §20)
- [x] every reader and writer of a `SKILL.md` through `skilltree.Skill`; every build file on `agent-skilltree>=1.1.0` (§10 · §18)
- [x] `ccmarket validate-registry` and `ccmarket promote`; `contribute.yml` and the scripts calling them (§15)
- [x] the dev skills' tree built through chainaios's door (§17)
- [x] `plugin_proof.py` on the base skill package's `clean_seat.py` and `plugin_check.py` (paia-base-kit 0.2.1 for a session's seat), keeping only its own checks and grade, its structure check on the published bytes against `workspace/releases/plugin-versions.json` (§16)
- [x] the proof: an existing project folder adopted and checked, every file outside `aios.json` the same bytes before and after
- [x] the detectors' `_target` takes only a folder as a skill's holder: a `.gitkeep` in `.claude/skills/` was read as a skill folder, so a GBA with an empty skills folder was found holding a skill it lacked (found at the baseline, fixed with its test)
- [x] `slot.find_binding` never reads the home folder's `.claude/` as a project's binding: a host folder under the home found the user's own `.claude/` first and seated the agent there (found at the baseline, three seat tests failing; fixed with its test)
- [x] the plugin names `paia-base-kit` by a version range, `{"name": "paia-base-kit", "version": ">=0.2.0"}`, installed from the tag `paia-base-kit--v0.2.0` scalable-publishing's absorber makes, and the marketplace lists the base package as a `url` source at its HTTPS address, since Claude Code reads a `github` source's tags over SSH (§16 · §18)
- [x] (v0.7.0) 0.7.0 released whole by `22-seq-chaincompiler-release`: its version line, its release check, the wheel proof, the publish, the fifteen on PyPI, the install from PyPI, the plugin proof on the base package's seat, and CompiloApe's forge flow (§18 · §21)

## P11 — Replication, and the design's layer law  `✓`

- [x] (v0.4.0) Make the stamped instance carry ChainCompiler itself — the library, the build tool, the agent's binding, its launcher and its call — find its tree from where its folder sits, fail with an error when it cannot, and register with its parent (`DESIGN.md` §0 · §14).
- [x] (v0.4.0) Split the self-interpreter: its building half (`si_interpret`, `si_tree_to_mcp`, `scaffold_repo`) the maker agent's own tool, loaded in its sessions and in no host's; its moving half (`si_walk`, `si_reachable`, `si_read_skill`, `si_search`) the navigator at the user's own agent (`DESIGN.md` §14 · §16).
- [x] (v0.4.0) The navigator's record of every AIOS a person has made.
- [x] (v0.4.0) The agent slot: the binding, the launcher, the call and the install wizard general for any agent `make_gba` makes, CompiloApe its default filling (`DESIGN.md` §20).
- [x] (v0.4.0) Every maker opens the base skill package's understanding first, then ChainCompiler's own context, then makes (`DESIGN.md` §0).
- [x] (v0.6.0) The plugin installs the base skill package as a dependency: `plugin.json` names `paia-base-kit`, and the plugin's own marketplace file lists it at its public repository, since Claude Code looks a dependency up in the marketplace the plugin came from (`DESIGN.md` §16).
- [x] (v0.4.0) Move `packages/skill2framework`, `chains/skill2framework.chain` and `skills/skill2framework/` to SkillTome, and remove every mention of a tome or a volume from this folder (`DESIGN.md` §13).

## P6 — Skill OS  `✓`

- [x] `report-missed-skill` + reports store (`skilltree.reports`, CLI, shipped skill, installed live)
- [x] Coordinate addressing (`assign_coords`, `materialize(coords=True)`, coord-named symlinks)
- [x] (v0.5.0) **Analytics** — the plugin's hook (`hooks/hooks.json`, PostToolUse on the Skill tool) logs each skill opened into `skill-usage.jsonl`; `ccmarket usage` counts it and lists a folder's skills never used (`DESIGN.md` §15 · §16)
- [x] (v0.5.0) **Frontend** — `ccmarket dashboard` writes one static page: the tree in its order with each skill's uses, the usage table, the skills never used and the open reports, each with the command that marks or closes it; the plugin's `/skill-dashboard` command runs it (`DESIGN.md` §15)
- [x] (v0.5.0) **Improve loop** — the plugin's `skill-improver` agent works the open report queue (`ccmarket reports`): it makes or fixes one skill per report, checks it, and closes the report; `/improve-skills` hands it the queue (`DESIGN.md` §16)
- [x] **Discover ⇄ cohere ⇄ emit** (`skilltree.cohere`) — the filesystem→tree inverse of `materialize` + the decoherence gate. `discover` reads the live `.claude` dirs back into a tree; `cohere` reports drift (bare_forest/stale_breadcrumb/coord_drift/stray/missing); `emit` re-coheres in place (and `--root-forest` relocates flat leaves into a nested tree). CLI exits non-zero on drift → cron-notifiable. The operational form of rule 01. (`test_cohere.py`, 4 metaformal)
- [x] **Auto-load mechanism VERIFIED + skilltree fixed to it** (rule `02-the-autoload-mechanism`) — proved against the live runtime: Read-into-a-project-dir injects its `CLAUDE.md`+rules+skills (one layer; descendants don't load; the trigger is the Read TOOL, not `cat`). Fixes: **(1)** breadcrumbs say `Read` not `cat` (emitter + all parsers: materialize/cohere/forest/exchange/validate/si); **(2)** `emit` lossless + journaled + **symlink-aware** (de-symlink → copy resolved content + journal; `unemit` = exact byte-identical undo); **(3)** descent-trigger pinned (nested `SKILL.md` fires on Read). Dogfooded on the real 8-skill dev forest (4 real + 4 symlinks) → only the root remains, COHERENT, round-trip identical. Caught a real symlink bug the sandboxes missed. (`test_cohere.py` now 8 metaformal)
- [x] **Decoherence cron (capability)** — `write_notifications`/`watch` + CLI `skilltree notify|watch` rewrite a self-managed top-level rule `00-system-notifications` (`~/.claude/rules`): nominal ⇄ 🔴/🟡 + "To fix → run the `skilltree` skill". Read-only on the tree; leaks the verdict into every session. Home-installable `skilltree` skill = the fix target. (`test_notifications.py`, 4 metaformal)
- [x] (v0.6.0) **The dev skills are one tree** — `cc-skills/tree/`, eight skills under one root, built by `scripts/build_dev_skills.py` from `cc-skills/src/` and four shipped skills; `.claude/skills/` holds the one entry that names its root (`DESIGN.md` §10 · §17).
- [x] (v0.5.0) **Organize, full** — the metadata gate, `ccmarket check-metadata`: frontmatter that parses, a valid name equal to its folder's, a bounded description, and a stated domain or subdomain that is its tree's own (`DESIGN.md` §15). Name compression is taken off the list by the author's ruling: it had no definition.
- [x] **Search arm** — `skilltree.search` (SQLite FTS5/BM25 + **coordinate-scoped subtree** filtering) + `si_search` MCP tool + `skilltree search` CLI
- [x] **Search: internal-node summaries** — `compose_summary`: every branch gets a *deterministic, template-composed* subtree summary (coord + children + reachable descendants) baked into its body, so branches are retrievable by descendant terms. RAPTOR's win, no LLM. (Optional later: LLM-written abstractive summaries when the template isn't rich enough.)
- [x] (v0.6.0) **MCTS over the tree** is a held idea and no task: `DESIGN.md` §22 states it and what reopens it.

> **Research (2026-06-16, 3 scouts):** hybrid BM25+dense = standard (RRF, Cormack 2009; BEIR 2104.08663 — BM25 strong baseline). Tree-RAG helps via summaries (RAPTOR 2401.18059), coord/prefix scoping is a legit sublinear *filter* (Retreever 2502.07971; probabilistic label trees 2009.11218). Agent memory: "Hermes memory" = Nous Hermes agent (flat MEMORY.md + **SQLite FTS5** — we're a superset); category established (Voyager, H-MEM 2507.22925, MemGPT 2310.08560). **Differentiated bit = the human-meaningful coordinate as address + provenance + retrieval-scope.** Verdict: FTS5+coord-scope now ✓; vectors/MCTS later by evidence.

## P7 — Plugin  `✓`

- [x] `.claude-plugin/plugin.json` + `.claude-plugin/marketplace.json` manifests
- [x] Bundle the capability skills (`skills/`) + the SI MCP (`.mcp.json`)
- [x] Ship `report-missed-skill` (the root skill tree default)
- [x] (v0.5.0) Include slash `commands/` + `agents/` in the plugin — `/improve-skills`, `/skill-dashboard` and the `skill-improver` agent, with the usage hook (`DESIGN.md` §16)
- [x] (v0.6.0) An icon for the plugin's listing — `assets/icon.png`, rendered from `assets/icon.svg` and named in `plugin.json`.
- [x] `skills/report-missed-skill` is a real file again (v0.1.57) — both entries had dangled since SkillTree left `packages/`; the dev surface's `.claude/skills/report-missed-skill` is a copy of it (v0.3.3), which `check_versions.py` holds byte for byte

## P10 — Distribution  `✓`

- [x] One-command install / distribute — `claude plugin marketplace add sancovp/chaincompiler` then `claude plugin install chaincompiler@chaincompiler`, install-verified in a clean Claude Code by the plugin proof at v0.3.2 (DESIGN §16)
- [x] **One version line** (v0.3.0) — the release version in `plugin.json`, `marketplace.json`, every package's `pyproject.toml` and `__version__`, `.mcp.json` and every uv line, the line starting at v0.3.0 (DESIGN §18).
- [x] **`scripts/set_version.py` and `scripts/check_versions.py`** (v0.3.0, planted refusals in `scripts/tests/test_check_versions.py`) — write the release version into every package's `version` and every `__version__` a package defines, both plugin manifests, `.mcp.json`'s pin and every shipped skill's uv line, with every dependency among the fifteen pinned `==`; refuse a tree where any of them differs from the newest changelog entry, or a shipped skill's uv line is missing or misses a distribution its imports come from (DESIGN §16 · §18).
- [x] **The GBA ships `bandit-chain-system` as package data** (v0.3.0) — `chainaios/data/bandit-chain-system/SKILL.md`, read through `importlib.resources`; a GBA made from a wheel install carries it (DESIGN §8).
- [x] **The plugin install brings the Python packages** — `.mcp.json` launches the self-interpreter from `chaincompiler-si==<release>`, and every shipped skill names its uv line (v0.3.0); the plugin proof at v0.3.2 shows a clean Claude Code running both from PyPI (DESIGN §16).
- [x] **The plugin's server answers Claude Code inside its thirty seconds** (v0.3.2) — v0.3.1's plugin proof found the
  self-interpreter, launched straight through `uvx`, answering 75.5 s after its start on an empty uv cache, so a new
  user's first session had no server; `server/launch.py` (standard library only) answers `initialize` and `tools/list`
  at once from `server/tools.json` (written by `scripts/build_server_tools.py` from the real server), starts `si-server`
  behind it and passes every message through; measured on an empty cache it answers in 0.4–2.6 s, 12.3 s where uv
  must also download a Python; `check_versions.py` refuses the old launch, and the grader reads a server still
  connecting at the start (`pending`) by what the session then did (DESIGN §16).
- [x] **The self-interpreter states the release as its version** (v0.3.6) — with none of its own it answered
  `initialize` with its `fastmcp`'s version, so `fastmcp` 4.1.8, released during v0.3.5's uploads, changed the answer
  the plugin stores for it and failed v0.3.5's install from PyPI on that one test; `set_version.py` writes the stored
  version and `check_versions.py` refuses one other than the release (DESIGN §16).
- [x] **The nutrition test finds its fixtures from its own file** (v0.3.0) — it read them beside dietc's installed module, a folder only an editable install has (DESIGN §19).
- [x] **Every build file declares what its source imports** (v0.3.0) — `chainaios` declares `agent-skilltree` and the extra `legend` (glyphsteer); `chaincompiler` the extra `persona` (glyphsteer); `glyphsteer`'s `grammar` extra brings `chaincompiler`; `check_versions.py` refuses an undeclared import (DESIGN §18).
- [x] **rulecatcher's suite tests the installed package** (v0.3.0) — its `tests/conftest.py`, which put the clone's `src/` first on `sys.path`, is gone (DESIGN §19).
- [x] **The wheel proof** (v0.3.0, a stage of the release flow) — before a merge, the fifteen built and checked by `publish_package.sh --dry-run` from the publish dry run's clone, installed non-editable, and §19's checks green against them (DESIGN §18 · §19).
- [x] **Publish the fifteen packages to PyPI under their names, each a manifest unit** (v0.3.1, the author's ruling) —
  PyPI holds all fifteen at v0.3.1, each a `chaincompiler-pkg-<folder>` unit of scalable-publishing's manifest (its
  `DESIGN.md` §4), uploaded by `scripts/upload_release.py` through `publish_package.sh`, `rulecatcher` among them;
  v0.3.0 holds fourteen, short of `framework` (the task below · DESIGN §18).
- [x] **The chapter rung is `skill2framework`** (v0.3.1, the author's ruling) — PyPI does not allow the name
  `framework` (its upload answers `400 Bad Request`), so v0.3.0 holds fourteen of the fifteen and the plugin's four
  chapter-rung skills name a distribution no index holds; the package's folder, distribution and import are
  `skill2framework`, every reference with them — `install.sh`, `scripts/plugin_proof.py`, the upload and version-gate
  tests, the package's tests, the chain and its four skills (their imports, their operations and their uv lines, the
  rollup recompiled), both READMEs, the release flow, the stack, the orientation skill, the publishing manifest's unit
  and PromptWorld's deploy; v0.3.1's upload publishes it (the item above · DESIGN §13 · §18).
- [x] **Each package's page on PyPI** (v0.3.1) — every build file declares its folder's `README.md` as `readme` and the
  repository's MIT license as `license = "MIT"`, under `setuptools>=77`, and every package folder carries the
  repository's `LICENSE`, which its wheel ships; the eight packages that had no README get one, and the seven that had
  one say how to install from PyPI; `check_versions.py` refuses a build file without either and a folder without the
  `LICENSE` (DESIGN §0 · §18).
- [x] **The plugin proof** — passing from v0.3.2, the first release whose server answers Claude Code inside its thirty seconds — `scripts/plugin_proof.py`: the signed-out install from the marketplace, then a headless session with the cached copy as its only addition that connects the self-interpreter, calls one of its tools and runs a capability skill's Python through its uv line; graded from the transcript and files, with negative controls (DESIGN §16).
- [x] **The plugin proof records the seconds from the session's start to the server's answer** (v0.3.3) — `run` writes the start beside the transcript, the init event carrying no timestamp; the grade names which start it used; on v0.3.2's cold seat, graded again, at least 39.8 s from its first timestamped event (DESIGN §16; the goal `chaincompiler-distribution-whole`'s C13 proof holds the grade).
- [x] **Stage 1 reads PyPI's state from each version's JSON and the simple index** (v0.3.3) — `upload_release.py --whole` reads whether PyPI holds a release from each version's JSON and waits for the simple index, never the project's JSON, which v0.3.2's read, 28 s after the last upload, found naming the old version for six of fifteen; its tests stand up a PyPI whose project JSON trails (DESIGN §18 · scalable-publishing `DESIGN.md` §4).
- [x] **Stage 1 waits until no cache can still serve pip or uv a copy from before the upload** (v0.3.4) — v0.3.3's first install from PyPI found no `chaincompiler-si==0.3.3` about five minutes after its upload while `--whole` had read it listed: PyPI caches the simple index for up to 600 s, its HTML page and the JSON form pip and uv ask for apart; `--whole` reads both forms and waits until every package was uploaded longer ago than the index's max-age, read from the version's JSON; its tests stand up both, each shown failing on v0.3.3's reader (DESIGN §18 · scalable-publishing `DESIGN.md` §4; the goal `chaincompiler-distribution-whole`'s C26 proof).
- [x] **The release check** (v0.3.3) — `scripts/release_check.py` runs a release's generated-file diffs, frontmatter sweep, replaced-sentence and configurable greps, publish dry run and tee probe in one command before its PR, each finding named; its tests plant each kind (DESIGN §17).
- [x] **The absorber is the one publisher, and every release is tagged** (v0.3.5) — the source home's `publish-on-main.yml`
  and `publish-subdir.yml` are deleted; the absorber mirrors the folder after each merge from its job file on the OM
  daemon's calendar and tags the publish commit `v<version>`; the unit is `release_per_publish`, so a merge into the
  folder that is not a release publishes nothing and fails the absorber's run (DESIGN §18).
- [x] **Listed in the `sancrev-marketplace` catalog** (v0.3.5) — the unit's `marketplace` block, rendered beside
  doc-mirror, promptworld and skilltree.
- [x] **Every working copy of a shipped skill is a file of its own** (v0.3.3) — `.claude/skills/report-missed-skill` was a link to the shipped skill's folder, which `check_versions.py`'s walks never entered; it is a copy, and the gate refuses a copy reached through a linked folder (DESIGN §16).

## P8 — GlyphSteer (research)  `✓`

- [x] (v0.6.0) Dense Q4 on a real corpus — MRR 0.410 with no glyph, 0.413 with it, 0.608 for a filter on the annotation (13,054 real reviews): the glyph barely moves a dense ranking, and the annotation used as a filter does the steering (`DESIGN.md` §11). The short paper is a held idea (`DESIGN.md` §22).

## P4 — Marketplace  `✓`

- [x] (v0.4.0) Add the five kinds to the registry — an AIOS, a skillchain, a chain of reasoning, an attention chain, a syntax — beside the kinds it takes (`DESIGN.md` §15).
- [x] (v0.4.0) Write ChainCompiler's detector for SkillTree — an AIOS, a skillchain, a chain of reasoning, an attention chain, a syntax: how each is recognized in a folder, its row and its check; an AIOS is the one kind OM already detects (a folder that carries a devdir), to which this detector adds ChainCompiler's requirements, a chain of reasoning, attention chains and a skillchain (`DESIGN.md` §10); it needs SkillTree 0.5.0. Read OM's explorer first, which already shows AIOSes it finds (`../onionmorph/explorer/src/components/Aios*.tsx`, and the onion and morph system).
- [x] (v0.4.0) Bring the marketplace's code here from SkillTree, into a package of its own (`registry.py`, `federation.py`, `marketplace.py`), with the two faults found in it fixed as it lands: one registry, not a second local list beside it; the parent checked by name.
- [x] (v0.4.0) An instance publishes what it makes to its own marketplace by itself.

## P5 — Federation  `✓`  (aspirational tail)

## Cross-cutting / loose ends

- [x] (v0.5.1) The sibling mint — a minted agent is an agent of its own beside its minter, one route to it in the minter's tree (`DESIGN.md` §8)
- [x] (v0.5.1) The grant — minting only for an agent an accepted `mint-grant` request names; goldenreq's fifth kind and its `file` command (`DESIGN.md` §8 · §9)
- [x] (v0.5.1) Done as a check — `chaincompiler done set|show|check`, run by the agent slot's call (`DESIGN.md` §8 · §20)
- [x] (v0.5.1) A seat that asks for the build tool — `chaincompiler agent seat --build-tool` (`DESIGN.md` §14 · §20)
- [x] (v0.5.1) `gba search` prints the file the Read tool opens; `gba check` names an edited body; the usage hook's folder from the session's transcript; the public checks on `main` and pull requests, so a release is tagged
- [x] (v0.5.0) Bump GitHub Actions to Node 24 — every action the three workflows use is at a release that runs on it (`DESIGN.md` §19)
- [x] LICENSE (MIT)
- [x] **Two style ACs minted through the accc door** (2026-08-12) — `adam-curtis-narration-style` + `explain-something-fractally` (`skills/`), forged from example corpora in `packages/accc/examples/*.ac`, exemplars gated clean. Found + fixed en route: `install.sh` omitted `glyphsteer` from its editable-package list (and `numpy`, its dep) — `roll_up_algebra`'s persona AIOS silently fell to the no-legend fallback and `test_persona_aios_has_kb_and_glyphsteer_instructions` failed on a fresh install.
- [x] **The two styles re-forged as FULL rolled-up chain systems** (2026-08-12, superseding the thin single-chain ACs above in place — the author's correction: topic-label foci do not reproduce a cognition; the foci must be the OPERATIONS the style performs). Each is now `roll_up_algebra` output, `closed=True`: 2 operation-grade ACs + a bespoke `PersonaSpec` CoR (the melt-gauge with the style's cue phrases) + the SC rollup at `skills/<domain>/` + a persona AIOS under `personas/` (new top-level dir, `persona_root=`). Suites 36/36 across accc/corcc/sccc/chainaios.
- [x] **The `*CC` default descriptions emitted unparseable frontmatter** (2026-08-12) — APE's `write_skill` does not YAML-escape descriptions, and all three defaults (`accc.package` "…(how to think): attend…", `corcc.package` "…(ends in a decision): …", `sccc.package` "Skillchain: …") contained `": "` → `mapping values are not allowed here`. Fixed repo-side (colon → em-dash in the three defaults) + regression test `test_default_description_yields_parseable_frontmatter`.
- [x] (v0.6.0) **`write_skill` frontmatter is YAML-escaped** — fixed in `agent-prompt-engineering` 0.2.1, which writes a description as a YAML scalar, quoted and escaped where plain text would not parse back; every build file and `install.sh` require that release (`DESIGN.md` §4).
- [x] **Two already-shipped skills carried the `": "` frontmatter break** (found by the 2026-08-12 GAN review's 20-file sweep, fixed same day) — `skills/forge-skillchain/SKILL.md` + `.claude/skills/skilltree/SKILL.md` both failed `yaml.safe_load`; colon → em-dash. (Claude Code's loader tolerated them — strict YAML consumers would not.)
- [x] (v0.5.0) **A strict language pins its words** — measured on every corpus under `packages/accc/examples`: rulecatcher adopts no token rule that pins a focus on them, so `gate_language` refuses, for a strict language, every word its examples do not hold; `roll_up_algebra` and `construct_language` take `strict=` (`DESIGN.md` §3 · §4). What it closed:
- [x] (v0.5.0) **AC vocabulary gating has no measured teeth on real corpora** (2026-08-12) — `strict=True` did NOT reject off-style same-shape probes forged from the v0.1.48 style corpora (single-atom: 6 rules, probe CLEAN; mixed 3-chain: 30 rules, probe CLEAN). Whether `next_token` pins ever adopt on small/varied corpora needs a rulecatcher/APE `learn` semantics read (min-support/confidence thresholds) before any AC gate is claimed to enforce style. Related: `roll_up_algebra` cannot even pass `strict=` down to `accc.forge` (bandit.py:190 hardcodes the default) — API gap.
- [x] **The Adam-Curtis narrator maximized as a GBA AIOS** (2026-08-12, after the author's ChatGPT-comparison challenge) — `personas/systemic-archive-narrator/`: the `Systemic-Archive-Narrator` persona (7-move melt-gauge — FragmentIntake → ActorIncentiveMap → CausalGraph → FeedbackDetect → EpistemicAudit → NarrateInRegister → |RevisableModel|) seated over a live coordinate-addressed tree of SIX chain systems — the top style system (investigation + arc + register ACs) plus five `construct_into` sidechains EACH with its own persona seat (Source-Critic · Incentive-Mapper · Causal-Cartographer · Loop-Finder · Anti-Magic-Auditor). All six `closed=True`; 17 skills indexed; scoped search routes correctly. This is the SDNA-profile depth done through the doors instead of as a blob.
- [x] **CHAINFORGE — the diagram-construction cognition as a GBA AIOS** (2026-08-12, second of the SDNA-depth builds) — `personas/chainforge/`: the `Chainforge` persona (8-move melt-gauge — RequirementParse → EntityExtraction → RelationTyping → BoundaryLayering → FlowTopology → GraphValidation → Render → |LegibilityAudit|, cues carrying the axioms — never begin by drawing, an arrow is not generic association, topology before styling, feedback as a visible loop) over SEVEN closed systems: the top (master `diagram-compilation` AC + the `never-begin-by-drawing` prime-heuristic AC) plus six `construct_into` sidechains each with its own seat (Node-Typer · Edge-Typer · Boundary-Keeper · Topology-Selector · Graph-Auditor · Legibility-Auditor). 18 skills indexed; seat-routing proven on four probes.
- [x] **⭐ THE FOREST-OF-LORDS DEBT IS CLOSED — rule 01's named upstream change, built + gated** (2026-08-12). Rule `01-everything-is-a-tree.md` carried it: *"`roll_up_algebra` emits a single-lord tree… the construct must be able to emit **lordable sub-domains** (each a branch with its own `CLAUDE.md` + subtree). This is the upstream change that makes the recursion structural, not cosmetic."* Built in `gba.py`: `_node_dict` persists a `_lord` (name · blurb · moves) in the manifest for any sub-domain a caller SEATED a bespoke persona on; `_write_lords` re-emits that branch's own `CLAUDE.md` after every materialize (which rmtree's the root, so a hand-written one could never survive). **The warrant is respected** — a sub-domain that took the default bandit gets NO lord (rule 01: grow lords on warrant, never one-per-leaf); the gate caught the over-eager first version. **PROVEN by live descent, not asserted:** reading into `personas/chainforge/graph-validation-cor/` seats the agent AS the Graph-Auditor (its `CLAUDE.md` + its scoped `0.7` skill inject). 13 lords now stand across the two GBAs. Test: `test_a_constructed_seat_is_a_LORD_you_can_descend_into` (37/37).
- [x] **Rule 01's debt list is current** (v0.1.57) — the closed single-lord debt is gone from it; the debt it kept open, this repository's flat `.claude/skills/`, closed in v0.6.0.
- [x] (v0.5.0, closed by SkillTree 1.0, which writes them as quoted YAML; APE's `write_skill` stays open above) **SkillTree writes frontmatter descriptions unquoted** (upstream) — a description containing `": "` makes unparseable frontmatter. Since v0.1.57 every description ChainCompiler generates is colon-free (the capability generator, the roll-up's tree descriptions, bigdog) and all 113 `SKILL.md` in this repo parse; the quoting itself belongs in SkillTree and APE.
- [x] **The version line is one again** (ruled 2026-10-23): one source home, published to `sancovp/chaincompiler` with a version and a changelog entry per release; the first publish from the source home waits only on the folder's universal scan (no person's name, no machine path).
- [x] **`DESIGN.md` written** (v0.1.57) — the one design, a section per part; every known defect in it is marked ⚠ OWED and listed below. The code's `DESIGN.md §…` and `META-APE spec §…` citations now point at its sections.
- [x] **The examples run again** (v0.1.57) — `examples/_all` (16/16), `bandit_self` (7/7) and `examples/nutrition` (2/2) had broken when the agent tier moved to `chainaios` and `gba.json` went portable; `si` walks a portable tree to its leaves (new depth-two test).
- [x] (v0.5.0, `.github/workflows/checks.yml`) **CI runs the checks** — the public repo's workflows ran no tests; run `pytest packages`, the examples and `lint-imports` on every push (DESIGN §19).
- [x] (v0.6.0) **personapack's evidence is checkable from a release** — `packages/personapack/evidence/` holds what stands behind the two tested personas, the package's own test what stands behind the forge grade, and ParamitaReader carries the forge grade, since no record of its tested run was kept (`DESIGN.md` §6).
- [x] (v0.5.0) **Lift the archetype spec into the repo** — `packages/archetype/ARCHETYPE-COMPILER.md` and its correspondence map hold the compiler's own theory; what their source says of systems built above ChainCompiler stays with those systems (DESIGN §12).
- [x] (v0.5.0) **Widen the import contract** to the packages beside the tiers — every package is under it, lazy imports included (DESIGN §2).
- [x] (v0.5.0) **Break the lazy import cycle** between `chaincompiler.persona` and `glyphsteer.grammar` — the persona front end is `chainaios.persona` (DESIGN §2 · §7).
- [x] (v0.5.0) **A persona's `⚙️` workflow is walked** — `chainaios.persona.Workflow` and `chaincompiler persona-step` (DESIGN §7).
- [x] (v0.5.0) **Every CoR of a persona bundle is seated** — `personacc.seat` returns the further ones as `seats`, and `make_gba(seats=)` seats each as a branch (DESIGN §6 · §8).
- [x] (v0.5.0) **goldenreq's `rule-adopt` and `template-promote` effects** (DESIGN §9).
- [x] (v0.5.0) **The record names an agent by its domain** (DESIGN §7).
- [x] (v0.5.0) **SkillTree 1.0 is required** by every package that uses it (DESIGN §10 · §18).
- [x] **Generated agents agree with the design** (v0.1.57) — every GBA and HBA rule now files a goldenization request instead of promoting its own chains, and every generated instruction descends by Read, not `cat`; the two committed personas regenerated from the fixed generator.
- [x] **A GBA never rebuilds over a missing body** (v0.1.57) — `construct_into` and `_apply_tree` refuse instead of writing stubs; the two personas' root sources are tracked (they had been ignored as `dist/`), and both rebuild byte for byte from a clean checkout.
- [x] **The plugin version moves with its payload** (v0.1.57 → plugin 0.2.2), and its description lists what it ships.
- [x] **The GBA's default rule blocks are public** (v0.1.62) — `chainaios.default_rule_blocks(domain)`, so an agent
  that adds a rule block of its own (CompiloApe's user binding) extends the four instead of losing them; the HBA and
  the nutrition example use it (DESIGN §8).
- [x] **`chaincompiler gba check`** (v0.1.62) — `check_gba` reads `closed` again on disk after the fact: bodies
  present, the materialized tree the manifest's and valid, no `SKILL.md` outside the tree, every frontmatter parsing;
  non-zero exit on any failure (DESIGN §7 · §8).
- [x] (v0.5.0) **`gba check` compares each materialized body with its source** — it listed a skill outside the tree, but a body
  edited by hand inside the tree still passes (DESIGN §8).
- [x] **A compiled skillchain no longer carries its compile date** (v0.1.62) — two compiles of one sequence on two days
  gave two files; now the same sequence gives the same bytes, and the five committed rollups are compiled again
  without it.
- [x] (v0.5.0) **Keep a GBA's root folder in place across a rebuild** — `_apply_tree` let `materialize` delete the root and
  write a new one, so a shell standing in the folder loses its working directory (found by a live model running
  `gba construct .` then `gba search .` in one command line) (DESIGN §8).
- [x] **Port the public repository's two bug sweeps** (v0.1.64) — the fourteen defects its branches `fix/bug-sweep`
  (pull request #1) and `fix/confirmed-bug-sweep` (#2) found in honeyc, dietc, glyphsteer and corcc are fixed here at
  every door the same input reaches — `honeyc norm` for the `mediates` crash, and `si_search` and
  `chaincompiler gba search` for a query with no word — each with a regression test that fails without its fix; where
  the two sweeps fixed one defect two ways, the fix the design states is kept (DESIGN §3 · §11 · §18). Every committed
  CoR the chain compilers wrote is compiled again through its generator — ChainCompiler's own, CompiloApe's tower and
  agent-rts's WoomEngineer system.
- [x] (v0.5.0) **bigdog's build writes its build time into the rule scope it exports** — `skills/bigdog/build.py` exported
  rulecatcher's scope with each decision's `created_at`, so two builds of the same inputs differ in those stamps alone;
  the export should carry none, as the compiled skillchain carries no compile date since v0.1.62 (DESIGN §16).
- [x] **No distribution takes another project's PyPI name** (v0.1.64, the author's ruling) — `accc`, `archetype` and
  `si` publish as `chaincompiler-accc`, `chaincompiler-archetype` and `chaincompiler-si`, `skillchain` as
  `skillchain-compiler`, and every build file names them so; import names unchanged (DESIGN §18).
- [x] **Every personapack persona seats** (v0.3.1) — corcc's `cor_template` took each move's first cue phrase, so the two
  personas recovered without theirs (SamayaReviewer, ParamitaReader) raised `IndexError` in `corcc.package` and
  `make_gba(**personapack.seat(name))` crashed for both; a move with no cue is cued by its own name, personacc's
  catch-all fallback around the crash is gone, and every pack entry seats into a closed GBA in personapack's suite
  (DESIGN §5 · §6).
- [x] (v0.5.0) **SCCC resolves a step to the package, never to the organizing tree's node copy** — its index took every
  `SKILL.md` under the skills folder, so after a re-mint into a folder holding the roll-up's tree a step can resolve to
  `<domain>-tree/…/<step>/SKILL.md` and the rollup describes it by that node's placeholder ("attend (woom)" for
  agent-rts's WoomEngineer steps 4 and 5); pin it with a test that mints twice into one folder (DESIGN §5).
- [x] (v0.5.0: a merge leaves each rule at its latest decision's status) **A merged snapshot import makes a rule's status and history agree** — `import_scope_snapshot` without
  `replace_scope_state` upserts each rule through `upsert_candidate_rule`, which keeps the stored status on a conflict
  (right for a rule learned again), and then imports the snapshot's decisions; so a rule adopted in the snapshot and
  pending in the target stays pending under a history that says it was adopted. State which status a merge keeps for a
  rule both scopes hold, apply it, and pin it with a test that merges a snapshot whose rule was decided (DESIGN §3).
- [x] (v0.5.0, closed by SkillTree 1.0, measured: `"`, `NOT` and `?"!` each search without raising) **SkillTree's search raises on a query with no word in it, or an operator word** (upstream) — `skilltree.search`
  hands a query's words to FTS5 unquoted (`'"'` → `unterminated string`, `NOT` → `syntax error near "NOT"`).
  ChainCompiler's doors to it, `si_search` and `chaincompiler gba search`, send it the query's words alone, lowercased;
  SkillTree's own `skilltree search` still raises — quote each word there (DESIGN §10).
- [x] **One reading of the notation's markers** (v0.1.64) — honeyc's README table gives every marker the grammar
  defines its reading, an example and the triples it gives, `-rel->` and `<rel-` as two spellings of `rel(A, B)`;
  `tests/test_readme_notation.py` checks each row against the code and each grammar marker against the table, and the
  README's core example against what it prints; the readable lens writes back the spelling it read; `check`'s rewrite
  keeps the chain's connectors; dietc's rune writes its cap watch as a relation the grammar reads (DESIGN §3).
- [x] **Glyph matching takes the longest glyph first** (v0.1.64) — glyphsteer's one matcher, `Vocabulary._matches`,
  reads left to right and takes at each place the longest glyph that starts there, never two that overlap; parsing,
  stripping, the hide check, `to_honeyc` and the grammar's order check all read through it, so a vocabulary holding
  `⚠` and `⚠️` parses, strips and hide-checks each whole; glyphsteer's README, `implementation_plan.md` and rules
  state it (DESIGN §11).
- [x] **Fold what the author keeps out of the public repository** (v0.1.64) — the steward package is its own project
  (`not-unified/steward`), and the internal design, the public repository's history from before its rewrite (a
  verified bundle) and the two files of that history held in no other form are in `not-unified/chaincompiler-internal`;
  the standalone folder that held the design and the package is deleted, every file confirmed folded byte for byte
  (DESIGN §18).
- [x] **Close the public repository's branches once their work is in the source home** (v0.1.65) — the two bug
  sweeps' pull requests #1 and #2 closed, each with a comment naming v0.1.64's merge and its publish, and the branches
  `fix/bug-sweep`, `fix/confirmed-bug-sweep` and `backup/pre-scrub-20260617-124016` deleted, all three histories kept
  as bundles in `not-unified/chaincompiler-internal` first; the public repository holds `main` alone (DESIGN §18).

- [x] **The persona on APE** — version 0.8.0 (`DESIGN.md` §21, its line; §6, where the persona stands): every persona
  text ChainCompiler writes rendered through APE 0.3.0's persona template, each a syntax ChainCompiler declares, naming
  its language and carrying its legend; `PersonaBundle` a persona syntax; corcc's `PersonaSpec` APE's chain-of-reasoning
  type; personacc's language registry moved down onto APE's; every agent made from those texts made again

## Gate — set-valued / closed-class vocabulary check  `✓` (found by a metaformal self-test, fixed 2026-06-17)

- [x] **Found:** the gate couldn't reject foreign tokens at *branch points*. rulecatcher learns
  single-expected continuation rules thresholded at `min_confidence`; a position with two legitimate
  continuations (after `⇒` comes `[` *or* `|`) never reaches confidence → ungoverned → a foreign token
  there (`[ac:x] ⇒ ❌NOPE❌ ⇒ |Z|`) passed. (conf-lowering caught it but false-positived valid chains.)
- [x] **Fixed (opt-in):** `chaincompiler.bridge.gate(..., strict=True)` + `foreign_tokens(...)` — derive
  the allowed closed-class vocab (SYMBOL/OPERATOR/DELIM/SEPARATOR/KEYWORD) from the learned artifacts;
  any closed-class token outside it → `syntax_break` (open-class IDENTIFIER/NUMBER always allowed).
  Default behavior + the 43 rulecatcher tests untouched. **Observed GREEN:** strict gate REJECTS
  `❌NOPE❌` (2), ADMITS the valid chain (0). Frozen: `test_strict_gate.py` (3) + the `metaformal-self-test`
  gate anecdote.
- [x] (v0.5.0) The constructors and GBA `construct` forge strict by default — measured: no chain is refused by the
  language made from it; the library doors `accc.forge` and `chaincompiler.forge` stay shape-only unless asked, since
  a strict language of several chains refuses its author's next chain when it brings a new word (DESIGN §3 · §7).

## Recursion — dietc rebuilt as a chaincompiler-built AIOS  `✓` (2026-06-18)

- [x] **`examples/nutrition`** — dietc (11 hand-coded Python modules, **0 skills**) re-expressed as a
  `nutrition` GBA/AIOS *built by* chaincompiler (`build.py`): `make_gba` + 3 AC atoms (gap/cap/safety)
  + `nutrition-recommend` CoR + `compile-day` pipeline flow-skill (calls the dietc Python tools) +
  a `90-safety` rule (NOT medical advice). Split = the law (math/IO stay Python tools; how-to-think
  → AC/CoR; pipeline → walked flow). Verified by a metaformal self-test (`test_nutrition_aios.py`):
  real build (closed, 0 viol, coord-addressed) + a real day compiled through the tools (PotatoDay →
  1680 kcal gap; safety fired). Reveals the **AIOS template** chaincompiler applies to itself. Plan:
  `DIETC-AIOS-REBUILD.md`. Anecdote frozen in the `metaformal-self-test` skill.
- [x] (v0.5.0) `dietc/cli.py` says the nutrition agent is the front end and these are its tools (the Python tool
  layer is untouched + still tested).

## Done (shipped)

P0 Foundation · P1 Project Surface (live site) · P2 Exchange · P3 Self-Hosting & SI ·
P5 Federation · the public repo + CI + Pages · coordinate addressing · the
`report-missed-skill` keystone.

## P9 — The chapter rung (`skill2framework`, the chain and its package), built here and SkillTome's since v0.4.0  (2026-07-10)

A chapter, a volume and a tome are SkillTome's (`DESIGN.md` §13); the rung left this folder in v0.4.0, and what follows is the record of what was built here.

- [x] **`packages/skill2framework`** — the deterministic glue: `JourneyCore`+`render_blog1` (fill,
  never hand-write), `assemble_chapter`, `package_plugin`, `fold_into_tome` (delegates to
  `skilltree.tome.fold`, `agent-skilltree>=0.3.0`). 5 tests.
- [x] **`skills/skill2framework/*`** — the 6 stage prompt-skills (DIY port of the proven
  doc-mirror set): narrative-blog, deepdive-blog, assemble-chapter, framework-skill
  (emits the `{aios}-volume`), package-plugin, fold-into-tome.
- [x] **`chains/skill2framework.chain`** + the compiled rollup skill (skill steps + CoR bridges).
- [x] Deterministic spine E2E: blog → chapter → plugin → fold → `skilltree validate` green.
- [x] First REAL chapter through the full chain: dogfood on the **skilltree** unit,
  2026-07-10 — all 6 stages ran (agent LLM stages + the deterministic ops), scratch-only;
  blog1 grounded (authored hook, IS-only), plugin `dead_refs == []`, scratch-tome
  `skilltree validate` green. Surfaced + fixed: the chapter links block now uses
  `## Chapter links` (blog1 already carries `## Links` when the core has URLs).

## Moved out — not ChainCompiler's

These were listed here and are about something else, so they left this backlog for the list of the project each is
about:

- the live watch on a user's own skills folder, turning a user's own flat library into one tree, and rebuilding an old
  test tree in that library — the user's own skills library, not this project;
- an embedding layer and an anchor scheme for search inside a tree — SkillTree's search;
- a hosted marketplace endpoint, discovery across users and a reputation tier — the network that encloses this
  marketplace.
