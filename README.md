<div align="center">

# ChainCompiler

### A compiler-compiler for cognition.

*Define a notation. Gate it so the model never malforms it. Compile it into a universally-loadable skill. Compose those skills. Organize them into a navigable tree. Code validates every step.*

<br/>

**[★ GitHub](https://github.com/sancovp/chaincompiler)** · **[Live site](https://sancovp.github.io/chaincompiler/)** · **[🌼 The Hive Log](https://sancovp.github.io/chaincompiler/blog.html)** · **[Design](DESIGN.md)**

<br/>

![tests](https://img.shields.io/badge/tests-1727%20passing-16a34a) ![python](https://img.shields.io/badge/python-3.11%2B-3b6fd4) ![license](https://img.shields.io/badge/license-MIT-3b6fd4) ![type](https://img.shields.io/badge/one%20type-skill%20dir-16a34a) ![status](https://img.shields.io/badge/content%20judged-never-9a9a96)

<br/>

<img src="assets/architecture.svg" alt="ChainCompiler architecture" width="820"/>

</div>

---

**Three words are enough to begin: `how`, `make`, `check`.** Ask `how` what can be made, and how: a way to think, a way to decide, a persona, an agent, a new kind of thing. Write what it asks for, and `make` says what is wrong or
writes it, as a skill or a folder Claude Code loads. `check` looks at what lies in a folder. An agent uses the same three.

```bash
uv tool install chainaios --with personacc --with chaincompiler-archetype
chaincompiler how
```

What each says, with a whole example: [How anything here is made](#how-anything-here-is-made-how-make-check).

---

## Why

LLMs learn **in-context** — give the model a notation and it thinks in that notation. The hard part was never running one notation; it was *minting, checking, composing, and organizing* them reliably. ChainCompiler is the machine for that. The point isn't any single notation — it's the factory that produces them, with a linter at every seam so the model can't drift out of its own syntax.

> **It is all syntax, by design.** Nothing here judges whether a chain's *content* is good. The compilers make **well-formed, composable, organized** artifacts. Correctness of thought is not their job — and that boundary is load-bearing. A gate checks form at two strengths: a language forged *shape-only* admits any chain in the right shape, whatever its words; a language forged *strict* also refuses every word its examples do not hold. The constructors (`construct_language`, `roll_up_algebra`, and so every agent built on them) forge strict, and forge each language from its chain alone, so a name minted again with another chain gets the new chain's language; `accc.forge` and `chaincompiler.forge` stay shape-only unless asked.

---

## What it is for: it replicates itself

ChainCompiler is built to specialize itself and put out an instance of itself — its library, its navigator and its
agent, with a registry of what that instance holds — which another person fills with their own syntaxes, chains and
agents and runs as their own, without changing what makes it ChainCompiler. A fork is the same instance with another
filling. The stamper (`si-stamp`, in Python `si.scaffold_repo`) puts such an instance out from a skill
tree: a folder of its own holding the tree, a `requirements.txt` pinning `chaincompiler-si` at the release, a
`.mcp.json` registering the navigator through uv, a launcher, `serve_mcp.py`, that finds the instance's tree from where
the folder sits and names what is missing when the tree is gone, and a registry of its own, joined under a parent's when one is
named. It stands on the base skill
package for Claude Code and on SkillTree, adds to the native skill system without replacing it, and holds nothing of
what is built on it. How far that is built is the roadmap's P11.

Beside its compilers stand a **maker agent**, CompiloApe, which makes things with ChainCompiler, and a **navigator** at your own
agent (`si-server`), which the plugin registers, moving among every AIOS you have made. A layer knows itself and what is beneath it, never what is above:
ChainCompiler knows the base skill package and SkillTree, and nothing built on ChainCompiler. So the chapter rung — a
tome's chapters and volumes, the package `skill2framework` and its stage skills — is SkillTome's, the layer above, and
this folder holds none of it.

---

## The one idea: a closed algebra over one type

Everything reduces to a single type — the **skill dir** (`<name>/SKILL.md`), the unit any agent auto-loads. Every operation produces or consumes only that type, so composition **closes and recurses**:

```
*CC            constructs   →  skill dir       (lift a notation into the type)
skillchain     composes     →  skill dir       (a skillchain OF skillchains)
SkillTree      organizes    →  skill dirs      (a navigable tree of them)
```

The `*CC`s are *constructors*, `skillchain` is the *composition operator*, `SkillTree` is the *arrangement*, and validators do the job the substrate refuses to.

---

## The loop — every `*CC` runs this

<div align="center">
<img src="assets/loop.svg" alt="learn then gate then compile then package loop" width="760"/>
</div>

**Forge** a language from example chains, **gate** a candidate against it (clean, or each violation with what the
language has in its place),
**package** the compiled body as `<name>/SKILL.md`, and **prime** a model with a block that teaches it the grammar and
shows one compiled example, so it writes in shape and the gate catches drift. Write a focus as one word of
letters A to Z, digits and `_`, no digit first: `[RootCause]`. A space, a hyphen or an accent in one, `[Root Cause]`, is
refused, naming it. How a chain is laid out is free: its spaces, a line
break beside an arrow, a ` # comment` after it. An empty or a comment line ends a chain. The
examples are what a gate holds a chain to, so gate each against a language of the others before you rely on them; `accc
forge <name> <file>` names a line of a file that is no chain.

---

## Roadmap

<div align="center">
<img src="assets/roadmap.svg" alt="ChainCompiler roadmap" width="900"/>
</div>

**P0 Foundation** `✓` · **P1 Project Surface** `✓` · **P2 Exchange** `✓` · **P3 Self-Hosting & SI** `✓` · **P4 Marketplace** `✓` · **P5 Federation** `✓` ([how it works](design/federation.md)) · **P6 Skill OS** `✓` · **P7 Plugin** `✓` · **P8 GlyphSteer** `✓` · **P9 The chapter rung (SkillTome's)** `✓` · **P10 Distribution** `✓` · **P11 Replication** `✓` · **P12 The SDK** `✓` · **P13 The design covers the code** `✓` · **P14 An AIOS reads its own folder** `✓` · **P15 An AIOS measured once** `✓` · **P16 A manifest changed in place is seen** `✓` · **P17 What the review of the SDK sprint found** `✓` · **P18 The persona on APE** `✓` · **P19 What the review of 0.8.0 found** `✓` · **P20 What covering the design found** `✓` · **P21 What the late reviews found** `✓` · **P22 What the late reviews of the first releases found** `✓` · **P23 What reading the code against the design found** `✓` · **P24 The persona checked against its spec** `○` · **P25 Every agent shape an AIOS of one class** `○` · **P26 The plugin runs the packages it carries** `✓`

What each phase holds is live on the **[site](site/)**, and what each version brings is `DESIGN.md` §21; concrete tasks in **[BACKLOG.md](BACKLOG.md)**. The image and the site's roadmap are *generated* from [`roadmap.json`](roadmap.json) by [`scripts/update_site.py`](scripts/update_site.py) — edit the data, run the script, and both follow; the site's archetypes come from the archetype compiler's own by `scripts/build_pantheon.py`, and its development log is built by `scripts/build_blog.py`.

---

## The stack, layer by layer

<details>
<summary><b>🐝 rulecatcher</b> — the linter / gate <i>(the engine's left half)</i></summary>

<br/>

Learns candidate rules for a notation from examples (`catch`); a person adopts the ones that hold (`adopt`); then it
lints text against the adopted rules (`lint`) with a two-axis verdict:

- **`orthogonal`** — a known token in the wrong slot → *steerable* (rotate it).
- **`syntax_break`** — a token foreign to the language → *fatal*.

The gate that keeps a model writing valid chains stands on it. A rule says that one thing always follows another, and no more: that two things may follow an arrow, or that a chain ends on its held term, is no rule, so `lint` alone passes `[A] ⇒ ⇒ |C|`. ChainCompiler's own gate (`accc.gate`, below) also holds a chain to the shape its examples show; gate chains with that, and use `rulecatcher` for a notation of your own. A scope holding no adopted rule passes every text, so a notation gates only once its rules are adopted. *(Vendored at [`packages/rulecatcher`](packages/rulecatcher) — zero deps.)*

```bash
rulecatcher catch  examples.txt --scope mydsl
rulecatcher review --scope mydsl
rulecatcher adopt  <id> <id> --actor <who>
rulecatcher lint   newtext.txt --scope mydsl
```

- `rulecatcher review --scope mydsl`: the candidate rules it learned, each with its id
- `rulecatcher adopt <id> <id> --actor <who>`: lint judges only the rules a person adopted
- `rulecatcher lint newtext.txt --scope mydsl`: non-zero on a violation → CI-gateable
</details>

<details>
<summary><b>🍯 honeyc</b> — the compiler <i>(the engine's right half)</i></summary>

<br/>

Parses the **Dense Rune-Chain** glyph notation (`🌸‍💧 → 🍯 → 🍹`; every marker's reading, with an example and the triples it gives, is the `Core notation` table of [`packages/honeyc/README.md`](packages/honeyc/README.md)) into an AST, then renders it through lenses: triples, Prolog, Cypher, prose. `dietc` (a modular-nutrition compiler) rides on top — proof that honeyc hosts arbitrary domain compilers.

```bash
honeyc norm   packages/honeyc/examples/mbr.rune
honeyc render packages/honeyc/examples/mbr.rune --as prose
```
</details>

<details>
<summary><b>⛓️ ChainCompiler</b> — the substrate + umbrella <i>(this package)</i></summary>

<br/>

Wires the linter + compiler into the `learn → gate → compile` loop — **forge** a language from examples, **gate** a chain against it, **package** it as a `SKILL.md`, and **prime**: render the block that teaches a model the language's grammar, to put in its context; ACCC ships three seed languages, `generic`, `debug` and `research`. Beside the tiers, **`personacc`** compiles a whole persona (description blocks, attention chains and the chains of reasoning that use them) into one skill or an agent's seats, and **`personapack`** holds ten ready personas, each graded `seed`, `proven-in-forge` or `tested-with-receipt` by the evidence its folder ships. Every persona text ChainCompiler writes — corcc's chain-of-reasoning skill and prime, personacc's skill and role block, and the role an agent's `CLAUDE.md` carries — is a persona syntax declared on APE's persona template and rendered through it, never text of its own, so it carries APE's mode instruction and the legend of the language it is written in, each in a section of its own, it reads back to the sections it was made from, and a block drifting out of its language melts through APE's gate; APE 0.3.0, the first release holding that template, is the floor every package that imports APE requires. Imports point down, and that is a rule, not a habit: `.importlinter` holds every package under one layered contract, lazy imports included, and `lint-imports` keeps it — the base imports nothing from beside the tiers, so each tier is made from the one below it. The agent tier above the chain compilers, **`chainaios`**, is the SDK every maker calls: the general AIOS (`chainaios.aios` — make, adopt, load and check any folder that is an AIOS; adopting a folder writes only its `aios.json` inside it and records the folder in the record of made agents, and `adopt(write=False)` writes nothing), its two places (a workspace where its main skillchain runs and a dev space where its program changes: a worktree of the AIOS's repository, made by whoever develops it, never the folder in use; exploit is a run in the workspace, explore a change in the dev space that reaches the workspace only as a version, and a GBA is the case where both are one folder) and its choice points (a step of the main skillchain, written `[choice:<node>]`, that picks among the children of a node of its tree by the grades kept for each), the agent slot (`chaincompiler agent seat` and `agent call`, which seat and call any AIOS that carries a manifest), the top-door `construct_language()`, the roll-up into closed chain systems and the agent shapes (GBA · COG · HBA), and it installs the `chaincompiler` command. A GBA's identity is its manifest's profile: `make_gba(..., role_block=, rule_blocks=)` sets its role and its rules, and a custom `rule_blocks=` replaces the four default blocks (the loop, the law, the reward record, self-expansion), so `default_rule_blocks(domain)` returns them for you to extend — `{**default_rule_blocks(domain), "<your own>.md": …}`. Every maker opens the base skill package's `understand-something` first, then ChainCompiler's own context, and makes the thing with ChainCompiler's system, so what it makes is a native skill folder; and `chainaios.detectors` registers ChainCompiler's kinds with SkillTree, so installing ChainCompiler teaches SkillTree an AIOS, a skillchain, a chain of reasoning, an attention chain and a syntax; `aios check` runs those detectors and whatever others are installed, so what your own project requires of its AIOSes (a design, a board, a map) is checked only by a detector of your own plugged into SkillTree. ChainCompiler's own maker agent, **CompiloApe**, is made with it and fills the agent slot by default; a host calls it through a skill. The whole design is [`DESIGN.md`](DESIGN.md).

```bash
chaincompiler layers
chaincompiler demo
```

- `chaincompiler layers`: print the stack
- `chaincompiler demo`: mint a whole 'triage' cognition-language in one call
</details>

<details>
<summary><b>🎯 ACCC</b> — Attention Chains <i>(the atom)</i></summary>

<br/>

An **attention chain** is *inner* — a silent template for **how to think** about something (a scaffold for a section or your thinking). Not necessarily spoken.

```rune
[NameTheSymptom] ⇒ [ReproduceIt] ⇒ [GuessTheCause] ⇒ |LocateTheFault|
```

`forge()` mints a *new* AC language (the compiler-compiler move); `gate()` lints it; `package()` emits the skill dir.
</details>

<details>
<summary><b>🗣️ CORCC</b> — Chains of Reasoning <i>(spoken; HAS an AC)</i></summary>

<br/>

A **CoR** is a *spoken, paragraphical AC that makes a decision*. It is defined by a `PersonaSpec`: its ordered `Move`s, each with the cue phrases a reader looks for as evidence it was performed (a move with none is cued by its own name), the last move the held convergence; `EINSTEIN`, `FEYNMAN` and `BANDIT` are seed persona specs. The melt-gauge, `lint`, reads the reasoning written in the chain's notation and names where it breaks that syntax; it reads neither the spoken paragraph, the cues nor the order of the moves. Same chain, two registers: the inner AC (silent) generates it; the outer CoR is the paragraph the model says. The lint is the only check — a malformed CoR means the model drifted out of syntax ("melting").

```rune
[SayWhatFails] ⇒ [ReproduceIt] ⇒ [RuleOneCauseOut] ⇒ |NameTheCause|   # a Debugger, spoken
```
</details>

<details>
<summary><b>🧩 SCCC</b> — Skill Chains <i>(the highest composite)</i></summary>

<br/>

An **SC** chains ACs + CoRs + **regular skills** into a sequence, rolled up into one `SKILL.md`. Because everything is a skill dir, an **SC can chain another SC** — the algebra closes.

```rune
[ac:debug-attn] ⇒ [cor:thinklikeeinstein] ⇒ [skill:summarize] ⇒ |Answer|
```

Every step resolves to a skill dir on disk — the given skills folder first, then your `~/.claude/skills` and
`~/.claude/plugins` — and a chain is refused while any step is missing. A step may also be a **choice step**,
`[choice:<node>]`: it names a node of the agent's tree whose children are the proven options for that step, and the
roll-up writes it as the instruction to recall those options, read their grades and run the best fit.
</details>

<details>
<summary><b>🌳 SkillTree</b> — the organization <i>(progressive disclosure in the filesystem)</i></summary>

<br/>

See the next section — it has its own diagram and a live example.
</details>

<details>
<summary><b>🐝 GlyphSteer</b> — dual-regime retrieval steering <i>(P8 research; the flagship)</i></summary>

<br/>

**What it is.** An LLM annotates a corpus with a *compiled, controlled glyph vocabulary*. Each marker has two renderings — **lexical** (a rare ASCII tag = a maximal-IDF exact-match facet), which steers retrieval, and **dense** (an emoji carrying a direction in the embedding space), which is measured: on real text that direction is real and too weak to steer a ranking, so GlyphSteer steers by the tag (`DESIGN.md` §11) — and both are then **stripped from the returned text** (the *sidecar split*: indexed-form ≠ returned-form, a hard, tested HIDE invariant). It is HoneyC pointed at the index instead of Prolog, and the cousin of Anthropic's *Contextual Retrieval* — but with a queryable, faceted controlled vocabulary instead of free text.

```
indexed-form  = clean_text ⊕ glyph_code   → embedded / FTS5-indexed   (MATCHING)
returned-form = clean_text                 → handed to the reader      (READING)
```

**The benefit.** The exact result you want is pinned to the top — without a smarter query — and the machinery never leaks into the output. **Measured lexical lift: MRR 0.417 → 1.000** on the toy sentiment-faceted corpus.

**Demo:**

```python
from glyphsteer import SENTIMENT, Chunk, RuleAnnotator, annotate_chunk, build_index, search

ann = RuleAnnotator.keyword(SENTIMENT, {
    SENTIMENT.by_name("negative").glyph: ["failed", "broke", "terrible"],
    SENTIMENT.by_name("positive").glyph: ["great", "excellent", "succeeded"],
})
corpus = [Chunk("a", "the deployment succeeded, a great release"), Chunk("b", "the deployment failed and broke the login")]
chunks = [annotate_chunk(c, ann, SENTIMENT) for c in corpus]
con = build_index(chunks)
hits = search(con, "deployment", facet=SENTIMENT.by_name("negative").glyph)
# hits[i]["text"] is CLEAN — the glyph steered the match but never reaches the reader
```

`corpus.jsonl` holds one {"id": …, "text": …} a line; annotate marks each line whose text holds a keyword, and query reads what annotate wrote:

```bash
pip install -e packages/glyphsteer
pip install -e 'packages/glyphsteer[dense]'
glyphsteer annotate corpus.jsonl -k 😡=failed > annotated.jsonl
glyphsteer query annotated.jsonl "deployment" -f 😡
```

- `pip install -e packages/glyphsteer`: lexical regime, zero heavy deps
- `pip install -e 'packages/glyphsteer[dense]'`: the dense regime with it

**Verified finding:** FTS5's `unicode61` tokenizer **drops emoji**, so one *axis* carries two renderings — an emoji `glyph` (dense direction) + an ASCII `tag` (lexical facet). The dense regime runs an ONNX/fastembed model (no torch) in the same Python, or behind a small server another machine holds, and needs no container; Q1–Q3 are measured and the emoji-direction is real but **model-dependent** (`bge-en` collapses all emoji to one token; a byte-aware XLM-R model separates them). The fourth question — does the glyph lift retrieval in an embedding space on real text — is measured too: the glyph's direction is real and too weak to steer a ranking, and what steers is the annotation used as a filter, so GlyphSteer steers by the tag and the dense regime stays a measurement. See [`packages/glyphsteer/README.md`](packages/glyphsteer/README.md).
</details>

<details>
<summary><b>🎭 archetype</b> — archetype as a state machine, compiled <i>(the thesis, applied to the psyche)</i></summary>

<br/>

An archetype is **not a noun** but a recursive individuation circuit
`⟨Persona, Shadow, Self, Odyssey, Becoming⟩`: `Shadow = DeniedInverse(Persona)`,
`Self = Integrate(Persona, Shadow)` (a *purified* Persona that bypasses the Shadow
fails **C2**), `Becoming = TypeLift(Self)`. `compile_archetype` infers the missing
aspects from one seed, builds the **multi-journey Odyssey** (a *succession* of hero's
journeys — call-out, one automorphism-encounter per pantheon member, a **post-return**
HJ), tests **quining** (orbit-closure), validates **C1–C6**, and emits Cypher / Prolog /
JSON / readable — or the one type via `emit_skill`. *You don't list archetypes, you
compile the transformation law.*

```bash
archetype compile Hero --substrate "example world" --depth 4 --emit all
archetype demo
archetype run circle.arc --emit readable
```

- `archetype run circle.arc --emit readable`: a file of `archetype`, `chain` and `triangulate` statements

The state-machine mechanics are G0-by-definition; the music↔archetype frame is a G8
resonance; whether the Becoming-cycle **closes or only tempers** (the comma) is the
open seam. Its spec is [`packages/archetype/ARCHETYPE-COMPILER.md`](packages/archetype/ARCHETYPE-COMPILER.md), with
its correspondence map beside it ([`DESIGN.md`](DESIGN.md) §12).
</details>

<details>
<summary><b>🏆 goldenreq</b> — the acceptance gate <i>(nothing promotes itself)</i></summary>

<br/>

A gauge may detect quality; it may never certify itself. A gauge — an agent, a check — files a request onto an
append-only queue: a chain made golden (`chain-golden`), rules adopted (`rule-adopt`), a skill made a canonical
template (`template-promote`), a pack's grade raised (`pack-grade-bump`), or an agent granted the right to mint
(`mint-grant`). A handler accepts or rejects it, a rejection with its reason, and only an accept fires the effect. Adopting rules needs rulecatcher, which installs with the extra `goldenreq[rules]`; the gate itself installs with nothing. Every
verdict is kept, so the verdicts can later teach an acceptance model ([`DESIGN.md`](DESIGN.md) §9).

```bash
goldenreq file chain-golden <the note> --requester <who> --evidence <a receipt>
goldenreq list
goldenreq accept <request id> --by human:<who>
goldenreq reject <request id> --by human:<who> --reason "<why>"
goldenreq accept <request id> --by human:<who> --held seed
```

- `goldenreq list`: the handler's inbox
- `goldenreq accept <request id> --by human:<who> --held seed`: for a pack's grade, with the one it holds now
</details>

---

## SkillTree — a tree you Read your way down

Claude Code auto-loads **one layer** of `.claude/skills/` and **won't descend** into a nested `.claude` until you read into its folder. So the tree lives in **breadcrumbs**: each node's `SKILL.md` body names each child's `SKILL.md`, and Reading it (the Read tool — a shell `cat` loads nothing) injects that child's layer. Load one root, walk to the exact leaf you need — nothing else pollutes context. It's progressive disclosure implemented in the filesystem, **JSON-driven**, and **validated** (the platform never checks the breadcrumbs — so we do).

<div align="center">
<img src="assets/skilltree.svg" alt="SkillTree breadcrumb structure" width="760"/>
</div>

<details>
<summary><b>A tree on disk — an example</b></summary>

<br/>

```
my-tree/
  .claude/skills/my-tree/SKILL.md                ← root (the ONLY thing that auto-loads)
  reason/.claude/skills/reason/SKILL.md
  reason/thinklikeeinstein/.claude/skills/thinklikeeinstein/SKILL.md   ← a CoR leaf
  reason/simplify-attn/.claude/skills/simplify-attn/SKILL.md
  debug/.claude/skills/debug/SKILL.md
  debug/debug-attn/.claude/skills/debug-attn/SKILL.md                  ← an AC leaf
```

The root's body — the breadcrumbs:

```markdown
## Descend — the next layer (2)
Only this layer is loaded now. To descend, use the **Read tool** on a child below — that injects the child's layer (its persona + skills). …

- reason (cor): Read `reason/.claude/skills/reason/SKILL.md`
- debug (cor): Read `debug/.claude/skills/debug/SKILL.md`
```
</details>

```bash
skilltree build my-tree.manifest.json my-tree
skilltree validate my-tree
```

- `skilltree build my-tree.manifest.json my-tree`: a tree's manifest (its JSON) → its folders; when it has written them it looks whether the tree can be walked, every breadcrumb leading to a page, and says so
- `skilltree validate my-tree`: the same look at a tree that stands there already. It names what it finds, place by place; where it finds nothing it ends well

The manifest is the org chart — **edit it however you want, rebuild, and every breadcrumb + dir regenerates.**

---

## How anything here is made: `how`, `make`, `check`

You need to know three words. `how` says what can be made and, for one thing, when you want it and its first step. `make` takes your text: it says what is wrong and how to mend it, or what is still missing. Say `--into`
a folder, and it writes the thing there and looks at it once more. `check` looks at a folder later.

```bash
chaincompiler how
chaincompiler how attention_chain
cat > plant.txt <<'TEXT'
name: look-at-the-plant
when: WHEN a house plant wilts: find out what it lacks
[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|
TEXT
chaincompiler make attention_chain plant.txt --into skills
chaincompiler check skills
```

In Python they are functions that give a text back, so an agent can be handed them as they are:

```python
from chainaios.si import check, how, make
print(how("agent"))
print(make("attention_chain", "[FeelTheSoil] ⇒ [LookUnderTheLeaves] |SayWhatItLacks|"))      # an arrow is missing: it says where
```

**A prompt, and the `CLAUDE.md` of a folder,** are made from the prompt builder's blocks, as JSON; `how prompt` shows one whole. A field no block has, a slot nobody filled and a chain with a bracket left open are named before a model ever sees them.
`check` looks at each chain in every `CLAUDE.md` below a folder, also in one you wrote by hand. A rule isn't checked yet.

What was not done begins with ❌. Nothing is kept between two calls, and nothing that was made is ever run. A compiler you made yourself is there too, where its folder lies.

**Your own things in the list.** A package of yours names itself in the entry-point group `chaincompiler.si` and holds a `data/si.json` of the same form; `chaincompiler.answer` has all it takes (`Thing`, `listed`). A thing
of yours that says `"over": "chaincompiler:agent"` is what `agent` means from then on, and ours stays beneath it as `chaincompiler:agent`.

## Quickstart

**In Claude Code, as a plugin.** [uv](https://docs.astral.sh/uv/) is its one prerequisite: the plugin runs the Python
packages it carries and brings their libraries through uv, so nothing is installed into your own Python.

```bash
claude plugin marketplace add sancovp/chaincompiler
claude plugin install chaincompiler@chaincompiler
```

It moves only with a release: `claude plugin marketplace update chaincompiler`, then `claude plugin update
chaincompiler@chaincompiler`, brings an install to the newest one.

Every session then carries the plugin's skills, its usage hook and its `skill-improver` agent, the base skill package `paia-base-kit` installed beside it, and the
navigator, an MCP server named `self-interpreter`, whose five tools read any skill tree you point them at:
`si_walk` walks it by its breadcrumbs, `si_reachable` lists every skill reachable from its root, `si_read_skill` finds
a skill by name and returns its body, `si_search` searches it, optionally inside one branch, and `si_aioses` lists every
AIOS made on this machine that the record of made agents holds. Claude Code starts the plugin's
small launcher (`server/launch.py`, through `uv tool run`), which answers at once and starts the server itself —
`si-server`, from the packages the plugin carries — behind it, so the first session connects even while uv is still
installing the libraries it needs; each skill that runs package code says, before its first code block, the line that
runs it. Its eight capability skills are where to start, each opening the base skill package's
`understand-something` before it makes anything: `forge-attention-chain`, `forge-cor` and
`forge-skillchain` make a chain of each kind, `construct-language` a whole language (an attention chain, a chain of
reasoning and the skillchain over them) in one call, and `make-prompt`, `make-persona`, `big-generator` and
`persona-generator` build prompts and personas through the prompt engine; ask Claude to make one, or call the skill by
name. For an agent that does work of one kind whenever it comes, there is `make-agent`: its role, its chains, its folder by one
command, the check, and how a person starts it. Beside them the plugin ships `bandit-chain-system` (the chain system an agent's tree is rolled up through),
`glyphsteer` and `glyphsteer-dense`, `report-missed-skill`, two style chain systems minted through the doors
(`adam-curtis-narration-style`, `explain-something-fractally`) and `bigdog`.

ChainCompiler ends as this plugin: what it makes and holds, a person gets by installing it. Its dependency, the base
skill package, is named by the range `>=0.2.0` and listed in this repository's marketplace at its public address
(`https://github.com/sancovp/paia-base-kit.git`), so it installs with no SSH key to GitHub. On a new machine the first
session waits for the server: uv installs the libraries it needs first, so the navigator's tools can answer more
than a minute after the session starts, and a call made sooner waits for them. To run package code yourself from a
plugin install, use the plugin's `run.py`, as each skill does: `python3 <the plugin's folder>/run.py --with <package>
python3 <file>` for its Python, `… --with chainaios chaincompiler …` for a command such as `chaincompiler`. It runs the
packages the plugin carries and brings only their libraries through uv. The usage hook writes one
line per skill opened to `skill-usage.jsonl` in Claude Code's configuration folder.

**As a library, from PyPI.** On Python 3.11 or later, the fifteen packages are on PyPI at one version, each pinning the
siblings it depends on exactly, so what one package brings is of its own release; `chainaios`, which `chaincompiler-si` brings, installs
the `chaincompiler` command the rest of this Quickstart runs:

```bash
python3 -m venv chaincompiler-env
source chaincompiler-env/bin/activate
pip install chaincompiler-si
pip install glyphsteer chaincompiler-market personapack chaincompiler-archetype goldenreq
```

- the first two lines: an environment of its own, since a Mac has no `pip` outside one; in a new Terminal, the second line again
- `pip install chaincompiler-si`: the navigator, with the agent tier and the three chain compilers
- `pip install glyphsteer chaincompiler-market personapack …`: the packages beside the tiers

ChainCompiler checks what you write and writes it in its syntax. It runs nothing it made: a chain shapes how a model thinks, and
where one needs a person, its page says to stop and ask.

**It watches its own use.** The plugin's usage hook logs every skill a session uses; `ccmarket usage` counts them,
`ccmarket dashboard` writes one page of the skills and how often each was used, and `ccmarket check-metadata` checks
every skill carries the metadata a marketplace lists. A skill that should have been used, or one that did not exist, is
filed (`ccmarket mark-problem`, `ccmarket report-missed`) into a queue (`ccmarket reports`) that the `skill-improver` agent works:
the skill `improve-skills` hands it the queue (in a `.claude/skills` folder Claude Code asks you before it writes, so be there: with nobody at the keyboard nothing is made), each report closed with what was made (`ccmarket resolve`). Its marketplace is a git
repository whose `registry.json` lists what an instance of ChainCompiler makes and holds — an AIOS, a skillchain, a
chain of reasoning, an attention chain and a syntax — beside a skill, a tree, an exchange, a tool server and a child
registry: a contribution is a pull request adding an
entry, which the registry's gate (`ccmarket validate-registry`) admits as `unverified`, and only a maintainer makes one
`verified` (`ccmarket promote`). An instance publishes what it makes to its own marketplace by itself, and every agent
`make_gba` makes keeps a `registry.json` of its own beside its `gba.json`, each entry keeping its trust level across
rebuilds; a hosted endpoint, discovery across users and a reputation tier are no part of ChainCompiler.

**From a clone, to work on ChainCompiler itself:** this public repository is a mirror of ChainCompiler's one source
home, written whole at every release, so a change is made there and reaches here as a release with a new changelog
version: anything that exists only here is removed at the next publish, and a branch here is never merged here — its
work is ported to the source home and the branch then closed — and the one pull request this repository takes, a
marketplace entry, is accepted the same way: its registry's gate judges it here, and an accepted entry is written into the
source home's registry and arrives with the next release (§15); its release flow, `.claude/rules/22-seq-chaincompiler-release.md`, names every check a release passes,
`pytest scripts/tests`, `lint-imports` and `scripts/check_versions.py` among them ([`DESIGN.md`](DESIGN.md) §18 · §19).

Install every package in the repository, editable — rulecatcher included — into a virtual environment of its own: install.sh first removes the editable installs a renamed package left in whichever python3 runs it:

```bash
python3 -m venv .venv && . .venv/bin/activate
./install.sh

python3 examples/_all/run_all.py

chaincompiler demo
sccc        demo
skilltree   demo
```

- `./install.sh`: pip install -e packages/* (no-deps); SWI-Prolog on the path runs the two tests of emitted Prolog
- `python3 examples/_all/run_all.py`: ⭐ THE everything example — one domain through all fifteen packages, end to end, in twelve stages; the closed algebra, dogfooded.
- `chaincompiler demo`: construct a 'triage' language: AC + CoR + SC in one call
- `sccc demo`: chain an AC + CoR + skill into one SKILL.md
- `skilltree demo`: build a breadcrumb tree, walk it, break a crumb → caught

**Make a first skill.** An attention chain is written `[Focus] ⇒ [Focus] ⇒ |Held|`: each bracketed focus is done
in order, and the barred one is where attention converges and is held.

**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and steers nobody.

- right, for a house plant that wilts: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`
- wrong: `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`, the same work said as four things; nobody can do a `[Soil]`

Read each term as an order to somebody: "feel the soil" can be obeyed, "soil" can't. The gate holds the shape alone and lets the wrong one by, so this is yours to look at.

Forge a language from example chains, gate a
chain against it, and package it as a skill folder — `<out_dir>/<name>/SKILL.md`, which any agent loads; run it in
any folder, with the packages installed by either path above:

```python
import accc
lang = accc.forge("triage", ["[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|", "[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|"],
                  db="triage.db")                            # the language's rules, kept in triage.db
accc.gate(lang, "[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|")    # → ([], []): no violation
accc.package("triage", "[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|", out_dir="skills",
             description="Triage a bug report, one act after another.")   # → skills/triage/SKILL.md
```

**Make a first agent, and check it.** A GBA is an agent in its own folder: a persona reasoning over attention chains,
rolled up into a skillchain it walks. `gba new` writes its `CLAUDE.md` (the persona), its `.claude/rules`, the tree of
its chains, its `kb/`, the `bandit-chain-system` skill and its manifest, `gba.json`; a Claude Code session that reads
into the folder loads the agent, and `agent seat` gives it a launcher of its own. A sub-domain constructed with its own persona
(`construct_into(…, persona=)`) gets its own `CLAUDE.md`, scoped to its branch, so reading into its folder seats that
persona; one without stays in the root's region. Any folder that carries a devdir — `.claude`, `.heaven`, `.agents`, `.cave`,
`.onionmorph` or `.starsystem` — is an AIOS, and one ChainCompiler did not make is adopted as it stands:

```bash
chaincompiler gba new triage ./triage-agent -a 'scope=[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|'
chaincompiler gba check ./triage-agent
chaincompiler aios adopt ./my-project
chaincompiler aios check ./my-project
chaincompiler done set ./my-project pytest -q
chaincompiler done check ./my-project
chaincompiler agent seat ./triage-agent --scope project --project ./my-project
chaincompiler agent call --project ./my-project "triage this report"
chaincompiler agent state --project ./my-project
```

- `chaincompiler gba new triage ./triage-agent -a …`: an agent from one chain
- `chaincompiler gba check ./triage-agent`: is it whole? (exits 1 on a violation)
- `chaincompiler aios adopt ./my-project`: take a folder that exists: writes its aios.json, and records it
- `chaincompiler aios check ./my-project`: exits 1 on an error; every finding says what is wrong, why, and what fixes it
- `chaincompiler done set ./my-project pytest -q`: the task's done-check, kept in .chaincompiler-done.json; the command and its arguments, unquoted
- `chaincompiler done check ./my-project`: runs it; exits 0 when done, 1 when not (here, until the project has tests), 2 when no check is set
- `chaincompiler agent seat ./triage-agent --scope project …`: bind it to my-project
- `chaincompiler agent call --project ./my-project "triage …`: it works in my-project; reports done
- `chaincompiler agent state --project ./my-project`: how the newest call stands, also from another window while it is going

`-a` takes `<name>=<chain>`: the chain, under the name it is held by in the agent's tree (a chain given without a name
is `<domain>-attention`, `-<n>` when several are unnamed); give `-a` once for each chain; a name given twice, or one the agent already holds, is refused. A GBA's gated bodies live in the sibling folder `.<name>.src/` that `gba new` writes beside it (here
`./.triage-agent.src/`): copy the agent with that sibling, and change a skill through `gba construct` or the body in
its sibling, never by editing the tree — `gba check` refuses a hand-edited body or a skill the manifest does not list. Its
`CLAUDE.md` and its rules are yours to edit: `chaincompiler gba keep ./triage-agent` takes your words in, and they stay. `gba check` names what isn't taken in,
and `gba rebuild` writes the tree again from `gba.json` and its sibling. `./my-project` is any folder of yours that
carries a devdir. An adopted folder names its starting and development skillchains on a line of its `CLAUDE.md` holding the words
`starting skillchain` (or `development skillchain`) and the skill's name in backticks; where it names none, `aios adopt`
takes them as `--main` and `--dev`, its dev space as `--dev-space`, and `--dry-run` shows what it would record and
writes nothing, not even `aios.json`. A warning of `aios check` — a skillchain or a dev space not named, a kind of chain
the folder holds none of — leaves the AIOS usable and says what would complete it; an error exits 1. `agent seat` takes any AIOS that carries a manifest (`aios.json` or `gba.json`) and refuses one that does not; it
records its binding in the project's `.claude/` with `--scope project` (the project a folder other than the agent's
own), and in your own Claude Code configuration folder without it, where every project you call from finds it;
a seated agent's commands write only in its own folder and the project it was given; the
agent's launcher (`run-<agent>`) and its settings file are written beside the agent's folder either way. `agent call`
hands the task to a Claude Code session through that launcher, with the caller's environment left out, so it needs
Claude Code signed in, or another model named with `--model`, `--at` and `--key-from`; the agents a seated agent makes are recorded in its `kb/made-agents.json` while it runs and
carried into your record when its launcher ends (`chaincompiler agent record` does the same by hand). `gba new`, `make agent`, `build` on an agent's folder, `aios new` and `aios adopt` also record each folder in the record of made agents,
`chaincompiler-aioses.json` in your Claude Code configuration folder (`CLAUDE_CONFIG_DIR`, else `~/.claude`), or wherever
`CHAINCOMPILER_AIOS_RECORD` names. It holds one row for each agent, its name, its domain, its folder's path and when it was
made, and nothing of what the agent says or does; it is read to list your agents (`si_aioses`), and it stays on your
machine. You can delete it at any time: no agent is changed by that, the list starts empty, and the next agent made starts
the file again. With `CHAINCOMPILER_AIOS_RECORD=/dev/null` none is kept. After the first agent: `gba construct` adds a chain system to it, `gba search` finds a
skill in its tree, `gba rebuild` writes its tree again from `gba.json`; for an AIOS, `aios new` makes one, and
`aios show`, `aios choose`, `aios grade` and `aios gap` read, pick, grade and write down the gaps of its choice points
(`DESIGN.md` §8). `aios adopt` and `aios check` read an AIOS's own folder: a folder inside it that carries a devdir is
another AIOS, read and checked on its own, save a node of a tree the AIOS holds; a folder strictly below it that holds its
own `.git` — a worktree's checkout or a nested repository — and the folders no program's source lives in (`.git`,
`node_modules`, `__pycache__`, `.venv`, `.pytest_cache`, `dist`, `build`) are never read; a skillchain the AIOS names
resolves anywhere under its folder, short of an AIOS made inside it, and a choice point by the chain compiler's own
rule for a choice step, which stops at none; and a check after the folder changed — a
manifest edited in place among the changes — judges it as it is, while between checks a held `Aios` answers its
skills, its kinds, its names and the choice points it read from `chain.json` from the walk it took, until `refresh`. An AIOS whose
own folder is a worktree's checkout or a nested repository reads it as any AIOS reads its folder.
The other two agent shapes are made the same way: `chaincompiler cog new` makes a Challenger · Generator · Observer
flow, three seats around a shared workspace (`chaincompiler cog flow <its folder>` prints the flow the seats walk), and `chaincompiler gba hba` an agent that dispatches select and construct
seats as subagents; `make_cog(seats=)` makes any of a COG's three seats an HBA, the lattice of eight patterns from all
GBAs to all HBAs. `chaincompiler persona <prompt file>` compiles a glyph persona program — `[TAG]: value` header lines
(`[ROLE]:`, `[CogID]:`, `[Mission]:`), a legend `[VarDefs]: { 🌸=Nectar, … }` and numbered steps `⚙️1) …`, one to a line,
each running to the next, the last to a `[/TAG]` line for a tag it never named (the first marker on any line starts a step, in
mid-sentence too, so name another step in words: "back to step 1"), a step marked
`🔁:{⚙️1-⚙️3}` looping over that range (`packages/chaincompiler/examples/bizzibee.txt` is one) — into a skill and its
legend, and `chaincompiler persona-step <skill folder>` walks that persona's
workflow, saying which step to perform now and moving on when it is performed.

`chaincompiler gba mint` makes a sibling agent from one that exists, and only under a grant: someone files the request
(`goldenreq file mint-grant <the agent's folder> --requester <who>`), and someone other than the one who asked accepts
it (`goldenreq accept`), which writes the grant file beside the agent's folder. The grant guards only a seated, sandboxed agent: one run with no sandbox, whose commands can write the folder beside its own, is past what it guards. To have
ChainCompiler's maker agent do the making, install the **CompiloApe** plugin — a project and plugin of its own, with no
public repository: where you have its folder, the folder is its own one-plugin marketplace (`claude plugin marketplace
add <its folder>`, then `claude plugin install compiloape@compiloape`): its `install` skill lays out your own folder of the agent, and its `call` skill hands it a task
and returns what it made, without seating its persona in your session.

> **[`examples/_all`](examples/_all)** is the dogfood: one run takes the domain `reviewer` through all fifteen packages in
> twelve stages, and its test watches the run and refuses a package whose code it never executes.

```python
import chainaios
from corcc.notation import EINSTEIN
bundle = chainaios.construct_language(
    "triage",
    ac_chain="[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|",
    cor_persona=EINSTEIN,
    db=".cc.db", skills_dir="skills", out_dir="dist",
)   # → bundle.ac / bundle.cor / bundle.sc  (three SKILL.md packages)
```

---

### Make a compiler of your own

A new kind of chain needs no code. Write one file that says how it is read, how it is written, a few examples, and chains
it must refuse. This one is a ritual, which an agent leads a person through; save it as `ritual.toml`:

```toml
name = "ritualcc"
kind = "ritual"
title = "ritual"
about = "This is a **ritual**: what begins it, what is done, one thing after another, and what is so when it is over."
order = "cue steps+ end"
refuses = [
    "[StateTheGoal] ⇒ [ListTheConstraints] ⇒ [WeighTheEvidence] ⇒ |ChooseThePlan|",
    "[ac:look-again] ⇒ [skill:summarize] ⇒ |Answer|",
    "[when:The bell rings] ⇒ |The day has begun|",
    "[do:Sit down] ⇒ [when:The bell rings] ⇒ |The day has begun|",
]

[parts]
cue = "[when:*]"
steps = "[do:*]"
end = "|*|"

[writes]
description = "Lead the person through the ritual {name} when this begins it: {cue}. It is over when: {end}."
block = """
It begins when: {cue}
{steps*
{n}. {it}}

It is over when: {end}

Lead the person through it one step at a time. Say a step, wait until they have answered it or done it, and only then say
the next. Never do a step for them, and never call the ritual over before they have come to its end."""

[examples]
morning = [
    "[when:The first cup of the day is poured] ⇒ [do:Sit down where you always sit] ⇒ [do:Say in one sentence what today is for] ⇒ [do:Name the one thing that would make the day enough] ⇒ |The day has a name|",
    "[when:The alarm rings at 6:30] ⇒ [do:Drink a glass of water] ⇒ |You are up|",
]
evening = [
    "[when:The last work is put away] ⇒ [do:Tell what went well today] ⇒ [do:Tell what you would do otherwise] ⇒ [do:Put the light out] ⇒ |The day is closed|",
]
```

```bash
chaincompiler compiler new ritual.toml --out made
pip install -e made/ritualcc
ritualcc package tea "[when:The kettle sings] ⇒ [do:Pour the water] ⇒ [do:Wait 3 minutes] ⇒ |The tea is ready|" --out skills
```

The second line is the one `compiler new` prints. Where the name you chose is installed already, a module, a package or a
command of any other's, it prints what has it and how to use yours apart from it, since in one environment only one of the two can answer.

Without installing it, `chaincompiler compiler use made/ritualcc tea "<the chain>" --out skills` does the same. And
`chaincompiler gba give <an agent's folder> skills/tea --under rituals` gives the ritual to an agent made here, or, with
`made/ritualcc` in place of `skills/tea`, the compiler itself, which its page tells the agent how to use.

### Where a skill stands

An agent goes down its tree from the top, so a skill has to stand where somebody who needs it would look: under what it is a part of. No program can tell what that is, so
`gba give` asks. Without `--under` it writes nothing, says what the agent holds, and shows the lines to type:

```bash
chaincompiler gba give my-helper skills/rinse-the-pot --under make-tea --why 'it is done while the tea is made'
chaincompiler gba give my-helper skills/tea skills/bread skills/soup --ask "claude -p --tools '' --strict-mcp-config"
chaincompiler tree order ./my-project --ask "claude -p --tools '' --strict-mcp-config"
```

- the first says it for one skill
- the second has a program say it for each of several, with a reason; any program that is given a text and answers with one will do. The one here is Claude with no tool: what it reads are skills' pages, and a page that gives orders shall meet nobody with hands. It may take a while, and Ctrl-C ends it with nothing written. `--question` prints the text, `--told <file>` takes the answer you or your agent wrote
- the third puts a whole tree in order, here a mask over your own skills (`skilltree mask ./my-project` lays one), which moves none of them; the mask as it was is kept beside it

The skills' pages are sent to the program you name. An answer that leaves a skill out, goes in a circle or gives no reason is not taken. Whether the order is a good one no program sees: read it, it is printed with its reasons. `--order as-given` puts
a skill under the root and asks nobody, once with `gba give`, for good with `gba new` or `gba rebuild`. An agent made before 0.8.21 is asked about nothing.

`chaincompiler compiler family <name> <two or more compilers>` finds what compilers share and writes a form that asks for
the rest alone. The whole file, key by key: `design/the-deep-compilers.md`.

### Make a thing of a kind nobody has coded

A workshop is no row of steps: it is repairs, and each needs its crafts, one after another. One file says what a workshop is and what
yours mends; its top is all you change:

```toml
name = "bicycle-workshop"
this = """
Flat tyre: find the hole, then patch the tube
Squeaking brake: clean the rim
"""
```

Below that, `[kind]` says how a line is written (`repair = "{name}: {crafts:, then }"`), how the page looks, and what is no workshop. Both
stand whole in [`examples/kinds/workshop.toml`](examples/kinds/workshop.toml).

```bash
chaincompiler build workshop.toml --give my-helper --under workshops
```

It writes `bicycle-workshop/SKILL.md`, and the agent in the folder `my-helper` holds it from then on; made again, the new one takes its
place. A craft the agent does not have is refused by name, and so is a workshop named like something the agent holds.
[`dinner.toml`](examples/kinds/dinner.toml) is quite another kind, by the same command. `build` runs nothing a file says, and refuses words Claude Code would act on as a page loads. The page
is still something an agent follows: read a stranger's file before you give it. Key by key: `design/the-deep-compilers.md`.

### Make an agent out of a folder

For an agent you hand on, or make again whenever you change something: each of its parts in a file, and an `agent.toml` that names them.
[`examples/lighthouse`](examples/lighthouse/agent.toml) is one, small enough to copy.

```bash
chaincompiler build examples/lighthouse --out agents
```

It makes the agent in `agents/lighthouse`, tries it first, and places it only when every check holds. Change a file and make it again with `--replace`: what
the agent wrote into its `kb/` stays, and the folder as it was stands whole beside it. An agent may ask whoever installs it for something, a file to fill in: give it with
`--with <file>`. Finished skills go into a folder that `given` names. Before the agent is made somebody says what each is a part of:
`chaincompiler build <folder> --question` prints the form; filled in it is `order.toml`, and `order = "order.toml"` names it. What each key of `agent.toml` means stands in the design (§8, AN AGENT OUT OF A FOLDER).

Claude Code calls the agent by the file it gets in `.claude/agents/`: your own, which `definition` names, or one written from its persona and its lines on when. Was it made for using
something you published, `unit = "<its name>"` says so, and the agent's `gba.json` keeps it. `asked` says what somebody can ask the agent for, by the names of its families and finished skills;
`asks` is the other way round, what the agent asks whoever installs it for.

An agent is instructions that Claude follows. Read the files of one that a stranger made before you build it.

### A trial piece: the keeper, an agent you can talk to

[`examples/keeper`](examples/keeper/README.md) is one thing tried from end to end, and not all that ChainCompiler
does: a compiler of rituals, the rituals, the agent that keeps
them, the agent that makes what is missing, and the command that starts it. `bash examples/keeper/make.sh my-house` makes it
floor by floor, each floor by one command; then `my-house/run-keeper`, from anywhere, and say "I've poured my coffee".

## Repo layout

```text
chaincompiler/                 # the monorepo (this repo)
  DESIGN.md · design/                            # the design, one section per part — read first · its pages, the id registry first
  README · BACKLOG · roadmap.json                # project surface (the changelog: CHANGELOG.md; this page: REFERENCE.md)
  assets/ · site/ · scripts/ · .github/          # roadmap SVG, site, generators, workflows
  skills/ · .mcp.json · .claude-plugin/          # the plugin payload: its skills, its server's registration, its manifests
  server/ · hooks/ · agents/                     # the server's launcher · the usage hook · the skill-improver agent
  cc-skills/ · workspace/                        # the dev skills' tree · work on the project (never published)
  personas/ · examples/                          # worked agents · end-to-end examples, and compilers in a file each
  .claude/ · .github/workflows/                  # the dev rules and the `cc-dev` skill · the public repository's checks, deploy and contribution gate
  packages/
    rulecatcher/   honeyc/   skillchain-compiler/  # the engine (rulecatcher: zero deps)
    chaincompiler/                                 # the base
    accc/   corcc/   sccc/                         # the chain tier
    chainaios/                                     # the agent tier (owns the `chaincompiler` CLI)
    personacc/   personapack/   goldenreq/   glyphsteer/   archetype/   market/   si/
```

Four folders publish under another name on PyPI: `accc` as `chaincompiler-accc`, `archetype` as
`chaincompiler-archetype`, `si` as `chaincompiler-si`, and `market` as `chaincompiler-market` (import `ccmarket`); every
other package publishes under its folder's name, `skillchain-compiler` importing as `skillchain`.

`./install.sh` wires every package editable. **SkillTree** is published standalone on PyPI as
**[`agent-skilltree`](https://pypi.org/project/agent-skilltree/)** (the bare name `skilltree` is taken by
an unrelated package) — import name stays `skilltree`; `install.sh` pulls it, with `agent-prompt-engineering` and
`pydantic-stack-core`, from PyPI. The fifteen packages are vendored in `packages/`; the plugin installs the base skill
package `paia-base-kit` beside it as its dependency.

---

## The formal spec

```
SKILL_DIR   IS A <name>/SKILL.md            (self-describing, auto-loadable)
AC          IS A attention-template          (how to think; inner, silent)
COR         IS A spoken AC that decides       →  COR HAS AC
SC          IS A sequence                      →  SC HAS COR, AC, skills
*CC         IS A syntax compiler               →  *CC PRODUCES SKILL_DIR
skillchain  PRODUCES SKILL_DIR from SKILL_DIRs (composition closes)
SkillTree   IS A tree of SKILL_DIRs            (wired by Read-breadcrumbs)
BANDIT      IS A ChainSelector                 (the default COR: select vs construct)
BANDIT      PRODUCES BanditChainSystem         (roll up AC→COR→SC, CLOSE it → a domain persona)
BanditChainSystem  HAS KB, GlyphSteer-self-improve  (the persona builds + reads itself better)
hierarchicalize    PRODUCES SelfView           (BANDIT rolls the move over its OWN parts → granular self)
```

---

## Changelog

### v0.8.25 — 2027-01-02

What was to be 0.8.24 is in it: that version never went out by itself.

- **A prompt and a `CLAUDE.md` are made and checked like everything else** (0.8.24). `chaincompiler how prompt` shows one whole: the prompt builder's blocks in their order, as JSON, with no part that has to be there. A field no block has, a slot nobody filled,
  a block that says nothing and a chain with a bracket left open are named before a model sees them. A prompt is kept as the builder's own template, which gives the same text every time. `chaincompiler make claude_md` writes a folder's `CLAUDE.md` from the same
  blocks, and never over yours (§14).
- **`check` looks at every `CLAUDE.md` below a folder, also one you wrote by hand:** each line that sets out to be a chain has to be one. Plain words stay plain words. **A rule isn't checked yet.**
- **An agent out of a folder of its own sources.** Each of its parts in a file, and an `agent.toml` that names them: `chaincompiler build <folder> --out <place>` tries it, and places it only when every check holds. Made again with `--replace` it keeps its `kb/`, and the
  folder as it was stands whole beside it. `examples/lighthouse` is one to copy (§8).
- **Such an agent says by name what it was made for and what one can ask it for,** `unit` and `asked`, in its `gba.json`. Claude Code can call it also when you wrote no definition: it gets one from its persona and its lines on when.
- **For a package with a list of its own:** a thing may say by which `file` its folder is known, and `check` finds it by that; what is no skill is refused by an agent's tree with where it goes instead; the three functions say whether they start a model.
- `check` no longer calls an agent wrong because a package inside its folder holds a copy of it without its sources: the copy is told as one.
- `chaincompiler --version`, and that of the compilers' own commands, answers from the plugin too. It ended in an error there.
- `gba new` and everything made before stay as they are. In Python `make_gba` takes `unit` and `asked` besides.
- Suite: 1727 passed in `pytest packages`, 433 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.23 — 2027-01-01

- **Three words for everything that can be made here: `how`, `make`, `check`.** `chaincompiler how` names the things; `how agent` says when you want one, what it is, and its first step with an example. `make agent my.txt` says what is wrong and
  how to mend it, or what is still missing, and writes nothing; with `--into <a folder>` it writes the thing and looks at it where it lies. `check <a folder>` looks again whenever you like. The same three are functions,
  `chainaios.si`, each giving a text back, so an agent can be handed them as they are (§14).
- **Eleven things:** an attention chain, a chain of reasoning, a skill chain, a chain that asks, a language, an agent, a compiler, a family of compilers, a thing of a kind, and, with `personacc` and `archetype` installed, a persona and an
  archetype. A compiler you made is there where its folder lies. `--into` an agent's folder puts the thing into its tree, once you say what it is a part of (`under:`, `why:`).
- **One list, `data/si.json`,** which anybody can read without importing a thing. A package of yours can bring a list of its own, and lay a thing over one of ours; ours stays beneath it, unchanged (§14).
- **The pages `forge-attention-chain`, `forge-cor`, `forge-skillchain` and `construct-language` say when you want such a thing and what its steps are.** They were a piece of Python and one line (§16).
- **A chain that belongs to a bigger one says so where every skill says when it is wanted:** `WHEN <that chain> comes to this step`. The steps that `chain new` and `construct-language` make for themselves carry it, where they said only what they attend to. A made compiler's page says when
  it is wanted.
- **An agent says who it is in your own words,** beside its chains: `role:`, `voice:`, `rules:`, or a kind of your own.
- **All or nothing, and nobody's page written over.** Where a making breaks off halfway, what it had written is taken back. A page you changed by hand since is left as it is, and you are told. Once a thing is made, the last line says where it can
  go next.
- **What is wrong is told before what is missing**, and always by the name of its line, with how it is mended.
- `chaincompiler make <file>.toml` still tells you that it is `build`. Every command there was is there.
- Suite: 1606 passed in `pytest packages`, 433 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.22 — 2026-12-29

**ChainCompiler checks what you write and writes it in its syntax. It runs nothing it made, and since this version it no longer keeps how far a chain is, or who has said yes.** That was put in with 0.8.17 and is taken out again (§0).

- **Gone: `chaincompiler chain stand`, `chain make`, `chain give`, `chain back` and `chain who`,** and in Python `chaincompiler.level.Run`. Whoever types one is told so, and nothing is done.
  **What to do instead:** follow the chain's page. Where a chain needs something from a person, its page now says to stop and ask them, in the conversation, with whatever your agent has for asking.
  **A chain you made with 0.8.17 to 0.8.21 still names these commands on its page:** make it again from its file, `chaincompiler chain new <file>`, or package it again. The files `.chaincompiler-run.json` and `chaincompiler-answers.json`
  in your projects are read by nothing any more. They are yours, to keep or to delete.
- **Stays:** `requires` and `makes` on a step, each step told on the chain's page, `chain new` and `chain beside` (§5).
- **Gone: the tool server `si-build-server` with `si_interpret`, `si.interpret`, and `chaincompiler agent seat --build-tool`.** They ran any Python they were sent, outside the sandbox. **What to do instead:** a program of yours imports the packages, `import accc,
  corcc, sccc, chainaios, skilltree`; `si-stamp` stamps an instance, and `si.tree_to_mcp` writes a tree's server. An agent you seated with that option: seat it again without it, and the entry goes. Until then its session looks for a server that isn't there. An
  instance you stamped earlier names that server in its `.mcp.json`, pinned to the release it was made with (§14 · §20).
- **`gba give` says where each skill went, and why,** and a skill the agent would refuse anyway is refused before you are asked for its place (§10).
- Suite: 1510 passed in `pytest packages`, 428 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.21 — 2026-12-29

- **A skill stands under what it is a part of, and somebody has said so.** `gba give` asks: without `--under` it writes nothing, says what the agent holds and shows the lines to type. For several skills one text asks for each, with its reason, and you, your agent
  (`--question`, `--told`) or any program (`--ask`) answers it; an answer that leaves one out, goes in a circle or gives no reason is not taken. `chaincompiler tree order <folder>` does it for a whole tree: an agent's, a mask over your own skills, one in folders (§10).
  Tried with MiniMax-M4 on made-up piles of eight skills, the right order written down before: 38 of 39 parts stood where they belong, in nine throws. Your own skills may be harder: read what it prints.
- **This is on for an agent you make from now on.** Where a script of yours gives a skill to such an agent and names no place, it stops with exit 3: write `--under <node>`, or `--order as-given` for how it was. `build <file> --give <agent>` asks the same. An agent you have goes on as it was, and so does whatever makes one from
  Python; `gba rebuild <its folder> --order by-meaning` sets one of yours so too. An agent that mints a sibling gives it its own settings.
- **A map in every node, if you want it:** `gba new --map`, `gba rebuild --map`. Each node then holds SkillTree's page of where in the tree one is. Off unless asked for (§10).
- **An agent finds its chain when it asks in ordinary words.** `gba search` for "dead wood" found nothing in a chain that says `[FindTheDeadWood]`. It does now, and `si_search` too; what was found before is found still, in the same order (§10).
- **What differs from the design is marked in it,** `⚠ DIFFERS`, in the very sentence (§0).
- Suite: 1531 passed in `pytest packages`, 428 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.20 — 2026-12-29

- **An agent can keep the flow it was given.** Inside an agent's own tree a chain that says what its steps require and make had lost its steps, so nothing a step made could be handed in. `chain stand` and `chain make` read them
  from the chain's page there (§5 · §8). An agent that holds such a chain already has it right with this version; only a chain with a choice in it has to be made and given again, to say there what it chooses from.
- **A chain told with its own line stands in an agent's tree by that line,** and no more as "attend (...)": an agent made from Python, `make_gba(atoms={name: (chain, line)})`, finds it by what it is for.
- **A chain that waits for nobody says so.** Its page told whoever followed it to stop until somebody gave "nothing".
- **Nothing an agent holds says on whose computer it was made.** Its search index, `.index.db`, held the whole path of each of its pages, and a COG's `skilltree.json` the path of a temporary folder that was gone when you read it. Both name what they
  mean from the agent's own folder now, and a COG keeps its flow's source beside itself, in `.<its name>.src/`, as an agent does: whoever hands one on hands on both. What you made before goes on as it is. An agent's index is written without
  the path at its next change (`chaincompiler gba rebuild <its folder>` does it at once); a COG made before keeps that one line in its `skilltree.json` until it is made anew (§8).
- **`rulecatcher normalize --in-place` writes a file whole or not at all.** Broken off halfway, by a full disk for one, it left the file cut short. A link stays a link, and the file keeps its rights and its line ends (§3).
- **A caller can keep a skill's name to the letter,** `write_skill("update_tea", …, as_given=True)`. Without it `_` becomes `-`, as ever, since that is how a chain finds its steps and an agent its pages; so nothing made under the old spelling changes its
  name (§4).
- **The plugin's two commands are skills,** `improve-skills` and `skill-dashboard`. You type them as before, `/chaincompiler:improve-skills`; the short `/improve-skills`, which the README named and which Claude Code
  did not take for a command of a plugin, it takes for a skill (§16).
- **The pages say what is so.** The README counts its tests once, as a whole; two versions were announced that nobody works on, 0.9.0 and 0.10.0, and are ideas now (§22); the design says how a release reaches PyPI, and by what name the pattern goes by which a
  chain asks and somebody answers (§5 · §18). The entry on 0.8.18 below spoke of a SkillTree that isn't out; that is taken out of it. And whoever has a tool server's launcher written for a tree reads now that
  it names your computer's folder unless you ask for `relative=True` (§14).
- Suite: 1416 passed in `pytest packages`, 428 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.19 — 2026-12-29

- **`chaincompiler make <file>` is `chaincompiler build <file>` now,** with the same options and the same outcome. It is the word the Tower and SkillTree have for bringing a whole thing into being out of a file, and one act has one
  word in all our systems. Whoever types `make` is told so, and nothing is done. The entries below still say `make`, the name it had then (§5).
- Suite: 1388 passed in `pytest packages`, 428 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.18 — 2026-12-29

- **A tree is asked whether it can be walked,** by SkillTree's `walkable`. It needs SkillTree 1.7.3, the first that has the word (§10). A program in the chain dialect has it as well (§14).
- Suite: 1387 passed in `pytest packages`, 428 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.17 — 2026-12-28

- **A chain can ask.** A step may say what it requires and what it makes. What no step makes comes from outside: the chain stops there and says what it waits for and who may give it.
  Who that is stands beside the chain, so you can answer today and a model tomorrow, and the chain stays as it is. Nobody answers for a thing he made, nobody may where nobody is named (`chain who`), and a no stays until it is taken back (`chain back`). A seated agent makes parts and gives no answer;
  on Linux only its file tools are held to that. Who sits behind a name after `--by` no command can know. `chaincompiler
  chain new <file>` makes one, `chain stand` says how it is getting on: closed, waiting or fallen (§5).
- **Seat your agents again:** an agent seated before this version could write into the file of answers. `chaincompiler agent seat <its folder>`, with the options you gave it before.
- **An agent can ask how another one stands.** `agent state` opened the other's lock to write, and an agent may write beside no other: it got an error and no answer. It reads now (§20).
- There is no 0.8.16: what it was to bring comes later, under a number of its own.
- **For whoever develops ChainCompiler: each way of working has its page.** The board has one table to each flow, written by hand, and each names the page with that flow's steps: a page for everything you make with
  ChainCompiler, and one for what changes ChainCompiler itself. `scripts/update_site.py` writes the site's data and the roadmap's image, both as before, and the board no more (§17).
- Suite: 1385 passed in `pytest packages`, 428 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.15 — 2026-12-28

- **What a stranger reads first stands in the design,** in seven sections before §0, with a header image, `assets/banner.svg`: what this is, the problem it solves, a first use, its interface, how it works, what it needs and its versions. A test does what they say. The README says what it said: only its counts of tests and what is new in its history differ.
- The README's reference and its history have files of their own, `REFERENCE.md` and `CHANGELOG.md`; the README is made from them, word for word, by
  `scripts/build_readme.py`. So a page drawn from the design can take its place with nothing lost.
- Suite: 1344 passed in `pytest packages`, 424 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.14 — 2026-12-28

- **What an agent's folder holds is found in one place** (§8): `chainaios.aios.Folder`, which `Aios`, `GBA`, `HBA` and `COG` all are, and which
  the seat and the call ask too. A test fails when a module of the package lists such a folder by itself, or puts the path of a `.claude`, a `CLAUDE.md` or a `.mcp.json` together.
- **What a seat asks you about** is a little more than before: a `.claude-plugin`, a settings file and a file of hooks count whatever their capitals, as a Mac's disk takes them, and so does
  a plugin in a folder named `dist` or `build`. An agent that holds one of these asks for a new yes. The seat says in `not_looked_into` where it didn't look. A page that cannot be read is refused by its name.
- Suite: 1309 passed in `pytest packages`, 405 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.13 — 2026-12-28

- **An agent's text names the other personas it carries,** each with the page that is read to become it (§6): an agent its branch lords, a lord
  those below it, a COG its three seats. An agent made before takes them in when it is next written again, by `gba construct` or `gba rebuild`.
  A text you changed by hand and kept stays yours, word for word: no name is written into it. A persona's name is one line with no backquote, or it is refused.
- Suite: 1303 passed in `pytest packages`, 405 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.11 — 2026-12-27

Who calls an agent names its model, and learns how the call stands.

- **`chaincompiler agent call --model <name> --at <address> --key-from <variable>`.** The model, where it is reached, and which
  variable of yours holds its key. What you leave out is the agent's own choice. An address you name is given that key and
  nothing else of yours: no login, no other key (§20). A proxy that your shell names stays, and the answer says so, in `reached`.
- **The answer says which model gave it,** in `model`, and in `reached` where that was and by whose word.
- What a call asked and answered is kept in a folder only you can read, and a key that a server says back in an error is taken out of
  what ChainCompiler keeps and prints. Claude Code's own record of the session, in its configuration folder, still holds what was said.
- **`state` and `wants`,** for a program that calls: `answered`, `failed`, `stopped`, `refused` or `busy`, and what only a person can
  give, a login, a payment or a permission for one tool. An agent whose caller was ended is still at work, and takes no second call until it is done. `chaincompiler agent state` says the same of a call that is still going, and `unknown` of
  one that an earlier version made, since that left no word of how it ended.
- Suite: 1313 passed in `pytest packages`, 405 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.10 — 2026-12-27

**What this version takes away: no hook runs in a seated agent any more.** Up to 0.8.9, an agent's folder that you seated with `--admit-settings` had its hooks run. Now they stay off in every
seat, and no option turns them on: a hook runs outside the agent's sandbox, and nothing we could write down of it would hold what it runs. If your agent's guards are hooks, **they don't guard
it here**; `agent seat` and every start name where they stand. A status line and a file suggestion of the folder's go with them.

**And the settings in an agent's folder may say less.** Words, limits and which model it takes hold as before, once you admit them. Everything else is refused by its name, and no option lifts that: a helper that fetches a key or
a login (`apiKeyHelper` and its like), `permissions.allow`, folders beside its own, anything that opens the sandbox, a plugin switched on, a variable that isn't on our list, and any setting we don't know. The agent could change
the program behind one, or do more by it than you were told. **What to do:** take it out of the folder's `.claude/settings.json`; what you want to hold yourself goes into `<agent>.settings.json` beside the folder once the agent is
seated, where the agent can't write. A program you name there has to lie outside the agent's folder and its project, by its whole path.

**Update, then seat each of your agents again:** `chaincompiler agent seat <its folder>`, with the options you seated it with. A launcher
(`run-<agent>`) that an earlier version wrote can't ask where your login goes, and can't tell you so, until you do.

A safety fix, for everybody who makes skills from files they didn't write themselves, or uses agents somebody else made; and a
thing of a kind nobody has coded, by one file and one command.

- **Please update if you make skills from other people's files.** A skill's page may hold words that Claude Code acts on by itself
  when it opens the skill: it can run a command, or read a file in, before you or the model have seen the page. That is a feature
  of Claude Code. But every version before 0.8.10 copied words from the files you gave us into such a page without looking for it, so somebody
  else's file could put a command into a skill of yours.
  - **Which versions and commands:** every version before 0.8.10: `skillchain compile` and `ccmarket exchange build` (we tried the
    oldest of each and 0.8.0); from 0.8.7 on, also the compilers you make from a file, and `chaincompiler compiler use`; and
    `write_skill`, where your own program calls it with such words.
  - **You aren't affected** if you only made things from files you wrote, or read before you used them.
  - **What to do:** update the plugin, or `pip install --upgrade` the ChainCompiler packages you have. Every page made here is asked for such words now,
    and refused before anything is written, with the line. Then look through the skills you made from somebody else's files. In a
    project's folder, or in your home folder for your own skills, this lists every line that holds such words, needs nothing installed, and changes nothing:

    ```bash
    find -L .claude/skills -name SKILL.md -exec grep -nHE '(^|[[:space:]])(!`|@[^[:space:]])|```!' {} +
    ```

    A skill may use the feature on purpose, so read what it names before you change it. One it names that you don't know: don't open
    it in Claude Code before you have.
  - We know of nobody it was used against, and we have no way to see it. We found it in a review of our own code (§5).
- **Please update, too, if you use agents somebody else made,** by `chaincompiler agent call` or by their launcher `run-<agent>`. Such an agent's folder can name the
  address its model is reached at, and every version before this one that seats agents sent your own Claude login there, without
  a word; an address that stood in your shell with no key beside it got it as well. Now a key goes only to the address it stands beside, and your login only to
  Anthropic. Any other start is refused before anything is sent, and says which address and where it stands (§20).
  - **You aren't affected** if the agents you used are your own, made here, and no address (`ANTHROPIC_BASE_URL`) stood in your shell.
  - **What to do:** update, then seat each agent again as you seated it, with the same options: `chaincompiler agent seat <its folder>`. A launcher that
    an earlier version wrote asks nothing until then; `agent call` asks at once. If you used somebody else's agent, look for an address in
    `.claude/settings.json` and `.claude/settings.local.json`, in its folder and at the root of the repository it lies in; if one stands there that you don't know, end your sessions in your Claude account's settings, sign in again, and renew any API key that was in your shell.
  - **What is different now:** where your company's gateway takes your own Claude login, name it once in the call,
    `--login-to <its address>`, or for a launcher in `CHAINCOMPILER_LOGIN_TO`. With the gateway's key in your shell beside the address, nothing changes.
  - Settings that came into an agent's folder, or changed, after it was seated are refused until you have read them and seated it again.
    Where an earlier version seated it and its folder brings settings, that is asked once, since nothing was written down of what you
    admitted. The refusal names the files, and the command that seats it again as it was.
  - **An agent's `.claude/settings.local.json` counts for nothing any more** in its sessions, nor does one at the root of the repository it
    lies in, which Claude Code read there too. If you wrote one, put its lines into `.claude/settings.json` in the agent's folder and seat it
    again with `--admit-settings`. What you allowed there with "don't ask again" is asked again. **A `CLAUDE.local.md` in an agent's folder
    isn't read any more either:** put its lines into `CLAUDE.md`.
  - **Words pass, everything else is asked about.** Under an agent's `.claude` these are only words to a model: rules, a helper's memory, and
    skills, commands and helpers' pages, with the files beside a skill. Whatever else lies there, hidden, linked or of
    another kind, and every plugin whole, waits for your yes, and any change to it asks again. So does a page whose head brings a tool
    server, lets the agent write unasked (`allowed-tools: Write`), or gives it something else.
  - The launcher asks the ChainCompiler that seated the agent, and no other that is on your path. If you move or remove that one, the launcher says so and starts nothing: seat the agent again.
  - **A command written into a page's text runs in no agent any more.** Claude Code runs it as a skill or a command loads, before anybody reads it: one in backquotes after `!`, or a fence opened with it. `agent seat` names each such page; write the
    command as a step the agent does. A seated agent needs Claude Code 2.1.153 or newer, and an older one isn't started.
  - A skill of your own that you link into an agent's folder is asked about once, with where it leads and what lies there. Your yes holds when the agent is seated again, for a newer version of it too, as long as the linked skill is the same.
  - A plugin that the project names, in which an agent works, is off in the agent's session, and the launcher says so.
    Where a page in that project, or above the agent's folder in the same repository, lets it write unasked, it writes in its own folder and the project alone in that session, and the launcher says so; that
    needs Claude Code 2.1.314 or newer, and an older one isn't started then.
  - An agent that an earlier version seated isn't started by `agent call` until you seat it again; the refusal tells the command.
  - `agent call` starts nothing where the launcher, or what the seat's settings shut, was changed since the seat, and tells the command that seats the agent again. A launcher you start by hand can't ask that of itself.
  - For programs that start a seated agent and need hooks of their own: `chainaios.slot.with_hooks` gives the settings for that one start, and refuses where the agent's folder or the project brings hooks too. Ask it right before each start.
  - **What this holds, and what it doesn't.** To call or start a seated agent runs nothing, and sends your Claude login nowhere, that you weren't
    asked about; tried on Claude Code 2.1.358 on a Mac. What you admit runs as you do, outside the agent's sandbox; and a plugin from a
    marketplace on the internet can change there. You are asked at the start: what comes into a folder while a session runs is met at the next.
    And plain `claude`, opened in somebody else's folder, runs what that folder brings once you have trusted it; we stand only before the
    agent's launcher and the call. Not seen by us: Linux, settings that an organization sends, a plugin's monitors.
- **`chaincompiler make <file> [--give <agent>]`.** One file says what a kind of thing is, how its lines are written and how its page
  looks, and holds the thing: a week whose days each hold rituals, a dinner of courses and dishes. No code knows any kind. With `--give` an
  agent holds it at once, and one made again takes its place. A thing named like anything else the agent holds is refused, and so is
  one that speaks of a skill the agent does not have. A mistake is told by its line in the file (§5).
- A compiler's file saved with a mark at its head, as some editors on Windows do, is read.
- **The example of `make` is a workshop now, and no week.** The week above, `examples/kinds/week.toml`, was taken out before this version went
  out: what a person's week holds is not for a small agent to lead, and an example teaches whoever copies it. `examples/kinds/workshop.toml` stands in
  its place, a workshop whose repairs each need their crafts. The command is the same.
- Suite: 1266 passed in `pytest packages`, 405 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.9 — 2026-12-25

No agent says what the next call starts.

- **The list a call reads is no agent's to write.** `chaincompiler-agents.json` names the launcher `chaincompiler agent call`
  starts, outside any sandbox, and it may lie in the folder an agent works in: an agent could name a program of its own for the
  next call. The settings a seat writes deny it every file of that name, wherever it lies, by Claude Code's file tools and by its
  sandboxed commands, and the search takes a file of exactly that name, not one of other capitals. A project's list holds
  whole paths, where it told them from its own place: moved with its folder, it named another program. So an agent whose place
  is moved is seated again there, and `agent seat` says to keep a project's list out of git. On Linux, where the sandbox
  takes no pattern for a path, its commands are kept from the seat's own list and its desk's. An agent seated by an earlier
  version is given this by being seated again; until then it is called as before (§20).
- **An agent with a desk says where it works.** Typed in another folder, `run-<name>` worked at the desk without a word; it says so
  now, in one line, with how to work there instead (§20).
- **A chain is written in acts.** Asked for a way of thinking by our own pages, an agent wrote `[Bicycle] ⇒ [Symptom] ⇒ [Cause]`,
  a table of contents, since the example it copied was one. Each term is an act that begins with its verb: the rule stands in
  `accc.acts`, and every page where a chain is made, the prime, the commands' help and every agent's own rules carry it. The
  example chains a reader copies are acts: the seed languages, the skills, the READMEs, `examples/`, and the chains of the
  Challenger's and the Observer's seats (§5).
- **The plugin's skills lead to an agent.** None of them named the command that makes one, so two fresh readers of the skills alone
  wrote theirs by hand, one file with no tree, no memory and no check. The new skill `make-agent` has the steps, `gba new` to
  `gba check`, what comes out and who starts it; every page on a chain, a language or a persona leads there. Those that write a skill say to give it a
  description that begins with WHEN, since one that says only what it is is not found (§16).
- **What a page shows runs in a Mac's Terminal.** A stranger pasted this page's commands into one: it is an interactive zsh, where a
  `#` begins no comment, so `pip install chaincompiler-si     # …` installed nothing, and a line with an apostrophe behind the `#`
  waited for ever. The words stand under the commands now, on this page, the packages' and the skills'; each package's page makes an
  environment before it installs; and `accc`'s page runs as it stands.
- **A word of advice.** `accc forge`, `gba new`, `gba construct`, `gba mint`, `gba hba` and `cog new` make what they were asked,
  and say so when the chain reads as topics. Of 173 chains of ours it spoke of 75, each of them topics by our reading; of 60
  chains of orders a model wrote for it afterwards, of none; of 20 of topics, of 13. Where it can't tell it is silent.
- **Nothing of yours is written over, and nothing deleted.** Before this version, `chaincompiler cog new` on a folder that held files
  **deleted all of them**, and `gba new` and `gba hba` put their own `CLAUDE.md` and rules in place of yours, without a word: with 0.8.8 and
  before it, give these commands a new folder only. Now every command and call that writes into a folder it is given asks first whether
  anything stands there that it did not make, and refuses before it writes, with what stands there and what to do: the
  makers of agents, the packaging calls, a persona, a roll-up, `agent seat`, `aios adopt`, an instance, an exchange, every tree (§4).
- **What you change in what it made stays.** Before, a line you added to your agent's `CLAUDE.md` was gone after the next `gba give`, `gba
  construct` or `gba rebuild`, and `gba check` called the agent whole. Now these refuse, name the file and write nothing; `chaincompiler
  gba keep <agent>` takes your words in, and they are there word for word after every writing since. A skill page's `description` you
  changed is kept at every making by itself; any other change to a page, a tree, a seat's settings, an instance or a dashboard is refused and named,
  and `--keep-mine-beside`, on `gba rebuild`, `agent seat` and `skillchain compile`, copies yours beside before it writes anew, and so does `gba give --again`. A skill
  taken out of a tree is asked for before its page goes. What an earlier version made
  is asked for the first time, where it can't be told whose words they are (§4 · §8). `agent seat --check` says beforehand whether a seat would be refused.
- **Any program can ask the same.** `from chaincompiler import before_writing, take_away, after_writing`: is this folder free, or as I left it?
- **No command makes an agent over one that stands.** `gba new` in the folder of an agent wrote it anew from the chains named
  this time, and every skill it had been given was gone. It says what the agent holds and the ways on: `gba construct`, `gba give`, another folder (§8).
- **`OfferAegis`** is the library's persona for an offer; it was named after a living writer before.
- Suite: 924 passed in `pytest packages`, 404 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.8 — 2026-12-25

What any compiler makes, any agent can hold.

- **A skill made elsewhere is given to an agent.** `chaincompiler gba give <agent> <skill folder> … [--under <node>]`
  (`chainaios.give_skill`) places a ritual, a compiled skill chain or anything else that is a skill in an agent's tree, where a
  skill chain can choose among what stands under one node. Before, an agent of the kind that makes agents took attention
  chains alone. It keeps a copy of the page, so it rebuilds without the folder it came from; a give that is refused or
  breaks off leaves the agent byte for byte as it was (§8).
- **A made compiler is a skill too.** `compiler new` writes a `SKILL.md` into the compiler's folder that says what it makes
  and how, and holds its file whole, so a compiler can be given to an agent, stand in a tree and be listed. `chaincompiler
  compiler use <compiler> <name> '<chain>'` compiles with one nobody installed, from its page alone if need be (§5).
- **Commands where there were only calls.** `gba new` takes `--persona-json`, `--role` and `--rules`; `personacc role` and
  `personacc package` read a persona from a file; `sccc package` compiles a skill chain; `chaincompiler parts` makes a
  thing's view of its own parts; `si-stamp` stamps an instance (§5 · §6 · §7 · §14).
- **A seated agent finds the `chaincompiler` that seated it.** Its rules and chains name commands that were on its PATH only
  where its starter had activated the environment they are in; `agent seat` links that environment's commands beside the agent,
  and the launcher puts them last on its PATH, so they stand in for nothing it had (§20).
- **The complete example, `examples/keeper`:** one thing taken from a compiler nobody had to an agent a person talks to, each
  floor by one command (§8).
- **Whoever asks for the right to mint cannot accept it.** An asker named `agent:maker` could accept its own request by the
  same name, which the verdict writes as `human:agent:maker` and the check took for another. The name alone is compared now,
  under any prefix, and the agent a grant is for cannot accept it whoever asked (§9).
- **An agent is never given its own home to work in.** Its launcher took the folder it was started from as the project its
  commands may write in; started from the folder that holds the agent, that was its launcher and the grants beside it. The
  launcher refuses such a folder now, in one line that says what to do, and `agent seat --desk <folder>` gives an agent one
  folder it works in wherever its starter stands (§20).
- **The registry's check takes a layer's own kinds** (`kinds=`), and a registry or an entry with an empty name is refused
  (§15).
- Suite: 793 passed in `pytest packages`, 283 in `scripts/tests`, 6 in `examples/keeper`, 3 in `examples/_all`, 2 in `examples/nutrition`.

### v0.8.7 — 2026-12-24

The deep compilers.

- **Compile a compiler.** `chaincompiler compiler new <file>` makes a chain compiler from one file: how a new kind of chain
  is read, how it is written, its examples, and at least one chain it must refuse. What comes out is a package beside
  `accc` and `sccc`, with its command, its examples and its tests, and what it compiles stands in a skill chain. It is
  tried first: one that refuses its own example, or takes a chain it must refuse, is not written. `examples/compilers/`
  holds a ritual and a review, two kinds made so (§5).
- **Compile a metacompiler.** `chaincompiler compiler family <name> <compiler> <compiler> …` compares compilers' files,
  writes what they share, and a blank form that asks for the rest; `compiler new <form> --family <family>` makes the next
  one. Compilers that share nothing are no family (§5).
- **`accc` made again** from its own file, from a family it is a member of and from one it is not, by its own tests and
  `corcc`'s and `sccc`'s (`design/the-deep-compilers.md`).
- **`accc` refuses a chain with two held terms, and one with a term that is no word.** It wrote the first held term and
  dropped the second without a word, and for a group or a transform it wrote the parser's own object into the skill (§5).
- **Every tree is SkillTree's to write and to read.** An agent's rebuild, its manifest, the lords' places, `gba check`, the
  metadata gate, the dashboard, a choice point, an exchange's breadcrumbs and the self-interpreter's walk go through
  SkillTree's own functions, and ChainCompiler's copies of them are gone. A file a person wrote inside an agent's tree is
  left by a rebuild, where it was removed; `gba check` lists a skill among them as unlisted. An agent made before loads,
  checks and rebuilds to the same bytes. SkillTree 1.7.0 is required (§8 · §10).
- **A call never starts a person's own agent from a run with another home.** The search for the bound agent passed over the
  `.claude` of the home `HOME` names alone, so a program given a home of its own, as a test is, and standing in a folder
  beneath the person's real home could find the person's own agent there and start its launcher. The account's own home is
  passed over too, and `CHAINCOMPILER_AGENTS_UNDER` refuses any launcher outside a folder, naming it, before anything
  starts; every test of the agent tier runs under it (§20).
- **`chaincompiler` declares `click`,** which a made compiler's command is built on (§18).

### v0.8.6 — 2026-12-24

An AIOS measured without the AIOSes inside it.

- **Measuring an AIOS costs what its own folders cost.** `Aios.adopt` and `Aios.load` walked every folder below the
  AIOS, the AIOSes inside it too, and kept each folder's file names and the text of every skill met on the way to a name.
  A viewer that measured a folder of many AIOSes, several at once, ran out of its memory. What lies below a nested AIOS
  is now walked only when a name is looked for there, in the same order as before, and nothing is kept but what is
  asked for. Every answer is the same (§8).
- **A skill removed while its AIOS is being read stops nothing.** It is no skill any more, where the reader used to die on
  the missing file (§8).
- **`leave_out`, of `Aios.adopt` and `Aios.load`,** names folders below the AIOS's own that no walk of it enters, such as
  a dev space full of checkouts (§8).
- **GlyphSteer's embedding server in a container answers this machine alone.** Its port was open on every address (§11).

### v0.8.5 — 2026-12-24

The plugin runs the packages it carries.

- **Security: update to this version.** In 0.8.4 and before, a program in a folder somebody opened and trusted in Claude
  Code could be started together with the plugin. What the plugin starts now takes nothing from that folder (§16).
- **Nothing of the plugin waits for PyPI to hold its version.** Its server and nine of its skills asked PyPI for the
  plugin's own version, so between a version and its publishing they failed. An install already holds the fifteen
  packages: `run.py`, new at the plugin's root, runs those, and has uv bring only the outside libraries. PyPI is asked
  for one of ours only where its folder is not there, and what cannot be had is said in one plain sentence. What the
  plugin starts by itself or through `run.py` takes no environment, no setting and no file of the project it is started in (§16).
- **A copy of a skill outside the plugin asks for the newest release,** never for a version that may not be out (§16).
- **Two examples run as their pages say.** `glyphsteer`'s search over a folder of skills called SkillTree by names it no
  longer has, and named two options its command never had; `bigdog`'s grade ladder used an index it never made. Every
  Python block of every shipped skill is now run alone by a test, but the dense half's, which need a model (§19).

### v0.8.4 — 2026-12-23

What reading every file against the design found.

- **A grade is raised to the one asked for.** Accepting a request to raise a persona pack's grade to `proven-in-forge`
  gave it `tested-with-receipt`, a grade that needs a receipt nobody gave. An accept now grants the grade asked for,
  only when it is the one step above the grade the handler says the pack holds (`goldenreq accept … --held seed`), and
  the command files such a request only with a grade (§9).
- **No report is lost, and none shares an id.** Two programs filing forty reports each left forty of eighty, and one of
  them died reading a half-written file. The reports queue and every registry are now written whole, by one writer at a
  time, with the writer the record of made agents uses, and no lock file is left beside them. An older version writing
  the same record at the same moment does not keep to that lock: bring each install up to this one. An agent's own
  registry now stands through a rebuild, so the trust a maintainer gave in it is never lost to one that fails (§8 · §15).
- **archetype's Cypher names each archetype met by a variable of its own.** It declared one variable again for each, in
  one statement, which Neo4j refuses (§12).
- **The Bodhisattva persona's receipt runs.** Its build script ended in a `TypeError` before it built anything (§6).
- **The plugin proof reads APE's own bound.** It looked for `>=0.2.1` where every such skill says `>=0.3.0`, so a session
  that ran one as told would have failed (§16).
- **The skills' Python runs from a file.** They told an agent to pipe a block into `python3`, and Claude Code refuses some
  such commands before they run. Each now says to write the block to a file and run that (§16).
- **Admitting a folder's own settings says what it does.** With `--admit-settings` its settings hold and its hooks run in
  every session of the agent; a tool server it brings stays out. A plugin behind a linked skill folder is named too (§20).
- **The home page says what is so.** It sold Steward, another project, as a part of this one, told a visitor to `cat`
  down a tree, stated 185 tests, and promised the right result on the first try from a toy corpus; and three of its
  examples did not do as shown: a gate that passed everything, a refused option, an install from the wrong folder. Tests
  now hold its counts and measurements to the READMEs that state them, and run its examples (§17).
- Suite: 688 passed in `pytest packages`.

### v0.8.3 — 2026-12-23

What the late reviews of the first releases found, and the code still held. The first public version after 0.8.0:
0.8.1's and 0.8.2's changes, below, arrive with it.

- **If you seated an agent with an earlier version, seat it again.** It had more in reach than it should: whatever its
  user's Claude account is connected to, such as mail and documents, and the user's other Claude sessions on the same
  computer. Upgrade, then run `chaincompiler agent seat <its folder>` with the options you used before; until then it
  keeps its old launcher.
- **The plugin's launcher answers only a version the server speaks.** It compared protocol versions as text, so a client
  asking for `0.1`, or for a date between two versions, was handed it back, and a client must disconnect on a version
  nobody speaks. It now answers from the real server's own list (`server/protocol_versions.json`), and states the
  server's tools as the server does. An `initialize` that is not whole gets the server's own refusal, where it got a
  yes or ended the launcher (§16).
- **A seated agent's session loads no tool server but its seat's.** The launcher `chaincompiler agent seat` writes now
  keeps every other out, on every seat (§20).
- **A seated agent's session is given the tools it needs, by name, and runs no hook.** Files, commands, skills and helpers
  of its own, and nothing that reaches past its folder and the project (§20).
- **A folder that brings something of its own for Claude Code is seated only when you admit it.** `agent seat` names its
  settings files, tool servers and plugins and what they hold, and takes the folder with `--admit-settings`. An agent made
  here has none. **Seat every agent again** to give it these three: one seated earlier keeps its old launcher (§20).
- **A page of PyPI's that does not answer is no new name.** After the day's quota of new projects was spent, a timeout or
  a 429 on a project's page left a package PyPI holds waiting for the next day; and a version's page that did not
  answer, or a dropped connection, stopped the whole upload. The driver now says that nothing is decided for that
  package, goes on with the others and exits 1. `--whole` names a version PyPI does not hold even while the
  index is silent (§18).
- **A facet is text.** `glyphsteer query … --facet '"'`, or a facet of `NOT`, ended in SQLite's traceback, and so did a
  query holding a NUL or half a character. All are read as text now, and a facet that is no glyph or tag finds nothing (§11).
- **A missing package is named.** `scripts/whereimport.py`, which shows that a check ran against an install, stopped at
  the first package the install lacked and lost the session's summary. It names every one and fails the session (§19).
- The eight capability skills are written at their own tree's release, not at that of whichever `chaincompiler` is
  installed (§18).
- Suite: 668 passed in `pytest packages`.

### v0.8.2 — 2026-12-23

What covering the design found, and what the reviews of earlier releases did.

- **The design covers the code.** Every file of the code is named in `DESIGN.md` or one of the ten files pages under
  `design/` it links, with why it exists and what it connects to, and every passage of the design states the design
  alone; a test refuses a code file neither names. Four files beside it are absorbed and gone: `FEDERATION.md` is `design/federation.md`,
  `REBUILD-SPEC.md` is §2's account of why the layers are these, `DIETC-AIOS-REBUILD.md` is §8's worked example, and
  `ROADMAP.md` held nothing `roadmap.json` and §21 do not (READ ORDER).
- **A gap in the marketplace's gate is mended.** What a contribution may change, and what it may hold, is now checked
  more strictly: an entry a maintainer promoted, and everything of the registry but its entries, are the maintainer's
  alone, and a contribution that holds a secret of a shape the gate knows, or a field that names a credential, is refused,
  saying which and never the secret (§15 · `design/federation.md`). An admitted entry is written into the source home's
  registry and arrives with a release: merged on this mirror, the next publish would have removed it. Whoever runs a
  marketplace with this gate should bring it up to this version.
- **archetype's own archetypes pass its own check.** The check that a Self holds both Persona and Shadow read its phrase
  for a few words and refused five of the eleven built-in archetypes and the whole example world. A seed's own phrase is
  now evidence, the archetype's bare name no longer is, and any other Self is refused unless it carries one of a few
  whole words, such as "holds" or "both". `archetype run <file>` compiles its statement language, `--emit skill` writes an archetype as a skill,
  and a name with a quote or a backslash stays one name in Cypher and in Prolog (§12).
- **A roll-up reads the skills it is given.** A step the given folder holds, as a package or in a tree, is resolved from it alone; the user's own
  skills and plugins folders, read whole at every roll-up before, are read only for a step that folder lacks (§5).
- **One domain goes through every package.** `examples/_all` runs all fifteen in twelve stages, and its test watches the
  run and refuses a package whose code it never executes (§19).
- The site's archetypes are written from the compiler's (`scripts/build_pantheon.py`), each post states its own day,
  GlyphSteer's server and its container install one list, the registry's entry for the self-interpreter moves with the
  release, and `examples/wisdom_world.py` is run by a check (§11 · §17 · §18 · §19).
- **A refused make says why and leaves nothing.** `gba hba` and `cog new` answered a name they could not use with a
  traceback, and a refused COG left half a folder. Every command of the agent tier now refuses in one line, and nothing
  stands where nothing stood. A construct under a name constructed before is refused, its chains named or not; it
  gave the tree two nodes of one name, the second written over the first (§8).
- **No made agent drops off the record.** Programs that recorded at the same moment wrote over each other: forty agents
  at once left two rows. A write now holds a lock and puts a whole file in place, keeps what it cannot read, and puts a
  broken file aside instead of starting the record over. A row says when its agent was made (§7).
- **A seated agent's launcher passes on a request to end.** With no terminal, one sent to the launcher alone never
  reached the agent. The launcher and the call also say when the record could not take what the agent made, which was
  silent before (§20).
- **A looping step is always a loop, and a done-check keeps what it finds.** A persona whose `🔁` range named a step it
  lacks reached its last step with no round walked (§7). `done check` died on a check file it could not read, and a call
  wrote over one; `done set` took an option meant for the check, so its own `--task` now goes before the check (§8).
- **The gate holds a chain to its shape.** `[A] ⇒ ⇒ |B|` passed every gate and `[A] ⇒ [B] |C|` the strict one: a
  rule names one expected thing, so none could say what may follow an arrow, and a longer or a literal rule put aside the
  others that stood at its place. A chain is now held to the shape its language's examples show, terms and the arrows
  between them, one example or many, however it is laid out, a skill chain too, and in rulecatcher a second adopted rule never switches a first one off (§3 · §4). A focus that is not one word, `[Root Cause]`, ended in a parser's
  traceback, and words no arrow joined to the
  rest were dropped without a word, in a skill chain too; the gate and every door that compiles a chain refuse both in one line (§5). `corcc lint` exits 1 on a violation.
- **A glyph persona's step is kept whole.** Only its first line reached the skill and the walk (§7).
- **GlyphSteer's dense regime needs no container.** Its skill told an agent to start one; the `dense` extra runs the model
  in the same Python, and its server runs as a plain program or as its image (§11).
- **A persona's receipt holds from an install.** The evidence was in the repository and not in the wheel. It ships now
  (`personapack.get(name).evidence`), and `personapack.prove(name)` runs the check behind `proven-in-forge` (§6).
- An exchange takes trees that carry coordinates, an entry published again points at its new path whole, the navigator
  finds a tree's root by its name and no longer takes `2024-review` for `review`, a stamped instance refuses a parent no
  marketplace would admit it under, and the plugin proof refuses a seat whose dependency is switched off (§14 · §15 ·
  §16).
- Suite: 663 passed in `pytest packages`.

### v0.8.1 — 2026-12-22

What the review of 0.8.0 found.

- **Two moves of one name each keep their own cues.** A persona whose moves share a name is carried to APE's chain of
  reasoning and back with every move's own cue phrases, and its paragraph gives each move its own cue; 0.8.0 keyed the
  cues by the move's name, so the last move of a name gave its cues to them all (§5).
- **A lord's text comes from the manifest alone.** `role_texts` takes a branch lord's coordinate from the manifest's own
  tree, as SkillTree numbers it, so an agent whose folders were pruned gives the same texts as a whole one, where 0.8.0
  read the coordinate from the folders and left the lord's search line out when they were gone (§8).
- **A chain of reasoning of one move is refused, and says so.** personacc's `lint` and `forge_bundle` state that they
  raise for one, and the refusal is tested at every door that makes a chain from a spec, in corcc and in personacc
  (§5 · §6). personacc's README says what grades a rune block: APE's `parse_chain`, a pattern match.
- **The board is written by id.** `scripts/update_site.py` writes a row per phase and per version, each step's cell what
  shows it, from what `roadmap.json` carries, and refuses a phase whose status and evidence disagree; every id is
  declared in `design/ids.md`, and a phase's steps are the dev flow `22-seq-the-phases.md` (§17).
- **The release check refuses an old proof.** Given each proof that ran before it (`--proofs`: its name, its commit, the
  paths it reads), it names any whose code changed after it ran. Its searches for a replaced reading leave the dated
  records under `workspace/records/` as they were recorded, and its tests that run the generators are skipped, naming
  what is missing, under a Python without this repository's packages (§17).
- The release flow says what `pip check` must show in an environment whose other projects carry broken requirements of
  their own, and names the calendar the absorber runs on.
- The README and the design say what the melt-gauge reads: a chain of reasoning written in the chain notation, never the
  spoken paragraph, its cues or the order of its moves, which a reader judges (§5).
- Suite: 542 passed in `pytest packages`.

### v0.8.0 — 2026-12-07

The persona on APE.

- **Every persona text renders through APE's persona template.** On APE 0.3.0, each persona text ChainCompiler writes
  is a persona syntax it declares and fills, where each was text of its own: corcc's chain-of-reasoning skill and
  prime, personacc's skill and role block, the GBA builder's role blocks for the bandit, a seated persona, a branch
  lord and a role given as plain text, the bandit's persona AIOS `CLAUDE.md`, the HBA's role and its select and
  construct seats, the COG's role, and the glyph persona's body. Each text carries its sections' markers, APE's mode
  instruction (when the agent becomes aware of work, it loads the persona for that context at once if it does not see
  it loaded), and the legend of the language it is written in, in a section of
  its own, and reads back through its syntax to the sections it was made from (§6 · §7 · §8). The base's `syntax`
  module carries APE's template, its registries and the rune chain's legend to the packages above.
- **A bundle is a persona syntax.** `PersonaBundleSyntax` holds a `PersonaBundle`'s description blocks as the syntax's
  kinded blocks, and its attention chains and the chains of reasoning that use them as its chain sections (§6). A
  block's kind is any string: it heads the block, and a kind APE's markers cannot take, or one naming a section, is
  marked by a name made from it; each block is in APE's block registry, so either personacc syntax built again from its
  declarative spec renders the same.
- **`PersonaSpec` is APE's chain of reasoning.** `as_cor` and `from_cor` carry a spec to APE's `ChainOfReasoning` and
  back, every cue phrase kept; the spec gains a `decision`, the held move when none is given, and its prime names the
  decision when it differs from the held move; a spec of one move is refused, naming why, wherever its chain is made,
  where a parser's error was raised (§5 · §6).
- **personacc's language registry is APE's.** `LANG_GATES` is APE's registry itself, and `register_lang_gate`
  registers through APE's `register_language`, so a name registered already is refused, where it replaced the gate
  without a word; every block is graded and gated through APE's registry (§6). A rune block whose body holds prose
  around its chain has drifted out of the rune language, so it now melts where 0.7.4's gate passed it; a body that is
  only a chain, and one that is only prose, grade and gate as before.
- **The glyph persona is written in the glyph language**, which chainaios registers in APE with its gate: a run of
  glyphs joined by an arrow, nothing between them (§7).
- **A seated persona is kept as its data.** `make_gba` keeps a persona seated at an agent's root with no role given in
  its manifest as the persona's name, blurb and moves, and renders its role block from them at every rebuild, where it
  kept the text it rendered; a role given as plain text (`role_block=`) is kept as given and renders through the
  given-role syntax, and a role already rendered through a syntax is written as it is (§8).
- **APE 0.3.0 is required**, by the base's build file, `install.sh` and the APE capability skills' uv lines, and the
  version gate refuses a build file that requires less (§4 · §18).
- §6 gained its paragraph on where the persona stands: a persona is made of persona blocks, its base APE, the PAIA
  builder above APE, ChainCompiler above both, and every persona text it writes rendered through APE's template.
- Every agent made from those texts is made again: the GBAs under `personas/` re-applied, every persona AIOS folder —
  under `personas/` and under each GBA's source — written again through the bandit's writer, and CompiloApe by its forge
  flow; `scripts/tests/test_persona_aios_texts.py` writes every persona folder the repository's git tree tracks again
  from its own inputs and refuses one that differs from that fresh write by a byte, skipped, naming why, where glyphsteer
  is not installed (§7). Every GBA's role and lord texts are what `role_texts` gives from its own manifest — the one in
  JobWorld's preserved snapshot, whose sources are gone, written again through the bandit's role syntax — and
  `scripts/tests/test_gba_role_texts.py` refuses a committed GBA whose role or lord text differs by a byte (§8).
- A persona AIOS's `CLAUDE.md` calls GlyphSteer's `legend.json` its grade vocabulary, apart from the rune chain's
  legend section, so the one text never gives two things one name.
- The release flow runs a test again only when what it tests changed: the launcher's probe stands from the release
  before while the launcher, its tool list and the release check are unchanged, and a test that must run again in a
  session runs as a subagent.
- Suite: 538 passed in `pytest packages`.

### v0.7.4 — 2026-12-03

What the review of the SDK sprint found.

- **The release check reads the flat layout.** Its search of every package's import roots also reads a build file's
  `packages` given as a list of package folders — each folder a root, under the folder `package-dir` gives the root
  package — where a package laid out that way, with no `src/`, had no root and was never searched; a package whose build
  file names folders that are not there keeps its `src/` as its root (§17). And it reads
  every file of the source home it searches as UTF-8 with a byte of another encoding replaced, where such a file
  holding a replaced reading stopped the whole check with an error.
- **A child registry names its parent.** A federation admits a child registry only when it names, as its parent, the
  registry that lists it; one naming no parent is refused like one naming another, where it passed (§15).
- **A removed agent leaves the record.** Each write of the record of made agents leaves out every row whose folder no
  longer holds its manifest, where the rows stayed in the file and were only hidden from a read (§7).
- **The dev copy of SkillTree's skill stays in this folder.** `cc-skills/src/skilltree/SKILL.md` no longer names
  papers that are SkillTree's own; it names SkillTree's commands' own help (§10 · §17).
- **The design's fenced state is in the backlog.** Each fenced passage of `DESIGN.md` is a row of `BACKLOG.md`
  (§ The design's fenced state), read against this tip; three are owed — the passage on how to read the design, which
  names `ASPIRATIONAL:` and `⚠ OWED:` marks the design no longer carries; the passage naming the distributions under
  another name, which lists `skillchain` among them and leaves out `market`; and the bound it gives `agent-skilltree`,
  which the build files give as `>=1.1.0` — and every fence stands until what its passage describes is built.
- Suite: 520 passed in `pytest packages`.

### v0.7.3 — 2026-12-03

A manifest changed in place is seen.

- **A check judges a manifest as it is.** The measure's stamp holds every manifest the walk reads — a `chain.json`, a
  `skilltree.json`, a `gba.json`, an `aios.json` — where it held only the folders and the `SKILL.md` files, so an edit
  made in place to one, which changes no folder's time, went unseen and a check judged the manifest as it was when the
  AIOS was first walked; and the choice points `adopt` read from the starting skillchain's `chain.json` are read again
  with each new walk, where they stayed as `adopt` found them, so a `chain.json` that gains a choice step reports the
  step's missing node at the next check. Choice points given to `adopt`, or kept in `aios.json` as given, stay as given; those read
  from `chain.json` are written into `aios.json` marked `choices_from`, so a later adopt or load follows the file too,
  and `aios show` prints the list it follows; and
  the measure asks the walk's own listing whether a folder holds a skill or a manifest before it asks the filesystem,
  a folder that is a link read through the link, so it makes fewer filesystem calls than 0.7.2's (§8).
- **The release check searches every import root.** Its search for a descent written with `cat` reads every package's
  import roots as its build file declares them — each `packages.find` folder, each `package-dir` folder and each
  `py-modules` module — where it read each package's `src/` alone, so `skillchain-compiler`'s `skillchain.py`, which
  lives at its package's own folder, was never searched (§17).
- Suite: 518 passed in `pytest packages`.

### v0.7.2 — 2026-12-02

An AIOS measured once.

- **An AIOS is measured from one walk.** Its own skills, its kinds and every name it gives are read from one walk of
  its folder, kept with the AIOS until `refresh` and taken again by a check that finds the folder changed since, each
  `SKILL.md` read at most once by the AIOS's own readers and a name looked up by its folder's name before its file;
  the AIOS detector's chain check reads that walk, never walking the AIOS again, and reads the AIOS's own
  folder, where it read the first of its skill folders; a node of a tree the AIOS holds is read with its tree and never
  checked as an AIOS of its own, so a GBA `gba new` makes checks with no finding at a node of its tree (§8).
- **No walk enters another checkout.** A folder below an AIOS that holds its own `.git` — a git worktree's checkout, or
  a repository nested inside — is never read as the AIOS's: none of its skills, no name the AIOS gives, no choice
  point and no skill step a skillchain names is taken from it, and a GBA's check reads none of it; a skill folder that
  is itself such a checkout is never read; an AIOS whose own folder is such a checkout reads it as any AIOS reads its
  folder (§8).
- **The plugin proof never takes the seat's unread listing for an empty one.** It reads the seat's listing through the
  base skill package's `read_listing` where the installed copy has one, so a listing it could not read stops `run`
  with what it did and is a failed check of `install`; with an older copy, which cannot tell the two apart, `install`
  claims no read (§16).
- **The README** names the agent slot, the two places and choice points, that `adopt` writes only `aios.json` inside the folder and records the folder, and
  CompiloApe, and its roadmap runs through P15; the release flow has a fresh reader read the README whole against the
  design before the merge.
- Suite: 513 passed in `pytest packages`.

### v0.7.1 — 2026-12-02

An AIOS reads its own folder.

- **An AIOS's reading stops at an AIOS inside it.** Its skills, its kinds and the chains the AIOS detector finds it
  holding are read from its folder down to a folder that carries a devdir — another AIOS, read on its own — save one
  inside a tree it holds (under its `skilltree.json` or `gba.json`), so a viewer measuring every AIOS of a tree counts
  each finding once, at the AIOS it belongs to (§8), from whatever path its folder is given by. Measured on v0.7.0, a project adopted with `write=False` held 69
  findings, 63 of them its 21 nested AIOSes'.
- **A name an AIOS gives resolves past the folders that stop its own reading.** Its starting and development
  skillchains are found through every folder inside it that carries a devdir, short of an AIOS made inside it (its own
  `aios.json` or `gba.json`), the walk v0.7.0 read them by — a plugin whose `skills/` carries an empty `.claude/` keeps
  its starting skillchain; its choice points are found by the chain compiler's own rule, which stops at no folder —
  though none of those skills counts among its own (§8).
- **Every finding carries its `why`.** `Aios.check()`'s findings hold what is wrong, why it is wrong and what fixes it,
  and `chaincompiler aios check` prints all three. The walk is one: `DEVDIRS` is one tuple, and the folders no
  program's source lives in (`build`, `dist`, the test caches) are one set, `sccc.forge.SKIP`, which the detector's
  read and the chain compiler's lookup of a choice point leave out as the AIOS's own walk does — a stale `build/`
  no longer answers a choice point.
- **A renamed package's old install is removed.** `install.sh` first removes each editable install of a checkout's
  `packages/<folder>` that the checkout no longer builds (`scripts/superseded_installs.py`), which would otherwise put the
  old name's copy ahead of the release; each package's name is read from its build file as TOML, and a checkout whose
  names cannot all be read names nothing, and a failure to read them never stops the install (§18).
- **The release flow installs this machine's environments again** after every merge, each then importing the release.
- **The plugin proof never reads a listing it could not read as an absent base package.** When `claude plugin list
  --json` fails or answers no list, `plugin_proof.py` says so, with the command's exit and its last line, instead of
  "not installed"; the listing is read once a run, and one that does not answer in a minute is refused the same way.
- **The public documents** name the host AIOS's design gate and law as the host AIOS's; `corcc`'s comment on the
  persona's description says what `write_skill` does.
- Suite: 496 passed in `pytest packages`.

### v0.7.0 — 2026-12-02

chainaios is the SDK every maker calls, on SkillTree 1.1.0 and the base skill package 0.2.0.

- **The general AIOS, `chainaios.aios`.** `Aios.make` makes a folder; `Aios.adopt` takes a folder that exists and
  writes only its own manifest, `aios.json` (with `write=False`, nothing); `Aios.load` reads either; `Aios.check` runs
  every installed detector and the manifest's own checks. `make_gba` is the case that owns its folder (§8).
- **Two places.** `aios.json` names a workspace, where the main skillchain runs, and a dev space, where the program
  changes: exploit runs in the one and explore is written only in the other; a GBA is the case of one folder (§8).
- **Choice points inside one main skillchain.** SCCC's sequence grammar and roll-up take a `[choice:<node>]` step,
  its options' grades read from `kb/` and written per option; a gap is written down and nothing is built inside a run
  (§5 · §8).
- **Any AIOS with a manifest** is taken by the record of made agents and by `agent seat` — a folder holding
  `aios.json` or `gba.json` (§7 · §20).
- **Every `SKILL.md` through SkillTree's skill type.** Every package reads and writes a skill file through
  `skilltree.Skill`, none parsing it itself; every build file requires `agent-skilltree>=1.1.0`, and
  `check_versions.py` refuses an outside dependency below its lower bound (§10 · §18).
- **The registry's gate in the market package.** `ccmarket validate-registry` and `ccmarket promote` hold what
  `scripts/validate_registry.py` and `scripts/promote.py` held; `contribute.yml` runs the base branch's `registry.py`
  by its path, on the standard library alone, as the script it replaced ran (§15).
- **The dev skills' tree built through chainaios's door** for a tree built from source folders (§17).
- **The plugin proof on the base package's clean seat.** `plugin_proof.py` finds the base skill package's installed
  copy and runs its `clean_seat.py` and `plugin_check.py`, keeping only its own install checks, its pre-check and its
  grade; a session's seat takes the base package at 0.2.1 or newer, the first whose seat keeps the plugin's own tool
  servers; its structure check reads the published bytes against `workspace/releases/plugin-versions.json` (§16).
- **The base package by a version range.** `plugin.json` names `{"name": "paia-base-kit", "version": ">=0.2.0"}`,
  and the marketplace lists it as a `url` source at its HTTPS address, since Claude Code reads a `github` source's
  tags over SSH (§16).
- **Two defects found at the baseline, each fixed with its test:** the detectors read a `.gitkeep` in
  `.claude/skills/` as a skill folder; `slot.find_binding` read the home folder's `.claude/` as a project's binding.
- **A release's version never overwrites a dependency's range.** `set_version.py` moves only the plugin's own
  version in `plugin.json`, and `check_versions.py` refuses a dependency named otherwise than `DESIGN.md` §16
  states — this release's own version line had written `0.7.0` over the base package's range, which its review found.
- **A choice point is found by one rule.** `sccc.choice_node` is how the compiler resolves a choice step and how an
  AIOS reads its options (`Aios.options`): a node of any tree under the folder, its options named as the tree names
  them, never a materialized folder's coordinate-prefixed name; and a step whose skill lives only in a tree resolves to
  its node, the package winning wherever there is one — this release's review found the two disagreeing (§5 · §8).
- **No folder above the home is a project's binding**: `slot.find_binding` skips the home folder and every folder above
  it, as it skipped the home's own `.claude/`.
- **The contribution gate runs on the standard library alone.** `contribute.yml` runs the base branch's `registry.py`
  by its path, with no install, so no outage of a package index can fail it (§15).
- **The design names what 0.7.0 added** — `aios.py`, `tree.py` and their tests — and a new phase, **P13**, holds the
  rest of the code the design does not yet name: the coverage gate counts 158 of 233 files (§0, rule 26).
- **The launcher test** puts its own interpreter's `bin` on `PATH`, so the record is carried by this tree's
  `chaincompiler` whatever the caller's `PATH` holds.
- Suite: 484 passed in `pytest packages`.

### v0.6.1 — 2026-11-30

- **The plugin proof gives its session the plugin and its dependency.** v0.6.0's own plugin proof found that a
  session handed only the plugin's installed copy loads no plugin: Claude Code refuses a plugin given by its folder
  whose dependency is not loaded beside it. An install from the marketplace brings both and was unaffected; the
  proof's runner now passes the base skill package's installed copy too (§16).
- Suite: 455 passed in `pytest packages`.

### v0.6.0 — 2026-11-30

Every open item of the backlog, closed or moved to the project it is about.

- **The dev skills are one tree.** The eight skills an agent developing this repository uses are materialized into
  `cc-skills/tree/` under one root by `scripts/build_dev_skills.py`, from the four dev-only skills in
  `cc-skills/src/` and four shipped skills; `.claude/skills/` holds one skill, the entry that names the root. The
  release check rebuilds the tree and names any file that is not what its sources make (§10 · §17).
- **The plugin installs the base skill package.** `plugin.json` names `paia-base-kit` as a dependency and the
  plugin's own marketplace file lists it at its public repository, so one install brings both; the plugin proof
  checks the dependency installed and enabled (§16).
- **The plugin has an icon** — an attention chain, two foci and the held focus (`assets/icon.png`).
- **The persona pack's grades are checkable from a release.** `packages/personapack/evidence/` holds what stands
  behind the two personas tested with a live model, and the package's own test what stands behind the forge grade.
  ParamitaReader moves from `tested-with-receipt` to `proven-in-forge`: no record of its tested run was kept (§6).
- **GlyphSteer's dense regime, measured on real text.** on 13,054 reviews of 232 products from Amazon Fine Food Reviews (926 queries; the annotation each review's own star rating, so a perfect annotator; the model `paraphrase-multilingual-MiniLM-L12-v2`), MRR is 0.410 with no glyph, 0.416 with the facet said in words, 0.413 with the glyph on both sides, 0.411 at best under the anchor reshape (`reshape w=1`) and 0.068 at `reshape w=8`, where the facet outranks the topic; ranking only the documents annotated with the facet gives 0.608. The glyph's direction in an embedding space is
  real and too weak to steer a ranking; the annotation used as a filter does the steering (§11).
- **`agent-prompt-engineering` 0.2.1 is required**, whose skill writer quotes and escapes a description, so a
  description holding a colon and a space makes frontmatter that parses (§4).
- **`chaincompiler done show` exits 0 when a project carries no check**: it prints that there is none. `done check`
  still exits 2 there (§8).
- **Tree search for composing chains and the GlyphSteer paper are held ideas**, each with what reopens it (§22). The
  backlog holds no open task, and every phase of the roadmap is done.
- Suite: 455 passed in `pytest packages`.

### v0.5.1 — 2026-11-29

What v0.5.0's own proofs found, and what the agent built on ChainCompiler needed of it.

- **A minted agent is a sibling.** `chaincompiler gba mint <root> <name> -a …` (`spawn_sibling`) makes an agent of its
  own in the folder beside its minter — its own role, loop, chains, index and `kb/` — and places one route to it in
  the minter's tree. `gba construct` keeps growing an agent's own chains (§8).
- **Minting is granted.** The mint refuses an agent that was not granted it. The grant is goldenreq's fifth kind,
  `mint-grant`: a person files the request (`goldenreq file mint-grant <agent's folder> --requester <who>`) and
  accepts it under another name, and the grant is a file beside the agent's folder, where a seated agent cannot
  write. A minted sibling is made without the grant (§8 · §9).
- **Done is a check.** `chaincompiler done set <project> -- <command>` keeps one command whose exit 0 means the task
  in that project is finished; `done check` runs it, and `chaincompiler agent call` runs it once the agent has ended,
  reports `done`, and exits 1 when it fails (§8 · §20).
- **A seat can load the build tool.** `chaincompiler agent seat <folder> --build-tool` registers the building half of
  the self-interpreter for that agent's sessions, with no other tool server; its tools run outside the sandbox the
  agent's commands run in, so it is off unless asked for (§14 · §20).
- **`gba search` prints the file to open** under each hit, relative to the agent's folder, and the default rule blocks
  say to open it with the Read tool, never `cat`. **`gba check` names every body edited by hand**, which it counted
  and did not print (§8).
- **The usage hook finds the session's own configuration folder** from the transcript the event names, and the plugin
  proof keeps its usage log in its seat and grades it (§16).
- **The public checks run on `main` and on pull requests**, no longer on every push, so the publisher can tag a
  release (§19).
- Suite: 446 passed in `pytest packages`.

### v0.5.0 — 2026-11-29

Everything code could reach of what the design marked owed or not built, in one release, on SkillTree 1.0.

- **SkillTree 1.0 is required** by every package that uses it (`agent-skilltree>=1.0.0`). Its search reads any query
  and it writes a tree's descriptions as quoted YAML, so both defects the design carried for it are closed (§10).
- **`gba check` compares every body with its source.** The manifest's tree is materialized again into a scratch folder
  and every node's `SKILL.md` compared byte for byte; a body edited by hand inside the tree is listed (§8).
- **A rebuild keeps the agent's folders in place.** The tree is materialized beside the agent and merged in, so a shell
  standing in the agent's folder, or in a branch of its tree, keeps its working directory across `gba construct` (§8).
- **The record names an agent by its domain**, and by its folder's name only when it has none (§7).
- **bigdog's exported rule scope carries no time**, so two builds of the same inputs are the same bytes; `rulecatcher
  import-scope` reads an undated decision as the oldest (§16 · §3).
- **A skill chain's step resolves to its package**, never to the organizing tree's copy of it (§5).
- **A merged snapshot leaves each rule at its latest decision's status**, so a rule's status and history agree (§3).
- **A strict language pins its words.** Measured on every corpus under `packages/accc/examples`, rulecatcher adopts no
  token rule that pins a focus, so a strict language's gate refuses every word its examples do not hold. The
  constructors (`construct_language`, `roll_up_algebra`, and so `make_gba` and `gba construct`) forge strict by
  default; `accc.forge` and `chaincompiler.forge` stay shape-only unless asked (§3 · §4 · §7).
- **The base imports nothing from beside the tiers.** The glyph-persona front end is `chainaios.persona` (it was
  `chaincompiler.persona`; the `chaincompiler persona` command is unchanged), which ends the lazy import cycle with
  GlyphSteer, and the import contract now holds every package, lazy imports included (§2).
- **A persona's `⚙️` workflow is walked.** `chainaios.persona.Workflow` follows the steps' loop and terminal step, and
  `chaincompiler persona-step <folder>` keeps a walk between an agent's turns (§7).
- **Every CoR of a persona bundle is seated.** `personacc.seat` returns the further ones as `seats`, and
  `make_gba(seats=)` seats each as a branch of its own (§6 · §8).
- **goldenreq's last two effects**: `rule-adopt` adopts the named rules through rulecatcher, and `template-promote`
  copies a skill folder into the canonical set with its index (§9).
- **The Skill OS.** The plugin carries a usage hook (each skill opened is logged), two commands (`/improve-skills`,
  `/skill-dashboard`) and the `skill-improver` agent, which works the open reports. `ccmarket` gains `usage`,
  `dashboard` and `check-metadata` (§15 · §16).
- **The archetype compiler's specification is in its folder**: `packages/archetype/ARCHETYPE-COMPILER.md` and its
  correspondence map, holding the compiler's own theory (§12).
- **The public repository runs the checks** on every push and pull request (`.github/workflows/checks.yml`), and every
  action its workflows use runs on Node 24 (§19).
- `dietc`'s command line says the nutrition agent is the front end and these are its tools.
- Suite: 419 passed in `pytest packages`.

### v0.4.2 — 2026-11-29
- **Every chain an agent starts with carries the name given to it.** `chaincompiler gba new` could not name the chains
  it was given: it called the first one `<domain>-attention`, so an agent that wanted its chains under their own names
  made them again with `gba construct`, and the first chain stood in the tree twice (measured in two of three
  CompiloApe sessions on v0.4.1; the third deleted the agent and made it again). An atom is now written
  `<name>=<chain>` — `-a 'read-change=[Diff] ⇒ [Risk] ⇒ |Understood|'`, one `-a` per chain — and is made once, under
  that name; a chain written alone keeps the name it had. `make_gba`, `construct_into`, `gba hba`, `cog new` and
  `gba construct` read names the same way (`chainaios.gba.named_atoms`).
- A name given twice, a name the agent already holds — every chain and persona of an agent is one folder beside it,
  so a second of one name would overwrite the first — and a name that cannot be read are each refused with the
  reason, before anything is made.
- Suite: 372 passed in `pytest packages` — 7 new, in `packages/chainaios/tests/test_gba.py`.

### v0.4.1 — 2026-11-29
- **Every agent a seated agent makes is on its user's record.** A seated agent's commands may write only in its own
  folder and the project it was given, so the record of made agents — which sits in the user's configuration folder —
  was out of its reach: `chaincompiler gba new`, run by a seated agent, exited 1 after it had made the agent (measured
  with CompiloApe on v0.4.0). The slot's launcher now names the record as `kb/made-agents.json` in the agent's own
  folder while it runs, and carries its rows into the user's record when the run ends; the call carries them too, and
  its report names the agents made (`agents_made`). `chaincompiler agent record <file>` is the command that carries.
- **A record that cannot be written never fails a make.** `make_gba` reports whether its row was recorded
  (`report["recorded"]`, `report["record_error"]`) instead of raising after the agent is made, and `gba new` says so.
- **The launcher outlives the agent it starts**, so that it can carry the record: an interrupt, a hang-up or a request
  to end reaches the agent itself and the launcher waits for it, and a call past its timeout returns once the agent's
  whole process group is gone. A record file another program wrote is read as data: anything that is not a list of
  rows naming a folder is left out.
- Suite: 365 passed in `pytest packages` — 6 new, `packages/chainaios/tests/test_made_agents_reach_the_record.py`.

### v0.4.0 — 2026-11-29
- **The code brought to the design** (`DESIGN.md` §21): everything the design states that the program did not yet do, in
  one version.
- **The marketplace's code is ChainCompiler's own.** A new package, `chaincompiler-market` (import `ccmarket`, command
  `ccmarket`), holds the exchange, the reports queue, the registry and its federation, which SkillTree held until its
  0.5.0. Four faults are fixed as they land: publishing writes the one registry document, never a second local list;
  a child registry's parent is checked by name; `ccmarket exchange validate` exits 1 on an error; a YAML manifest's
  PyYAML is declared. The registry takes the five kinds an instance makes — an AIOS, a skillchain, a chain of
  reasoning, an attention chain, a syntax (§15).
- **ChainCompiler teaches SkillTree its kinds.** `chainaios` registers five detectors under SkillTree's entry-point
  group, so a tree beside an AIOS, a skillchain, a chain of reasoning, an attention chain or a folder of example chains
  lists each in a table of its own, and an AIOS that lacks a chain of reasoning, an attention chain or a skillchain is
  told what is missing and how it is made. Every package requires `agent-skilltree>=0.5.0` (§10).
- **The self-interpreter is two tools.** `si-server`, which the plugin registers, is the navigator: walk, list, read
  and search a tree, and `si_aioses`, the record of every agent made on the machine, which `make_gba` writes.
  `si-build-server` is the build tool — `si_interpret`, `si_tree_to_mcp`, `si_scaffold_repo` — for the maker agent's
  sessions; the plugin no longer registers it for its installer (§14 · §16).
- **A stamped instance carries ChainCompiler.** `scaffold_repo` pins `chaincompiler-si` at the release, registers both
  servers through uv, writes a launcher that finds its tree from where the folder sits and fails with an error when
  the tree is gone, and registers the instance in a parent registry on disk (§14).
- **An instance publishes what it makes.** Every agent `make_gba` makes keeps a `registry.json` of its own, listing
  itself and each chain it holds, an entry keeping its trust across rebuilds (§15).
- **The agent slot is general.** `chaincompiler agent seat <folder>` writes any made agent's launcher and settings
  beside it and records its binding; `chaincompiler agent call "<task>"` hands a bound agent a task and returns what
  it made (§20).
- **Every maker opens the base first.** The eight capability skills open the base skill package's
  `understand-something` before they make anything, where that package is installed (§0). The plugin names no
  dependency on it yet: Claude Code refuses to load a plugin whose dependency no install list supplies, and the base
  skill package is in none.
- **The chapter rung is gone.** `packages/skill2framework`, its chain and its six skills leave this folder for
  SkillTome, which takes them from this repository's history (§13).
- Suite: 359 passed in `pytest packages`, 112 in `scripts/tests`, 2 in `examples/nutrition`; `run_all.py` and
  `bandit_self.py` all ✓; `lint-imports` kept.

### v0.3.6 — 2026-11-10
- **The self-interpreter states the release as its version.** With no version of its own, the server answered
  `initialize` with the version of the `fastmcp` it runs on, so `server/initialize.json`, the plugin's stored copy of
  that answer, named `fastmcp` 4.1.7. `fastmcp` 4.1.8 reached PyPI during v0.3.5's uploads, so an install of v0.3.5 from
  PyPI, and a clean clone of its public repository, failed `test_the_stored_answers_are_the_real_servers_own`. The
  server now states the release (`si.__version__`), the version the launcher already answered Claude Code with, so a
  `fastmcp` release no longer changes the stored answer. `set_version.py` writes it and `check_versions.py` refuses a
  stored version other than the release (DESIGN §16).
- Suite: 325 passed in `pytest packages`, 112 in `scripts/tests` (109 and 3 skipped in a clone of the public
  repository, where the publish dry run's three tests have no source home's publisher beside them), 2 in
  `examples/nutrition`; every package moves to 0.3.6.

### v0.3.5 — 2026-11-10
- **The absorber is the one publisher.** The source home's two GitHub workflows that mirrored this folder to the
  public repository on a merge, `publish-on-main.yml` and `publish-subdir.yml`, are deleted. The folder is now mirrored
  after each merge by the source home's absorber, which runs every fifteen minutes on the author's own machine from a job
  file on the OM daemon's calendar (DESIGN §18 · scalable-publishing `DESIGN.md` §1 · §2).
- **A GitHub tag per release.** The absorber tags the publish commit `v<version>`, the version `plugin.json` states,
  and never moves a tag it holds. Until this release the public repository held no tags (DESIGN §18).
- **A merge into the folder that is not a release publishes nothing.** On Nov 9 three manual dispatches mirrored the
  folder at a commit that carried a README fix and no new changelog version, so the public `deploy-site` has failed
  since then on that publish commit. ChainCompiler's unit is now `release_per_publish`: the absorber publishes the
  folder only once its version differs from the one the public repository holds, read at the commit the
  repository's newest publish names, and otherwise fails its run, publishing nothing (DESIGN §18).
- **The plugin is in the `sancrev-marketplace` catalog**, beside doc-mirror, promptworld and skilltree. DESIGN §18 now
  states PyPI's line through every release merged after v0.3.1, and the README's repo layout names `skill2framework/`.
- **The release flow follows the publisher.** Its publish stage is the absorber's run. Its unit-selection proof runs
  the absorber's own dry run against the real public repositories, which must name this release's tag and refuse
  nothing. Its last stage reads the tag. `server/initialize.json` names `fastmcp` 4.1.7, the newest release within
  `si`'s bound.
- Suite: 324 passed in `pytest packages`, 110 in `scripts/tests` (107 and 3 skipped in a clone of the public
  repository, where the publish dry run's three tests have no source home's publisher beside them), 2 in
  `examples/nutrition`; every package moves to 0.3.5.

### v0.3.4 — 2026-10-29
- **The install from PyPI waits until no cache can still serve pip or uv a copy from before the upload.** v0.3.3's first
  install from PyPI, about five minutes after its uploads, found no `chaincompiler-si==0.3.3`, though
  `scripts/upload_release.py --whole` had just read every package listed by PyPI's simple index. PyPI serves the simple
  index through a cache for up to 600 s and keeps its HTML page and the JSON form pip and uv ask for first apart
  (`Vary: Accept`): `--whole` read the HTML page, pip the JSON form. `--whole` now reads both forms, and waits until every
  package was uploaded longer ago than the index's `cache-control` max-age, the upload time read from the version's JSON;
  its tests stand up a PyPI whose JSON form trails its HTML page and a reading 281 s after an upload, each failing on
  v0.3.3's reader. v0.3.3's install from PyPI, run again 26 minutes after the upload, passed (the goal
  `chaincompiler-distribution-whole`'s C26 proof; DESIGN §18 · scalable-publishing `DESIGN.md` §4).
- **What PyPI's pages say after an upload, as measured.** v0.3.3's fifteen were named by each version's JSON and by the
  HTML pages within 72 s of each upload, in no fixed order — contrary to v0.3.3's entry, DESIGN §18 and
  scalable-publishing's `DESIGN.md` §4, which said the version's JSON names a release at once and the others minutes
  later; a version's JSON read 404 in those seconds is read again before it is uploaded again, and `--whole`'s exit 4
  says so (DESIGN §18).
- Suite: 324 passed in `pytest packages`, 110 in `scripts/tests` (107 and 3 skipped in a clone of the public
  repository, where the publish dry run's three tests have no source home's publisher beside them), 2 in
  `examples/nutrition`; every package moves to 0.3.4.

### v0.3.3 — 2026-10-29
- **P10 Distribution is done.** The plugin installs and works on a new machine from PyPI alone: at v0.3.2, PyPI holds
  all fifteen packages, a fresh environment installs them from PyPI with every check passing against that install, and
  the plugin proof passes — installed signed out into an empty configuration, then a session at a clean seat on an
  empty uv cache that connects the self-interpreter, gets `2` from it, and packages a skill through a capability's uv
  line (DESIGN §16 · §18).
- **Stage 1 reads PyPI where it answers first.** Right after an upload, each version's own JSON holds it at once, while
  the project's JSON and the simple index pip and uv read list it minutes later — v0.3.2's project JSON, read 28 s after
  the upload driver's last upload landed, named the new version for 9 of 15 (the goal `chaincompiler-distribution-whole`'s
  C26 proof holds the reading). `scripts/upload_release.py --whole`
  reads each version's JSON and the simple index, never the project's JSON, and the release flow's stage 1 waits on it
  before the install from PyPI starts; its tests stand up a PyPI whose project JSON trails, which a reader of the
  project's JSON fails (DESIGN §18 · scalable-publishing `DESIGN.md` §4).
- **The release check.** `scripts/release_check.py` runs a release's own checks on its tip, in one command, before its
  PR is opened: the generated files regenerated in a copy and compared, the frontmatter of every `SKILL.md`, the greps
  for every reading the release replaced and for a machine path, the publish dry run into a local bare copy of the
  public repository, and the tee probe of the plugin's launcher through Claude Code — each finding named, each kind
  planted in its tests (DESIGN §17).
- **The plugin proof records the seconds from the session's start to the server's answer**, as DESIGN §16 asks, where
  it recorded only each call's own wait; the session's init event carries no timestamp, so `run` writes the start
  beside the transcript, and the grade names which start it measured from. v0.3.2's cold seat, graded again: at least
  39.8 s, from its first timestamped event since that run recorded no start, 25.5 s of it the call's own wait while uv
  installed the server (the goal's C13 proof).
- **Every working copy of a shipped skill is a file of its own.** `.claude/skills/report-missed-skill` was a link to the
  shipped skill's folder, which the version gate's walks never entered; it is a copy, and `check_versions.py` refuses
  a copy reached through a linked folder (DESIGN §16).
- **Both manifests list what `skills/` holds**: `marketplace.json` now names `glyphsteer-dense` and the two style
  chain systems, each with its parts and its tree, as `plugin.json` does.
- **DESIGN §2 states the whole import graph** — what the packages beside the tiers import, as the stack's §4 draws it
  from the AST walk.
- Suite: 324 passed in `pytest packages`, 108 in `scripts/tests` (105 and 3 skipped in a clone of the public
  repository, where the publish dry run's three tests have no source home's publisher beside them), 2 in
  `examples/nutrition`; every package moves to 0.3.3.

### v0.3.2 — 2026-10-28
- **The plugin's server connects on a new machine.** Claude Code gives an MCP server thirty seconds to answer, and a
  plugin cannot give it longer. The plugin launched its self-interpreter straight through `uvx`, and on a machine whose
  uv cache was empty that server answered 75.5 s after it started — uv installing its 75 packages, then the first
  import of them all — so v0.3.1's plugin proof, a first session at a clean seat, had no server. `.mcp.json` now runs
  `server/launch.py`, a launcher that needs nothing but the standard library: it answers `initialize`, `tools/list` and
  `ping` at once — in 0.4–2.6 s on an empty cache, 12.3 s where uv must also download a Python — as the real server
  would (its newest protocol version for a newer request, its tools as the one capability), refuses the
  `server/discover` probe a newer Claude Code opens with so it goes straight to `initialize`, starts `si-server` behind
  it through `uv tool run --compile-bytecode`, and once that server answers passes every message through unchanged, as
  bytes, written to the server by one thread in the order it came. A tool call made before then waits for it, and
  every request the launcher cannot deliver — the server ended first, the client closed first, the server's input
  refused it — is answered with an error naming why. Its stored answers, `server/initialize.json` and
  `server/tools.json`, are written from the real server by `scripts/build_server_tools.py`, whose `--check` refuses a
  stale one, and `si` bounds `fastmcp` to the major they were written under (`>=4.1,<5`); `scripts/uvline.py`'s
  `server_launch` is the one wording of the launch, and `check_versions.py` refuses the old one. Measured through
  Claude Code with the real server held back 40 s: `server/discover` refused at 0.00 s, `initialize` answered at
  0.05 s, the call answered `2` once the server was up (DESIGN §14 · §16 · §17).
- **The plugin proof reads a server still connecting.** A session's start lists a server Claude Code is still
  connecting as `pending`; the grader counts it connected when the session is then offered or answered one of its
  tools, and not when Claude Code's own note, in a tool search's result, says it failed to connect — never when the
  session only read the plugin's README, which carries the same words. Connected proves the launcher; the server
  behind it is proven by its tool's answer, whose wait the grade records. v0.3.1's transcript grades as the failure it
  was, and a session with this tree's plugin on an empty cache, which called `si_interpret` and got `2` after 87.8 s of
  uv installing the server, as connected (DESIGN §16).
- **The records of v0.3.1, and PyPI's measured behaviour, in the release flow.** DESIGN §18 states PyPI's state —
  all fifteen at v0.3.1, v0.3.0 short of `framework` — and the backlog and roadmap tick the fifteen's upload; the
  release flow starts the install from PyPI only once PyPI's simple index, which pip reads and which trails its JSON by
  a minute or more, lists all fifteen (v0.3.1's first install from PyPI failed on exactly that), and regenerates and
  checks the launcher's stored answers, and holds the launcher to being a pipe (DESIGN §18 · the release flow).
- Suite: 324 passed in `pytest packages`, 70 in `scripts/tests`; every package moves to 0.3.2.

### v0.3.1 — 2026-10-28
- **The upload in dependency order.** `scripts/upload_release.py` uploads the fifteen from a clone of the public
  repository at the publish commit, in three tiers — the self-interpreter's closure, the packages the shipped skills'
  uv lines name, the rest — each in dependency order, and a package only once PyPI holds every sibling it requires, so
  no package on PyPI names a sibling PyPI lacks. PyPI creates four new projects a day for one account and one address;
  after its `429` the driver tries no new name, a held project's version still uploads, and the next day's run resumes
  from PyPI's state (DESIGN §17 · §18). scalable-publishing's `publish_package.sh` decides only on PyPI's 404 and
  refuses when PyPI gives no answer.
- **Each package's page on PyPI.** Every build file declares its folder's `README.md` as `readme` and the MIT license
  as `license = "MIT"`, under `setuptools>=77`; the eight packages that had no README get one, and the seven that had
  one say how to install from PyPI; every package folder carries the repository's `LICENSE`, which its wheel ships.
  `check_versions.py` refuses each (DESIGN §0 · §18).
- **`install.sh` installs `setuptools>=77` first**, the build backend every build file requires, because it builds the
  fifteen without isolation and a fresh environment carries none, or an older one.
- **Every personapack persona seats.** A move with no cue phrase is cued by its own name, so SamayaReviewer and
  ParamitaReader package and seat into a closed GBA, and `forge-cor`'s example runs; corcc's `Move` refuses a cue
  written as a bare string, naming the move, and the Bodhisattva's `Execute` move gets its comma back (DESIGN §5 · §6).
- **Every copy of a shipped skill is one.** `check_versions.py` refuses any `SKILL.md` under a `.claude/skills/` folder
  or a package's own folder that carries a shipped skill's name and differs from it; the glyphsteer package's own copy
  now equals the shipped `glyphsteer` skill, which gains its commands and their `uvx` line (DESIGN §16).
- **Every capability skill's Python block runs alone.** `forge-skillchain`'s example makes its two steps and names
  their distributions, and `bandit-chain-system`'s second block imports `chainaios`;
  `scripts/tests/test_skill_examples.py` pipes each block into `python3 -` in an empty folder (DESIGN §19).
- **The plugin proof's grader** requires the capability's own output — its name, kind and chain — and counts a write
  from Python to a `SKILL.md` as hand-written (DESIGN §16). The release flow carries the upload's order and quota, the
  build backend, the same-name copies and the blocks run alone.
- **The chapter rung is `skill2framework`.** PyPI does not allow the name `framework` — its upload answered
  `400 Bad Request` — so v0.3.0 holds fourteen of the fifteen on PyPI, and v0.3.0's four chapter-rung skills name a
  distribution no index holds. The package takes its chain's name: its folder, its distribution and its import are
  `skill2framework`, and the four skills' imports, operations and uv lines, the recompiled rollup, `install.sh`, the
  plugin proof, the release flow, the stack and the orientation skill name it; `framework` was the one name in the
  release no one could install (DESIGN §2 · §13 · §18).
- **PyPI's quota and refusals, as measured.** The four new projects are four in any 86,400 seconds, counted from the
  creations themselves (`q=4;w=86400`), so a next run starts at least a day after the last creation of the one before,
  never at a fixed hour; a `400` on a new name whose build passed `twine check` is PyPI refusing the name, renamed in the
  next release. The next release merges once PyPI holds this one whole or short only of such a name, so v0.3.1 merges
  over v0.3.0's missing `framework`. While GitHub Actions starts no job, the release flow's publish runs by hand with the
  workflow's own `publish_unit.sh` (DESIGN §18 · the release flow).
- Suite: 324 passed in `pytest packages`, 51 in `scripts/tests`; every package moves to 0.3.1.

### v0.3.0 — 2026-10-24
- **One version line.** The release version is every package's version, every `__version__`, the plugin's version
  in both manifests, `.mcp.json`'s pin and every uv line; every dependency among the fifteen, an optional extra's
  included, is pinned `==` to it, so one pinned distribution brings the whole release. `scripts/set_version.py` writes
  it; `scripts/check_versions.py` refuses a line that differs, a sibling not pinned, an undeclared import, a skill
  without its uv line and a copy that differs, and `scripts/tests/test_check_versions.py` plants each refusal (DESIGN
  §18). The line starts here, above everything the three old lines held (the plugin was at 0.2.4).
- **The plugin's Python comes from PyPI through uv.** `.mcp.json` launches `uvx --from chaincompiler-si==0.3.0
  si-server`; the sixteen shipped skills that run package code, and bigdog's grade ladder, each state their uv line
  before their first code block, in `scripts/uvline.py`'s words, naming every distribution their code reaches — the
  eight capability skills and the grade ladder from their generators — and every step that needs the source says it
  needs a clone. uv is the
  plugin's one prerequisite (DESIGN §16).
- **The GBA's `bandit-chain-system` skill is `chainaios` package data**, read through `importlib.resources`, so a GBA
  made from an installed wheel carries it; it shipped without it, silently, before. Every copy equals it, the two
  personas' GBAs re-applied (DESIGN §8).
- **The build files declare what their source imports**: `chainaios` declares `agent-skilltree` and the extra
  `legend` (glyphsteer), `chaincompiler` the extra `persona` (glyphsteer) and APE at `>=0.2.0`, and `glyphsteer`'s
  `grammar` extra brings `chaincompiler`; the stack's import graph is drawn from the same AST walk (DESIGN §18).
- **Tests reach the installed package.** The nutrition test finds its fixtures from its own file, and rulecatcher's
  `conftest.py`, which put the clone's `src/` first on `sys.path`, is gone; `scripts/whereimport.py` prints where each
  package resolved inside a test session (DESIGN §19).
- **The plugin proof**, `scripts/plugin_proof.py` with `scripts/plugin-proof-task.md`: a signed-out install from the
  marketplace into an empty configuration at a clean seat, then a headless session there, graded from its transcript
  and files, with its grader's negative controls in `scripts/tests/test_plugin_proof.py` (DESIGN §16). The fifteen
  become units of the publishing manifest, `chaincompiler-pkg-<folder>`, built from the public repository at the
  publish commit and uploaded after the merge (DESIGN §18, scalable-publishing DESIGN §4). The release flow carries
  every new stage. The marketplace manifest carries a marketplace description, so `claude plugin validate --strict .`
  passes on the marketplace as on the manifest and the skills.
- Suite: 313 passed in `pytest packages`, 24 in `scripts/tests`; every package moves to 0.3.0.

### v0.1.67 — 2026-10-24
- **The design of distribution is written: the plugin installs and works anywhere.** `DESIGN.md` §16 states how a
  plugin install gets its Python — from PyPI, through uv, pinned to the release: `.mcp.json` launching
  `uvx --from chaincompiler-si==<release> si-server`, and every shipped skill naming the uv line that runs its Python
  or its command — and the plugin proof, `scripts/plugin_proof.py`: a signed-out install into an empty configuration
  from the marketplace, then a headless session with that cached copy as its only addition, graded from its transcript
  and files. §18 states one version line (the release version in every package, both plugin manifests and every pin,
  dependencies among the fifteen pinned exactly, starting at v0.3.0, written by `scripts/set_version.py` and checked
  by `scripts/check_versions.py`) and the fifteen's road to PyPI (each a publishing-manifest unit, built from the public
  repository at the release's publish commit and uploaded right after it, proven from wheels before the merge, every
  check run against an install whose packages resolve into it). §8 states where the GBA's `bandit-chain-system` skill
  will live (`chainaios` package data). All of it is ASPIRATIONAL until built.
- Three defects that a PyPI install would expose are named as owed: the build files do not declare everything their
  source imports (`chainaios` → `skilltree`, `glyphsteer`; `chaincompiler` → `glyphsteer`; `glyphsteer[grammar]` →
  `chaincompiler`) (§18); the nutrition test finds its fixtures beside dietc's installed module (§19); and
  rulecatcher's `conftest.py` puts the clone's `src/` first on `sys.path`, so its suite cannot test an installed copy
  (§19).
- The release flow's unit-selection check runs `generate_publish_paths.py` with `--workflow`; without it, the check
  printed the paths and checked nothing.
- The roadmap gains **P10 Distribution**, which takes P7's "one-command install / distribute" item; its tasks are in
  `BACKLOG.md` under P10, the five open ones moved there from P7 and the cross-cutting list. `ROADMAP.md` now mirrors
  P9 and P10, and the stack draws the uv launch, the version line, the plugin proof and PyPI.
- Only text changed — no logic; no package and no plugin payload changed; suite: 313 passed.

### v0.1.66 — 2026-10-24
- **glyphsteer says how to install it from its folder, and its documents state its dense layer as built.** Its
  component rule, its own skill, its grammar's docstring and error, its dense backends' docstring and errors, and its
  magnitude probe all named `pip install glyphsteer` or an extra of it, a name nothing publishes (`DESIGN.md` §18).
  Each now names what is meant: the package installed from its folder (`pip install -e packages/glyphsteer`), the
  runtime a missing backend needs (`fastembed`, the `dense` extra; `sentence-transformers`, the `st` extra), or
  ChainCompiler's `./install.sh` for the grammar's engine.
- `implementation_plan.md` §4 states the build file's real extras, the dense layer's three backends (the sidecar,
  fastembed, sentence-transformers) and its default model, the index's five columns (`body` the clean text, `code` the
  tags, `glyphs` the code returned for display), and the eval functions' real signatures, the dense arm of Q4 marked
  aspirational; its status counts 53 tests. The README's `[dense]` extra adds fastembed, not sentence-transformers;
  the flows rule and the component diagram name both local runtimes.
- Only text changed — no logic; suite: 313 passed. `glyphsteer` 0.1.2.

### v0.1.65 — 2026-10-24
- **The public repository's branches are closed.** Its pull requests #1 and #2 are closed, each with a comment naming
  v0.1.64's merge (`6aaa4e81b1`) and its publish (`ae9bf20697`). Its three branches are deleted: the two bug sweeps
  and the backup of its history from before the rewrite. Their whole history was kept in the source home first, as
  bundles in `not-unified/chaincompiler-internal`. `DESIGN.md` §18 owes nothing for them; the public repository holds
  `main` alone.
- `DESIGN.md` §18's debt of three version lines now says each package's version moves only in a release that changes
  that package; it had said the versions were never bumped.
- No code changed; suite: 313 passed.

### v0.1.64 — 2026-10-24
- **The public repository's two bug sweeps are home.** The fourteen defects its branches `fix/bug-sweep` (pull request
  #1) and `fix/confirmed-bug-sweep` (#2) found are fixed here, at every door the same input reaches, each with a
  regression test that fails without its fix; where the two fixed one defect two ways, the fix `DESIGN.md` states is
  kept. **honeyc:** the readable lens writes each relation back in the spelling it read (`-rel->`, `<rel-`, `<rel>`),
  and the spelling is no part of a term's identity, so a transform's id is what it was; a relation an author names
  `mediates` no longer crashes the triples and prose lenses, the emitters or `honeyc norm` (`normalize.is_mediation`
  tells it from an inferred mediator); `check` descends into assignments and transforms, and suggests the whole chain,
  in its source spelling, with the mediator bounded — what it suggests parses back to the chain's statements plus the
  bounding; the Prolog declares its base rules' predicates and closes `linked/2` with a visited list, so a false query
  fails, on a program with no equivalence too, and an open one enumerates every node. **dietc:** a safety field it does
  not know is kept as a note instead of crashing the load; the rune block writes the day's gaps, and each of its steps
  as a scope holding its chain, never `[Step]:Term`, which the grammar reads as a type; the rune writes its cap watch as
  a relation the grammar reads. **glyphsteer:** one matcher, the longest glyph first and never two that overlap, under
  every reader, so a glyph and its variant (`⚠`, `⚠️`) parse, strip and hide-check whole; `strip` removes the
  separator's space and repeats until nothing is left to remove; `to_honeyc` keeps the code's order; `merge` keeps the
  last author on a tag clash and every entry that clashes with nothing; `lint` refuses foreign content and names it; a
  query with no word finds nothing; the vacuous grade-sort test asserts the order. **The search doors:** `si_search`
  and `chaincompiler gba search` send SkillTree's search the query's words alone, so neither raises on a query with no
  word or on an operator word (`NOT`) — SkillTree's own search still does (owed upstream, `DESIGN.md` §10). **corcc:**
  the CoR directive has its verb ("a paragraph that performs, in order, N moves").
- **One reading of the notation.** honeyc's README `Core notation` table gives every marker the grammar defines its
  reading, an example and the triples it gives; `tests/test_readme_notation.py` checks every row against the code,
  every grammar marker against the table, and the README's core example against what it prints. `-rel->` and `<rel-`
  are two spellings of `rel(A, B)`.
- **Every committed CoR compiled again** through its generator — the two style chain systems, the two personas' GBA
  bodies, bigdog, and outside this folder CompiloApe's tower, agent-rts's WoomEngineer system, three host forks and the
  host template's three CoRs. Their generators' descriptions are colon-free, so every frontmatter parses. The plugin is
  0.2.4, since its payload changed; the shipped glyphsteer skill says `lint` refuses foreign content.
- **No distribution takes another project's PyPI name.** `accc`, `archetype` and `si` are distributed as
  `chaincompiler-accc`, `chaincompiler-archetype` and `chaincompiler-si`, `skillchain` as `skillchain-compiler`, and
  every build file names them so; import names are unchanged, and `install.sh` installs by folder as before
  (`DESIGN.md` §18). An environment `install.sh` built before keeps the old names' records — build it again. Owed, by
  the author's ruling: the fifteen published to PyPI under these names.
- **What the author keeps out of the public repository is folded home**, outside this folder: the steward package is
  its own project, and the internal design, the history of the public repository from before its rewrite and of its
  two bug-sweep branches, and the two files of that history held nowhere else are in `not-unified/chaincompiler-internal`
  (`DESIGN.md` §18). Owed: the three public branches closed.
- The sweeps' noted findings: rulecatcher's merged snapshot import can leave a rule's status and its history
  disagreeing — owed, `DESIGN.md` §3; `scripts/promote.py`'s path insertion was already gone; the tokenizer's dead
  branches are removed. Also owed and boarded: bigdog's build writes its build time into the scope it exports
  (`DESIGN.md` §16); SCCC can resolve a step to the organizing tree's node copy (`DESIGN.md` §5).
- Suite: 313 passed (`pytest packages`; 70 new). `honeyc` 0.1.1 · `glyphsteer` 0.1.1 · `corcc` 0.1.1 ·
  `chaincompiler-si` 0.1.1 · `chainaios` 0.1.2 · `rulecatcher` 0.1.2 · `chaincompiler-accc` 0.1.1 ·
  `chaincompiler-archetype` 0.1.1 · `skillchain-compiler` 0.1.2 · `personacc` 0.1.1 · `sccc` 0.1.1.

### v0.1.63 — 2026-10-24
- **The design says where the unpublished work lives, and what the public repository's branches still owe.**
  `DESIGN.md` §18: a branch of the public repository is never merged there — its work is ported to the source home and
  the branch closed; the folder holds only what publishes, and what the author keeps out of the public repository
  lives in the source home outside it — the steward package, which the release pass removed, as its own project, and
  the internal design and the history from before the public repository's rewrite beside it. Owed: the public
  repository's two bug sweeps (its pull requests #1 and #2: fixes, each with a regression test, for defects in honeyc,
  dietc, glyphsteer and corcc) and the backup of the history before the rewrite never reached the source home.
- **One reading of the notation.** `DESIGN.md` §3: each user's notation is that user's own configuration, and this
  repository's own states one reading of every marker its grammar defines — `A -rel-> B` and `A <rel- B` are two
  spellings of `rel(A, B)`, `A <rel> B` states it both ways, and the readable lens writes back the spelling it read.
  Owed: the README's table calls `<rel-` the reverse and gives no reading for `⟶` or `⟼`, and the readable lens writes
  both spellings as `<rel`, which does not parse.
- **Glyph matching.** `DESIGN.md` §11: a vocabulary may hold a glyph that is part of another; matching takes the
  longest glyph first and never two that overlap. Owed: it matches by substring today.
- `DESIGN.md` §0: a question only the author can answer is a `BACKLOG.md` task marked as the author's call.
  `BACKLOG.md`: five tasks for that work, and a P8 section with its open roadmap item. No code changed; suite: 243
  passed.

### v0.1.62 — 2026-10-24
- **ChainCompiler's agent, CompiloApe, is built.** `DESIGN.md` §20 states its delivery as built: a persona of this package's operations (Forge → Gate → Package → Compose → Arrange → Validate → Place) seated by `make_gba` over five minted chains, its plugin's install wizard installing this package from a checkout through `./install.sh`, and a skill a host calls to hand the installed agent a task and get back what it made.
- **The GBA's default rule blocks are public: `chainaios.default_rule_blocks(domain)`.** `rule_blocks=` replaces the four defaults (the loop, the law, the reward record, self-expansion), so an agent adding a block of its own extends them — `{**default_rule_blocks(domain), "<its own>.md": …}` — and every rebuild writes all of them again. The HBA and the nutrition example use it in place of the private `_rule_blocks`.
- **`chaincompiler gba check <root>`** (`chainaios.check_gba`) reads `closed` again on disk at any time: every body the manifest names present; the materialized tree (`skilltree.json`) having the manifest's shape and validating with zero violations; every `SKILL.md` in the folder a node of that tree or the `bandit-chain-system` copy, so a skill written into it by hand is listed as unlisted and the GBA is not closed; every `SKILL.md`'s frontmatter parsing. It exits non-zero when any fails. An agent made inside the folder is checked on its own. `make_gba` reported `closed` only once, at creation.
- **A compiled skillchain no longer carries its compile date**, so one sequence compiled on two days gives the same bytes. The five committed rollups that carried one — the two style chain systems, `skill2framework`, and the roots of the two personas — are compiled again without it, and the personas re-applied; the plugin is 0.2.3, since three of them are in its payload.
- Found and owed (`DESIGN.md` §8, `BACKLOG.md`): a rebuild deletes and rewrites the root folder, so a shell standing in it loses its working directory; and `gba check` does not compare a materialized body with its source.
- Suite: 243 passed (`pytest packages`; three new `chainaios` tests: the defaults extended and kept across a rebuild, the check refusing a missing body and a broken frontmatter, and the check refusing a skill outside the tree and a tree that is not the manifest). `chainaios` 0.1.1 · `skillchain-compiler` 0.1.1.

### v0.1.61 — 2026-10-24
- **ChainCompiler's agent is CompiloApe.** `DESIGN.md` §20 now names CompiloApe (`base/compiloape` in the source home) as ChainCompiler's own agent — a separate project and a plugin of its own that depends on this one, climbing SkillTome's agent ladder through these doors — and states how a host Claude makes use of it: through a skill its plugin carries, which hands the installed agent a task and returns what it made, never seating the agent's persona in the host. v0.1.60 had named the host AIOS.

### v0.1.60 — 2026-10-24
- **The design names ChainCompiler's agent and how it is delivered.** `DESIGN.md` §20: ChainCompiler's own agent is the host AIOS, a separate project and a plugin of its own that depends on this one. Its folder is forged through these doors (a persona of these operators seated into a GBA by `make_gba`, its chains minted by the chain compilers), and it climbs SkillTome's agent ladder — the folder, its agent definition, the launcher, that plugin, and the install wizard that teaches a base Claude to install all of it.

### v0.1.59 — 2026-10-23
- **A board, generated from the roadmap.** `scripts/update_site.py` now also writes `.claude/rules/chaincompiler_states.md`: one row per `roadmap.json` phase, its status marked across PLANNED → IN PROGRESS → DONE, each row pointing at `BACKLOG.md`. `roadmap.json` stays the one source; `deploy.yml`'s staleness check now covers the board as well as the site and the SVG, and also fails on a generated file that was never committed.
- **The design states how the plugin delivers an agent.** A plugin install loads no root `CLAUDE.md`, so the plugin carries none; an agent it delivers ships as an install skill whose resources hold the agent's `CLAUDE.md`, and whose script makes a new folder, named by whoever installs it, holding that `CLAUDE.md` and the rules and skills the agent needs (`DESIGN.md` §16, §20).
- **One stack file.** The component diagrams (`10-architecture-components.md`) and the sequence diagrams (`20-architecture-flows.md`) are one rule, `.claude/rules/21-architecture-diagrams.md`, a section per altitude, every diagram kept; the stack gains the project surface and the publish seam, so the release flow sits on the boxes it runs through.
- **How a release is cut is now a rule.** `.claude/rules/22-seq-chaincompiler-release.md`: edit only the source home, fix the generator rather than its output, regenerate every generated file (the board included), make every copy of a shipped skill one, cut one version everywhere a version lives, keep the backlog without deleting work, and prove the release on a clean install of what the publish pipeline would put in the public repository.

### v0.1.58 — 2026-10-23
- **The two personas' root skillchain packages are their originals.** v0.1.57 tracked a recovered `SKILL.md` for each root (`personas/.chainforge.src/dist/diagram-construction/`, `personas/.systemic-archive-narrator.src/dist/adam-curtis-narration-style/`), rebuilt from the body the committed tree carries; its frontmatter differed from the original, which a checkout holding the ignored original then overwrote. Each `SKILL.md` is now exactly what `skillchain` wrote — its name and description from the `chain.json` beside it, which is tracked too. `.gitignore` un-ignores only those two folders; every other `dist/` output stays ignored. Both personas rebuild byte for byte from a clean checkout.

### v0.1.57 — 2026-10-23
- **ChainCompiler has a design: [`DESIGN.md`](DESIGN.md).** One section per part, in dependency order — the one type, the layers, the engine, the base, the chain compilers, personas, the agent tier and its shapes, goldenization, organization, retrieval steering, the archetype compiler, the chapter rung, the self-interpreter, the marketplace, the plugin, the project surface, publishing, the tests, and the agent that knows ChainCompiler. No design document existed before, while the code cited one (`DESIGN.md §3, §10 stage 1`, …) and a `META-APE spec §3` that is not in this repo; every such citation now points at a section of `DESIGN.md`. `REBUILD-SPEC.md`, `FEDERATION.md` and `DIETC-AIOS-REBUILD.md` are marked reference detail for the sections that own them, and the README, the orientation skill and rules 00/01/02/10/20/22 agree with it — the component and package diagrams are redrawn from the real imports, including the one lazy import cycle (the base's `persona` ⇄ glyphsteer), now listed as owed.
- **Everything the agent tier generates agrees with the design.** Every GBA and HBA rule files a goldenization request (`goldenreq`) when a chain earns 🏆 twice — the generator had kept telling each agent to promote its own chains — and every generated instruction descends by Read, never `cat` (the GBA loop rule, the COG role and flow, the HBA select-agent, whose start path now names the real root `0-<domain>`); the `bandit-chain-system` skill in all four copies imports from `chainaios` and says the same; the two committed personas are regenerated from the fixed generator.
- **A GBA never rebuilds over a missing body.** `construct_into` and `_apply_tree` refuse when a gated body is missing, where they had silently written a stub and still validated clean; the two personas' root bodies are tracked (they sat in `.src/dist/`, ignored as `dist/`, so a clone lost them), and both personas rebuild byte for byte from a clean checkout.
- **The examples run again.** `examples/_all/run_all.py` — the everything example — and `bandit_self.py` called `construct_language` / `roll_up_algebra` / `hierarchicalize` on `chaincompiler`, which stopped exporting them when the agent tier moved to `chainaios`; the published `run_all.py` failed at stage 4. `examples/nutrition` imported `chaincompiler.gba` and predated the portable `gba.json`.
- **si:** a walk resolves each relative breadcrumb at its node's folder (SkillTree ≥0.4.0 writes them so; it had resolved them against the working directory and stopped one level down), and `read_skill` finds a skill in a coordinate-addressed tree (folders named `<coord>-<name>`). Each fix has a test that fails on the old code.
- **The plugin:** `skills/report-missed-skill` and its dev-surface twin were symlinks into `packages/skilltree/`, removed on 2026-06-27, so the plugin shipped a broken skill; restored byte-exact from this repo's history. Version 0.2.2 (the payload changed, and an installed plugin updates only when the version moves); its description lists what it ships. Every generated description is colon-free — the capability generator, the roll-up's tree descriptions and bigdog's build had each written one SkillTree or APE cannot quote — so all 113 `SKILL.md` parse, and each committed output equals what its generator writes.
- **BACKLOG and the rest:** the BACKLOG names every defect `DESIGN.md` marks owed; no home-relative path to the author's folders remains (personapack's provenance and receipts name the private repository, rule 02's evidence names a test project); `scripts/promote.py` imports SkillTree from the installed package; the `skilltree` dev skill is a copy of SkillTree's own.
- Suite: 240 passed (`pytest packages`); `examples/_all` 16/16, `bandit_self` 7/7, `examples/nutrition` 2/2 and the import contract kept — in a fresh environment built by `./install.sh`.

### v0.1.56 — 2026-10-23
- **A clean install now gets everything.** `install.sh` installs the packages with `--no-deps` and names their outside dependencies by hand; that list lacked `lark` and `pyyaml` (honeyc), `click` (every CLI) and `fastmcp` (the si MCP), so a clean clone in an empty environment could not import honeyc — 17 test modules failed to collect. Found by the first clean-install test of the published repo; every non-optional dependency the packages declare is now installed. The same test found three packages `install.sh` never listed — `personacc`, `personapack` and `goldenreq` — so they are installed too, and goldenreq's sixth test (which needs `personacc`) passes. The plugin description no longer asks for a separate `pip install fastmcp`.

### v0.1.55 — 2026-10-23
- **Every generated file is portable — no machine's path anywhere in the folder.** The generators were fixed, then their output re-made: `chainaios.gba` stores `gba.json`'s `skill_src` relative to the AIOS root (resolved back on read, so `construct_into` keeps building) and writes each lord's way UP as a path relative to its own folder; SkillTree ≥0.4.0 writes breadcrumbs relative to each node's folder and its manifest's `skill_src` relative to itself; `skills/bigdog/build.py` stores rulecatcher's evidence paths relative to the repo. The two persona AIOSes (`chainforge`, `systemic-archive-narrator`) were re-applied from their own sources through the fixed builder (0 violations, 18 and 17 skills indexed, lords intact), the two style trees relinked, bigdog rebuilt. A persona copied anywhere still validates; `skilltree relink --localize` writes absolute paths after an install.
- `agent-skilltree>=0.4.0` everywhere it is required (`install.sh`, `framework`, `chaincompiler`, `si`). The lord test checks the relative way UP and that it resolves; a new test checks `gba.json` names no machine's path and still reconstructs. Suite: 235 passed, 1 failing as before (`si`: the installed `mcp` lacks a name it imports).

### v0.1.54 — 2026-10-23
- **No person is named anywhere in the folder.** Every place that named the author (the changelog, BACKLOG, the mint dev-flow, the metaformal-self-test skill, two docstrings, the bigdog provenance lines) now says "the author". BACKLOG's forked-version-line item is ticked: one source home, published here with a version and a changelog entry per release; the mint dev-flow's topology row says the same.

### v0.1.53 — 2026-10-23
- **This monorepo is ChainCompiler's home; `sancovp/chaincompiler` is its published output.** The four glyphsteer architecture documents that existed only in the public repo (`packages/glyphsteer/.claude/rules/{00,10,20}-*.md` and `packages/glyphsteer/.claude/skills/glyphsteer/SKILL.md`) are ported in byte for byte, so the first publish from here removes nothing of value; `packages/glyphsteer/CLAUDE.md` says what the package is. Publishing waits on the universal scan: no person's name and no machine path anywhere in the folder.

### v0.1.52 — 2026-08-12
- **⭐ THE TREE IS A FOREST OF LORDS — rule 01's named upstream debt, closed.** A GBA sub-domain constructed with its **own** persona now carries its **own `CLAUDE.md` at its own dir**, so reading into that dir *seats you as that persona* instead of merely handing you a skill that describes it. `_node_dict` persists a `_lord` (name · blurb · moves) into `gba.json`; `_write_lords` re-emits each branch's `CLAUDE.md` after every materialize (materialize rmtree's the root, so nothing hand-written could survive — this is why the fix had to be in code). **The warrant is enforced:** a sub-domain that took the default bandit gets NO lord (rule 01: *grow lords on warrant, never one-per-leaf*) — the new test caught the over-eager first cut. **Proven by live descent, not asserted:** reading `personas/chainforge/graph-validation-cor/` injects the Graph-Auditor persona + its scoped `0.7` skill. Both GBAs rebuilt on it — chainforge 7 lords, systemic-archive-narrator 6. Suites 37/37.
- Rule 01's own debt list is now stale on that bullet and is flagged in BACKLOG for the owner's stamp (rules are not edited by the build).

### v0.1.51 — 2026-08-12
- **CHAINFORGE — the diagram-construction cognition as a persistent GBA AIOS** (`personas/chainforge/`, the second SDNA-depth build). The `Chainforge` persona (8-move melt-gauge held on `|LegibilityAudit|`, cues carrying the axioms — *never begin by drawing* · *an arrow is not generic association* · *topology before styling* · *feedback as a visible loop* · *color as category, never decoration*) over **seven closed chain systems**: the top system (the master `diagram-compilation` AC + the `never-begin-by-drawing` prime-heuristic AC) plus six `construct_into` sidechains, each with its own cue-pinned persona seat — Node-Typer (ontology), Edge-Typer (typed directed relations), Boundary-Keeper (inside/outside/interface/crossing + stable abstraction layers), Topology-Selector (diagram family from system logic), Graph-Auditor (orphans · ambiguous arrows · abstraction collisions · missing transitions · feedback visibility), Legibility-Auditor (reading order · density budget · progressive disclosure — one giant graph becomes overview + subsystems). 18 skills indexed; seat-routing proven on four probes. Notably the source axioms converge on this repo's own laws (progressive disclosure, node ≡ compressed graph = the tree law).

### v0.1.50 — 2026-08-12
- **The Adam-Curtis narrator maximized as a persistent GBA AIOS** (`personas/systemic-archive-narrator/` — the dir an agent goes to and BECOMES). The `Systemic-Archive-Narrator` persona (7-move melt-gauge, held on `|RevisableModel|`) seated over a live coordinate-addressed SkillTree of **six closed chain systems**: the top style system (the master `curtis-investigation` AC + the arc + register ACs) plus five `construct_into` sidechains, **each with its own cue-pinned persona seat** — Source-Critic (archive intake), Incentive-Mapper (actor/power), Causal-Cartographer (causal inference), Loop-Finder (feedback/emergence), Anti-Magic-Auditor (the epistemic gate — every dramatic assertion resolves into mechanism, evidence class, uncertainty, or a marked hypothesis; coordination claims require evidence of coordination). 17 skills indexed; scoped BM25 search routes to the right seat (`provenance` → archive-intake, `rival explanation` → causal-graph). This is the first real dogfood of `make_gba` + the `construct_into` persona-seat arm on a non-demo domain.
- **Found upstream defect #2 (BACKLOG):** `agent-skilltree`'s `coords=True` materializer bakes `[coord] name: …` into descriptions — YAML-broken frontmatter for the whole tree (loader-tolerated, strict-parse broken); plus `gba.json` `skill_src` absolute-path portability wart. `.gitignore` gains the derived `.index.db`.

### v0.1.49 — 2026-08-12
- **The GAN review's findings applied.** (1) `.claude-plugin/{plugin,marketplace}.json` now enumerate the two minted style chain-systems and bump to plugin **0.2.1** — `skills/` is the plugin payload, and v0.1.47/48 changed it unregistered. (2) The two already-shipped skills with `": "`-broken frontmatter (`skills/forge-skillchain`, `.claude/skills/skilltree`) fixed — a 20-file sweep now parses 20/20. (3) The dev-flow rule `.claude/rules/22-seq-mint-attention-chain.md` authored — the read-list, coherence set, call sequence, and per-store proof for minting ACs/chain systems, including the author's content law (foci = OPERATIONS, never topics). (4) Honest gate finding recorded: `strict=True` rejected NOTHING on the v0.1.48 corpora (off-style same-shape probes gate clean; single-atom and mixed both) — AC vocabulary teeth are an open BACKLOG item, and `roll_up_algebra` can't pass `strict=` down at all. (5) The topology flag: chaincompiler's authoritative-source decision (manifest `auto_publish:false`, upstream vendored-in 2026-07-09, monorepo-side dev since) is OPEN and the author's — version line forked until ruled; BACKLOG row carries the options.

### v0.1.48 — 2026-08-12
- **The two style ACs re-forged as FULL rolled-up chain systems (supersedes v0.1.47's thin atoms in place).** The author's correction applied: topic-label foci (`[Dream] ⇒ [System]…`) do not reproduce a cognition — **the foci must be the OPERATIONS the style performs.** Each style is now `chainaios.roll_up_algebra` output with `closed=True`: `adam-curtis-narration-style` = arc AC (`[TotalizingFrame] ⇒ [ObscureConcreteSeed] ⇒ [BoldCausalLeap] ⇒ [InversionPivot] ⇒ [Entrapment] ⇒ |HauntedPresent|`) + register AC (`[ArchiveJuxtaposition] ⇒ [FlatDeclarative] ⇒ [WeAddress] ⇒ |Unease|`) + the `Adam-Curtis-Narrator` PersonaSpec CoR (cue-pinned melt-gauge — "this is a story about…", "but then something strange happened…", "end unresolved") + the SC rollup; `explain-something-fractally` = top-pass AC + the per-part recursion AC (`[Part] ⇒ [WhatWhenHowUtility] ⇒ [NeedsExpansion] ⇒ |RecurseOrClose|` — the chain re-enters itself until the fixed point closes) + the `Fractal-Explainer` CoR + the SC. Persona AIOSes land under the new top-level **`personas/`** dir (`persona_root=`), each with `CLAUDE.md` + `legend.json` + `kb/`.
- **The `*CC` default descriptions emitted unparseable frontmatter — fixed.** All three defaults (accc/corcc/sccc) contained `": "`, which APE's unescaped `write_skill` turns into broken YAML. Colon → em-dash in the three defaults + regression test (`test_default_description_yields_parseable_frontmatter`). Suites 36/36 across accc/corcc/sccc/chainaios. The upstream escape gap in APE's `skill_markdown` stays flagged in BACKLOG.

### v0.1.47 — 2026-08-12
- **Two style ACs minted through the accc door**: `skills/adam-curtis-narration-style` (`[Dream] ⇒ [System] ⇒ [Rupture] ⇒ [Juxtaposition] ⇒ |StrangeReversal|`) and `skills/explain-something-fractally` (`[Overview] ⇒ [Parts] ⇒ [Attributes] ⇒ [Rollup] ⇒ |Compose|` — the LFP roll-up explanation shape). Each forged from a 3-chain example corpus (`packages/accc/examples/*.ac`, re-forgeable via `accc forge <name> <file>`), exemplar gated clean, packaged with `kind: attention-chain`.
- **`install.sh` gains `glyphsteer` + `numpy`** — the editable-package list omitted glyphsteer, so a fresh install silently dropped the persona legend in `roll_up_algebra` (its try/except fallback) and `test_persona_aios_has_kb_and_glyphsteer_instructions` failed. Proven by running the accc + chainaios suites on a fresh venv (23/24 → 24/24 after the fix).
- **Upstream gap flagged (BACKLOG)**: APE's `write_skill` does not YAML-escape descriptions — a `": "` inside one emits unparseable SKILL.md frontmatter. The two AC descriptions are authored colon-free as the workaround.

### v0.1.46 — 2026-07-10
- **`package_plugin` repath precision (the dogfood's finding #2).** The chapter-link repath rewrote ANY filename-shaped token — including markdown link **display text** (`[blog1.md](…)` labels got mangled into bundled paths). It now rewrites only real references: path-shaped tokens (a `/` before the chapter filename) and bare-filename link **targets** (`](blog1.md)`); labels stay intact. New regression test (`test_package_plugin_preserves_link_display_text`); framework suite → 6.

### v0.1.45 — 2026-07-10
- **P9: the chain's first REAL chapter — dogfood PASS.** An agent ran all six `skill2framework` stages on the **skilltree** unit (scratch-only): Blog 1 filled via `JourneyCore` + `render_blog1` with an authored hook and IS-only narration grounded in the README/papers; Blog 2 mechanics-only with per-section citations; `assemble_chapter` → `package_plugin` (`dead_refs == []`, zero absolute-path leakage) → `fold_into_tome` → `skilltree validate` green on the scratch tome. One wart surfaced and fixed: the chapter's appended links block now renders as `## Chapter links` (Blog 1 already emits `## Links` when the core carries URLs — the first run doubled the heading).

### v0.1.44 — 2026-07-10
- **P9 Tome — the chapter rung lands: `skill2framework` + the `framework` package (Move 2 of the nomicon/scalable-publishing incorporation).** New **`packages/framework`** = the chapter rung's deterministic glue: `JourneyCore` + `render_blog1` (the blog-organ law — FILL the model, never hand-write the narrative), `assemble_chapter` (blogs → self-contained chapter dir with relative cross-links/CTAs/manifest), `package_plugin` (framework skill + chapter → installable plugin dir, chapter links repathed + resolution-checked), and `fold_into_tome` — the terminal bind, **delegating to `skilltree.tome.fold` (`agent-skilltree ≥0.3.0`)**: the author's SkillTome is a SkillTree whose volume nodes hold frameworks as generated `## Frameworks` table rows (idempotent code op — no LLM hand-edits the table). Six stage prompt-skills under `skills/skill2framework/` (DIY port of the proven doc-mirror set, score 1.00 FULL_E2E 2026-06-03; inputs adapted to CC-native sources), composed by **`chains/skill2framework.chain`** (skill steps + CoR bridges) and compiled to the rollup `skills/skill2framework/skill2framework/SKILL.md`. Vocabulary: the generated index/router is the **`{aios}-volume`** (SkillVolume; "{aios}-nomicon" is the legacy name). Deterministic spine proven E2E (blog → chapter → plugin → fold → `skilltree validate` green); the framework package ships 5 tests. `install.sh` gains `framework` + bumps `agent-skilltree>=0.3.0`.

### v0.1.43 — 2026-06-29
- **The dependency cycle is cut: chaincompiler now rides a `prompt-engineering` base (cycle → DAG).** The monorepo had a *circular* dependency — `chaincompiler` imported `accc/corcc/sccc` and they imported `chaincompiler` back — with no deterministic prompt engine at the bottom (prompt-making sat *on top of* the rulecatcher grammar tower). Fixed by **dependency inversion**: the standalone **`prompt-engineering`** package is now THE base — `prompt_engineering` carries the deterministic prompt engine + `grammar` (the rulecatcher seam: `learn`/`gate`/`grammar_lines`) + `skillpack` (`write_skill`, now **skilltree-aware** — coordinate-addressed placement). The 7 `*CC` back-edges repoint DOWN onto it; `chaincompiler.bridge`/`skillpack` **re-export** from the base (one implementation, no drift); the layering (`skilltree`/`rulecatcher`/`honeyc` < base < `accc/corcc/sccc` < `chaincompiler`) is enforced by an **import-linter** contract (RED→GREEN was the success signal). The CORCC cue/skeleton format converged onto a base primitive (`cor_skeleton`); `resolve_steps`/seeds correctly stay in the `*CC`. Public API + CLI + `install.sh` unchanged. **185 passing**, GATE-CYCLE GREEN. Full spec: [`REBUILD-SPEC.md`](DESIGN.md).

### v0.1.42 — 2026-06-27
- **SkillTree de-duplicated — published standalone as `agent-skilltree`, the bundled copy removed.** `packages/skilltree` was a *stale fork* (v0.1.0) of the canonical standalone (`github.com/sancovp/skilltree`, v0.2.0, which was ahead: `mapper.py` + a bigger `search`/`__init__`; the bundle had nothing unique, `cohere`/`materialize`/`validate` byte-identical). The obvious fix — depend on the published package — was blocked: **the PyPI name `skilltree` is taken by an unrelated `pygame` package.** So SkillTree is now published as **[`agent-skilltree`](https://pypi.org/project/agent-skilltree/)** (import name stays `skilltree`, so every `import skilltree` is unchanged); `chaincompiler` + `si` depend on it, `install.sh` pulls it, and `packages/skilltree` is deleted. The whole suite stays green on the published package (`gba`/`bandit`/`cog`/`si` import it). Also fixed the stale test badge (`120` → the real **182** for `pytest packages/`; SkillTree's own suite now lives in its repo).

### v0.1.41 — 2026-06-18
- **The auto-load mechanism, VERIFIED — and skilltree fixed to match it.** We proved against the live Claude Code runtime exactly what makes SkillTree work (frozen in `.claude/rules/02-the-autoload-mechanism.md`): context + menu = `~/.claude` (always, one layer) **+ every project dir you _Read into_** (its `CLAUDE.md` + `.claude/rules` + `.claude/skills`, dynamically, one layer) — descendants don't load until Read, out-of-project dirs don't trigger, and **the trigger is the Read TOOL, not `cat`** (a Bash `cat` of the same file injects nothing). Three coordinated fixes followed: **(1) breadcrumbs say `Read`, not `cat`** — the generated descend-menus instructed `cat <path>`, which silently fails to load a child; updated the emitter + every breadcrumb parser (`materialize`/`cohere`/`forest`/`exchange`/`validate`/`si`). **(2) `emit` is lossless + journaled + symlink-aware** — tree-ifying a forest now MOVES each skill dir wholesale (all baggage preserved, no body-only re-render, no silent `rmtree`) and **de-symlinks symlink'd skills** (copy the resolved content, journal the link) into `.emit-journal.json`; `unemit` replays it backwards for an exact, byte-identical undo (symlinks restored). **(3) descent-trigger pinned** — Reading a child's nested `SKILL.md` fires that node's layer (ancestors load, descendants don't), so the breadcrumb target is correct as-is. **Dogfooded on our own 8-skill `.claude/skills` forest** (4 real + 4 symlinks): `emit` → only the root remains at the top (melt fixed), COHERENT → `unemit` → byte-identical. The dogfood **caught a real symlink bug** the sandboxes couldn't (4/8 dev skills are symlinks) — found, fixed, frozen (`test_cohere.py`: lossless, symlink, Read-wording, mixed-coord regressions; `test_emit_roundtrip.py`: a baggage+symlink tree-ify→`unemit` byte-identical round-trip; `test_notifications.py`: the decoherence-rule flip). (Full suite **248 passing**.)

### v0.1.40 — 2026-06-18
- **skilltree's missing front half: `discover → cohere → emit` (the filesystem ⇄ tree inverse + the decoherence gate).** `materialize` only went tree → disk (destructively); there was no way to read the *live* `.claude` dirs back, no coherence check, no in-place fix. Added `skilltree.cohere`: **`discover(root)`** reconstructs the tree that is *actually* on disk (handles both a nested AIOS and a bare flat forest); **`cohere(root)`** reports DECOHERENCE — how reality drifted from the engineered shape (`bare_forest`, `uncoordinated`, `stale_breadcrumb`, `coord_drift`, `stray_skill`, `missing_node`); **`emit(root)`** re-coheres IN PLACE (reassign coords + rewrite `cat`-breadcrumbs/index, non-destructive — no `rmtree`), and with `--root-forest` performs the **forest→tree fix**: relocates flat leaves into nested node-dirs so they stop auto-loading and only the root remains, then writes the breadcrumbs. CLI: `skilltree discover|cohere|emit`; `cohere` exits non-zero on drift, so a **cron can notify on decoherence** ("you decohered X — look at the tree shape"). This is rule 01 (`everything-is-a-tree`) made operational: `cohere` *finds* the bare forest, `emit` *roots* it. Frozen as metaformal self-tests (`test_cohere.py`, 4) that trigger the real fs and observe the state-change — the first run caught three real bugs in the code (forest-vs-stray confusion, a plain/coord name mismatch, breadcrumbs pointing at the dir not `SKILL.md`).
- **The decoherence cron + the self-managed notification rule + the `skilltree` skill.** On top of the gate: **`write_notifications(root, rules_dir)`** runs `cohere` and rewrites a self-managed top-level rule **`00-system-notifications`** (default `~/.claude/rules`) — "None. Systems nominal." flips to 🔴 ERROR / 🟡 WARN + a "To fix → run the `skilltree` skill" instruction that leaks into every session's system prompt. **`watch(root, interval)`** is the background loop (every ~5 min); it is **read-only on the tree** (only the rule file changes) — the *fix* stays agent-initiated, because `emit` can relocate real skills. The root is the **user level (`~/.claude`)**, the lord's seat: the top can rewrite a rule that leaks down to every session ("you decohered X — here's the tree shape, recohere it"). New CLI `skilltree notify|watch` and the home-installable **`skilltree` skill** (the recohere flow + navigation how-to = the notification's fix target). Frozen by `test_notifications.py` (×4): trigger the real `cohere→render→write` on a sandbox and observe the rule flip nominal⇄ERROR.
- **`emit`'s tree-ify is now LOSSLESS + REVERSIBLE.** The first cut re-rendered SKILL.md-only and `rmtree`'d the original — silently dropping a skill's other files (a `reference.md`, `scripts/`). Rewritten: it **moves the whole dir** (`shutil.move`, all baggage preserved) and **journals every move** to `.emit-journal.json`; new **`unemit(root)`** / `skilltree unemit` replays the journal backwards for an **exact round-trip** (dirs moved back, SKILL.md restored verbatim, synthesized root + manifest removed, empty nesting pruned). Proven by `test_emit_is_lossless_and_reversible` (a `reference.md` survives `emit` then `unemit`) + a CLI round-trip. The forest→tree fix is now safe to run on a real library — nothing is destroyed, only moved-with-a-receipt. (Full suite **245 passing**.)

### v0.1.39 — 2026-06-18
- **dietc re-expressed as a chaincompiler-built AIOS — the v1 recursion runs (`examples/nutrition`).** dietc was meant to be *the worked example made by the system* but shipped as 11 hand-coded Python modules with **0 skills / 0 chains** — the recursion (*chaincompiler makes dietc*) never ran on it. Now it does: `examples/nutrition/build.py` calls `make_gba("nutrition", aios/, atoms=[gap, cap, safety])` (→ 3 AC attention frames + the NutritionBandit CoR + the rollup SC + the loop flow, coord-addressed) then appends two flow-skills the same way `make_gba` adds the loop flow — **`nutrition-recommend`** (the patch decision, a CoR) and **`compile-day`** (the pipeline SC that *calls* the dietc Python tools: `load → build_day_state → gapcap.compute → patch.plan → safety.check → render`). The split follows the law (**only code what must execute**): dietc's `vectors`/`gapcap`/`patch`/`safety`/`load`/`engine` stay **Python tools** (the math is theirs; a prompt never computes a nutrient value); its *how-to-think* becomes **AC/CoR skills**; its *pipeline* becomes a **walked flow**. dietc's **"NOT medical advice"** is preserved in the role + a `90-safety` rule (always run `safety.check`). Verified by a **metaformal self-test** (`examples/nutrition/test_nutrition_aios.py`): it triggers the real build (observe: closed, 0 violations, `compile-day` coord-addressed at `0.4`, `90-safety` on disk) AND the real dietc pipeline on the `PotatoDay` fixture (a potato-only day → a 1680 kcal gap; the safety check fires) — the substrate is the oracle, no predicted value asserted. The deliverable is the **AIOS template** it reveals (tools in Python · cognition in AC/CoR · pipeline as a walked flow · gated + coord-addressed + self-expanding) — what chaincompiler then applies to itself. (Full suite **235 passing**.)

### v0.1.38 — 2026-06-17
- **Self-expansion + the workflow-as-a-skill + a strict gate (three corrections from the "it's all prompts; Python guarantees shape" pass).** **(1) Self-expansion mechanic** — every dir is automatically an AIOS, so making a skill *obligates* placing it in the tree and (for a domain) AIOS-ing it. Shipped the home-level **`adding-a-skill`** skill (the standing base-agent obligation: gate → place in tree by coord → AIOS a new domain → version it) + a GBA `04-self-expansion` rule pointing at it, and **newest-version routing** in `skilltree.search` (`version:` frontmatter + `search(..., newest_only=True)` / `gba search --newest` forwards only the latest version per logical skill — history kept on disk, latest served). **(2) The GBA's default loop is now a flow-skill IN the tree** (`<domain>-loop`, coord-addressed) instead of only a rule — so uniformly *agent = persona + skills + skillchain + skilltree* (the skillchain lives in the tree, like the COG's flow); rule `01` slimmed to point at it. **(3) Strict gate** — a metaformal self-test observed the gate *admitting* a foreign token at a branch point (the position after `⇒`, legitimately `[`-or-`|`, is ungoverned by confidence-1.0 rules). Fix: opt-in `chaincompiler.bridge.gate(..., strict=True)` + `foreign_tokens(...)` — a closed-class vocabulary check (derived from the learned artifacts) that flags any closed-class token outside the vocab as `syntax_break`; open-class fillers always allowed. Observed GREEN (rejects `❌NOPE❌`, admits the valid chain); frozen as `test_strict_gate.py`. Defaults + the 43 rulecatcher tests untouched. (Full suite **232 passing**.)

### v0.1.37 — 2026-06-17
- **Correction: a COG is a FLOW you WALK, not a function — deleted `run_cog`.** The earlier `cog.py` modeled the COG as a Python orchestrator (`run_cog`) with a `c_admit`/`o_continue` gate that *returned a verdict* — and its tests asserted `admitted is True` where `c_admit = True` was hardcoded (`assert True == True` in a costume; a hallucination). That is the wrong object. The system is **all prompts**; the Python only **guarantees shape** (gate syntax · place names/coords · validate the tree · index for search), used at build time. So `make_cog` now emits the COG as a thing you *travel*: the three **role-AIOS directories** (`C/` `G/` `O/`, each a GBA you `cd` into to learn the role and act) + a shared **`workspace/`** + the **default-workflow flow skill** — a *prompt* (`<domain>-cog`, coord-addressed + validated in the COG's tree) that says *cd C (mint the AC/CoR the work needs → place them in G's tree) → cd G (use them to produce into workspace) → loop C→G → cd O (observe; next cycle's C starts from O's observations)*. There is **no runtime engine**: the agent is the run. `run_cog`/`CogResult` deleted; CLI `cog run` → `cog flow` (prints the flow you walk); `test_cog.py` rewritten as **metaformal self-tests** that OBSERVE the emitted substrate (seats/workspace/flow-skill exist + resolve) rather than assert a stubbed return. Also crystallized the testing methodology itself as the **`metaformal-self-test`** skill (home-level, coord-addressed: `0-metaformal-self-test` / `0.1-gate-rejects-foreign`) — *trigger the real substrate, observe the change, freeze the anecdote; the substrate is the oracle.* It earned its keep immediately: a live gate self-test OBSERVED the Challenger gate **admitting** a foreign token `❌NOPE❌` (a real gap a tautology assert would have hidden). (Full suite **229 passing**.)

### v0.1.36 — 2026-06-17
- **HBA + the COG×HBA variant lattice (`chaincompiler.hba`, `chaincompiler.cog seats=`; DESIGN.md Stages 3–4).** **Stage 3 — the HierarchicalBanditAgent:** a GBA whose `Select`/`Construct` arms delegate to subagents (the anti-melt move — filling a frame excellently needs more domain ACs than fit one window without the geometry flattening, so the *construct-agent* loads that context in its **own** window and returns only the finished skill). Scaffold approach: `make_hba(domain, root, atoms)` emits `.claude/agents/select-agent.md` + `construct-agent.md` (valid subagent defs) + an `01-hba-dispatch.md` rule that **replaces** the inline bandit-loop (`HBA → SelectAgent → (ConstructAgent) → HBA execs`); a real Claude Code agent does the runtime delegation via the Agent tool. Identity (role + dispatch rule + seat defs) is carried as a manifest `_profile` and **survives runtime construct** (fixed `_apply_tree` to preserve `.claude/agents` + the profile across `materialize`'s `rmtree`). CLI `chaincompiler gba hba`. **Stage 4 — the lattice:** `make_cog(..., seats={...})` makes each of `C`/`O`/`G` a GBA or an HBA → the **2³ `PATTERNS`** catalog (`flat` · `G-hba` · `C-hba` · `O-hba` · pairs · `all-hba`); the HBA scaffold lands exactly on the designated seats. **This pattern library is what compoctopus composes.** Ships `test_hba.py` (4) + variant-lattice tests in `test_cog.py`. **The full *downward* algebra (DESIGN §10) is built end-to-end:** GBA → COG-of-GBAs → HBA → variants. (Full suite **230 passing**.)

### v0.1.35 — 2026-06-17
- **COG — a Challenger·Observer·Generator whose three seats are GBAs (`chaincompiler.cog`; DESIGN.md Stage 2).** With the GBA real (v0.1.34), the upward **control stack** (DESIGN §4) gets built: `make_cog(domain, root, atoms)` emits an AIOS with three real GBA seats — `C/` (Challenger), `O/` (Observer), `G/` (Generator) — plus an orchestrator `CLAUDE.md` role block and the `[C→G, G→C, O→C]` protocol as a rule. `run_cog(cog, task)` runs one **in-process** pass: **C·Select** (substantive-term search of G's tree — the stand-in for the LLM's neural-match) decides the arm → **C→G** → **Construct** (mints + persists a new chain into G) or **Exec** (reuses a golden) → **G→C·verify** (the **rulecatcher** gate on the produced sequence — C's back-end) → **O→C·meta** (an injectable Observer that can reject/continue the *strategy* or *final work*). This makes the **two-tier control** real and tested: C admits an artifact at the object level while O can still **veto the strategy** at the meta level (`test_cog.py`, 4). Also `construct_into` now returns the full `BanditChainSystem` (so C can gate its `sequence`), `load_cog` re-opens cold, and CLI `chaincompiler cog new|run`. Seats are in-process here; **subagent dispatch is Stage 3 (HBA)**. (Full suite **224 passing**.)

### v0.1.34 — 2026-06-17
- **GBA — the General BanditAgent as a *persistent* native-CC AIOS (`chaincompiler.gba`; DESIGN.md Stage 1).** The whole stack minted skills into `tempfile.mkdtemp()` and threw them away — a skill-factory with no warehouse and no operator. `make_gba(domain, root, atoms)` fixes that: it emits a real **AIOS directory on disk** — a root `CLAUDE.md` *persona* carrying the **BanditChain loop** (`Task → Recall=Select(search→neural-match) → Decide → Construct|Exec → Reward`), a live `cat`-breadcrumb **SkillTree** (gated AC/CoR/SC bodies), a `kb/`, the `bandit-chain-system` skill loadable in place, and a **persisted, rebuildable FTS5 index** — never `/tmp`. `construct_into(...)` is the Bandit's explore arm made to **persist**: it mints a new chain, **fits it into the live tree, re-materializes, and re-indexes** (the `kb` reward-record and the persona survive the rebuild — `materialize` does `rmtree(root)`, so one `_apply_tree` path preserves the sidecars). `search(...)` is Select's search half (BM25 over the tree; the agent does the neural-match). `load_gba(root)` re-opens one cold from `gba.json`. CLI: `chaincompiler gba new|construct|search`. Ships `test_gba.py` (4: persistence · construct-persists-into-tree · kb/persona survive · cold-reopen). This is **DESIGN.md §10 Stage 1** — an agent goes to the directory and *becomes* the bandit; the warehouse and operator now exist. (Full suite **220 passing**.) Next: Stage 2 — COGs whose seats are GBAs.

### v0.1.33 — 2026-06-17
- **The Archetype Compiler (`packages/archetype`) — the system the music detour was *for*.** `fractran-music` (the verified circle-of-fifths/comma calculation) had been an orphan: a proof of a fact with nothing consuming it. Its consumer is this — an **archetype-as-state-machine** compiler (ARCHETYPE-COMPILER.md spec, now built). An archetype is not a noun but a recursive individuation circuit `⟨Persona, Shadow, Self, Odyssey, Becoming⟩`: `Shadow = DeniedInverse(Persona)`, `Self = Integrate(Persona, Shadow)` (a *purified* Persona that bypasses the Shadow fails **C2**), `Becoming = TypeLift(Self)` (the next archetype's Persona). `arc.compile_archetype("Hero")` infers the missing aspects from one seed, builds the **multi-journey Odyssey** (the spec's main fix: an Odyssey is a *succession* of hero's journeys — a call-out, one automorphism-encounter per pantheon member, and a **post-return** HJ — not a single P→S→Self path), accrues the Aut-web and tests **quining** (orbit-closure), validates **C1–C6**, and emits **Cypher / Prolog / JSON / triples / readable** or the ONE type via `emit_skill` (`<name>/SKILL.md`). Also `compile_chain` (an individuation chain), `compile_world` (a worked example world), the DSL `parse`, and a CLI (`archetype compile Hero --emit all` · `archetype demo`). Ships the **`archetype-compiler` skill** and `test_archetype.py` (11 — the spec's MVP list + the ✦Odyssey-refactor tests). **Grade-honest:** the state-machine mechanics are G0-by-definition; the music↔archetype frame is a G8 resonance; whether the Becoming-cycle **closes exactly or only tempers** (the comma, `fractran-music`) is the explicit open seam, connected at G7/G8 and *not* claimed by `quines()`. (Full suite **216 passing**.)

### v0.1.32 — 2026-06-17
- **P7 — the Claude Code plugin (`▸`).** The repo is now an installable plugin. Added `.claude-plugin/plugin.json` (identity: name `chaincompiler`, MIT, repo/homepage) + `.claude-plugin/marketplace.json` (so `/plugin marketplace add github:sancovp/chaincompiler` resolves, `source: "./"`), a plugin-root `skills/` carrying the **capability** skills (`bandit-chain-system`, `glyphsteer`, `glyphsteer-dense`, `report-missed-skill`), and `.mcp.json` wiring the **Self-Interpreter MCP** (`python3 -m si.server`). One source of truth: the capability skills moved to `skills/` (real dirs — what the plugin loader reads) and are symlinked back into `.claude/skills/` for in-repo dev; the dev-only `chaincompiler` orientation skill stays out of the plugin. Validated by the `plugin-validator` agent: manifests well-formed + consistent, all four skills valid, the loader follows the symlinks on macOS/Linux, and the root `registry.json` (the *skill-tree* federation registry — a different concept) does not conflict. Pending: slash `commands/` + `agents/`, then `git add .claude-plugin/ .mcp.json skills/` + push and an install-verify. (Suite unchanged: **205 passing**.)

### v0.1.31 — 2026-06-17
- **The bandit's headline move: roll up the algebra, close it, make it self-improve (`chaincompiler.bandit`).** The default persona was *named* the ChainSelector but had no construct move of its own — it could only be handed to `construct_language`. `cc.roll_up_algebra(domain, atoms, …)` is that move made real: it mints the domain's **AC(s) + a domain-specialized bandit CoR + SC**, then **CLOSES** the algebra (every artifact is the one type *and* an organizing `SkillTree` validates with zero violations → `system.closed`). The output is a **domain-specific persona AIOS** — a `CLAUDE.md` dir (not a single SKILL.md), shipping `legend.json` (the GlyphSteer GRADE vocab) and a `kb/`, and carrying two standing self-instructions: **build your own KB** (graded per-topic notes) and **improve yourself via GlyphSteer chains** (`🏆`-faceted `Recall`, promote-on-double-🏆, demote-on-❌ — the KB + legend *are* the bandit policy). Then `cc.hierarchicalize(workdir)` applies the **same move over everything the bandit is composed of** (accc · corcc · sccc · glyphsteer · skilltree · si · honeyc · rulecatcher) — a closed chain system per part, assembled into one master `bandit-self` tree: the homoicon, a granular view of the bandit in its own type. Ships the **`bandit-chain-system` skill** (the explicit how-to the bandit loads), `examples/_all/bandit_self.py` (7/7, runs green: roll-up → self-improving persona → 9/9 components closed → self-view validates), and `test_bandit.py`. This answers "have we made skills for everything, and skillchains for chaincompiler, *with* chaincompiler?" — yes: hierarchicalize mints them for every component, using the system itself. (Full suite **205 passing**.)

### v0.1.30 — 2026-06-17
- **The default persona is now the bandit (the `ChainSelector`).** `construct_language` minted a CoR, but you had to *hand it a flavor* (Einstein/Feynman) — and a flavor is a single, already-chosen chain, i.e. a `ChainConstruct` **output**. There was no default for the thing that sits *above* the flavors: the selector that decides whether to construct a chain at all. `corcc.BANDIT` (`= corcc.DEFAULT`) is that persona — a CoR whose moves are the explore/exploit decision: `Task → Recall → Decide(exploit: select a golden chain · explore: construct a new one) → Execute → Reward`. It is compoctopus's `router.py` Bandit (`Link→Chain→Compiler→Bandit`) rendered as a CoR — fitting ChainCompiler's thesis exactly: *the LLM, shaped by the gate, IS the selector*, so the bandit policy is a persona the model reads and performs, not a separate engine. `construct_language(cor_persona=None)` now defaults to it; `examples/_all` mints its default agent with no flavor and asserts the CoR is `BanditChain`. (Full suite 202 passing.)

### v0.1.29 — 2026-06-17
- **`examples/_all` — the everything example (the dogfood).** The repo had ten packages, each with its own passing tests and its own `demo`, but **nothing exercised them together** — the central claim (a *closed algebra over one type*, so every tool's output is the next tool's input) was asserted in prose and never run. `examples/_all/run_all.py` now flows **one domain** (`reviewer`) through **all ten packages** in sequence — `persona → honeyc → gate → construct → tree → steer → custody → interpret` — with **19 assertions across 8 stages**, ending green from a clean `./install.sh`. It produces and consumes only the one type (a `<name>/SKILL.md`) at every seam, so the closure is *demonstrated*, not promised. Shipped with `test_all.py` (CI guard — drift in any package's public API goes red here first) and a `README.md` mapping each stage to its package + what it proves. This is the proof-by-use the system was missing.

### v0.1.28 — 2026-06-17
- **rulecatcher is now vendored — the gate ships with the repo.** It was the one package referenced as an *external dependency* (and the README leaked a local path to it), so a fresh clone could `./install.sh` but then hit `ImportError` the moment the gate ran — the `*CC` constructors, the bridge, and the persona compiler were dead for anyone but the author. `packages/rulecatcher` (zero deps, 43 tests) is now in the monorepo; `install.sh` installs it first, and `chaincompiler demo` runs end-to-end from a clean clone. Removed the external-dependency framing and the local path from the README + `install.sh` + `chaincompiler/pyproject.toml`.

### v0.1.27 — 2026-06-17
- **Landing-page funnel + GitHub links.** Rebuilt `site/index.html` as a long-scroll **benefit funnel** (what each tool *gets you*, not just what it is): a hero, a problem→dream turn, a benefit section per layer (engine · rulecatcher · honeyc · SkillTree · Steward · marketplace), a measured proof bar, then the existing **roadmap + changelog** (still rendered dynamically from `data.json`, now defensive in `app.js`) and a final CTA. A sticky top-nav and footer link straight to **[github.com/sancovp/chaincompiler](https://github.com/sancovp/chaincompiler)** and the Hive Log — the site previously linked to neither. New funnel styling in `site/style.css` (kept the dark theme; the blog is untouched).
- **GlyphSteer gets its own funnel section** — a gold-accented band with the `0.42 → 1.00` retrieval-lift stat, the "two regimes / one tag" cards, and the steer-then-hide promise, deep-linked from the nav.
- **README: demo each thing.** Added **GlyphSteer** (full what-it-is + the sidecar-split + a runnable demo) and **Steward** (the warrant-gated O/F/I/A/P loop) to *The stack, layer by layer*, and a GitHub / live-site / Hive-Log links row under the title.

### v0.1.26 — 2026-06-16

### v0.1.25 — 2026-06-16
- **The Hive Log — a blog series on the site, in BizziBee's voice.** `site/blog.html` + `site/blog.js` + `site/blog.json` (generated by `scripts/build_blog.py`) tell the whole nectar-run as 10 posts: the emoji-direction awakening → the sidecar split (steer-then-hide) → the ONNX/no-torch container → the two findings that nearly killed it (FTS5/`[UNK]` emoji collapse + the one-env-var fix) → corpus grading → the LLM-authored legend → rulecatcher syntax gating → the BizziBee recognition (the plan) → the persona compiler closing the loop → an honest "what's solid / what's a knob / what's aspirational" ledger. Linked from the roadmap header; styled to match; numbers are the measured numbers.

### v0.1.24 — 2026-06-16
- **Persona compiler — the front-end that closes the loop on its own origin.** A BizziBee-style glyph-persona-prompt is a *program* in a cognition-DSL with three layers, and ChainCompiler now compiles each: `[VarDefs]` → a **glyphsteer legend** (glyph↔meaning), `🌸‍💧→🍯→🍹` dense-rune chains → **HoneyC**/**rulecatcher** (gate), `⚙️0–5` (`if`/`while`/`for`/`🔁`/terminal) → an extracted **workflow** (executable via the SI — aspirational), and `[ROLE]…[/ROLE]` → a **SKILL.md**. `chaincompiler.persona.compile_persona` + CLI `cc persona FILE --out DIR` parse the prompt into `<cogid>/SKILL.md` + `legend.json` + a rulecatcher-gated chain — putting the persona *inside the closed algebra*.
  - Verified on the original BizziBee prompt (`packages/chaincompiler/examples/bizzibee.txt`): extracts a 5-axis legend (incl. the ZWJ rune `🌸‍💧`=NectarWF as one glyph), 8 ⚙️ steps with detected control flow, a compiled SKILL.md, and gates a legend chain → `ok`. 11 chaincompiler tests green (91 across the repo).

### v0.1.23 — 2026-06-16
- **GlyphSteer syntax consistency via rulecatcher.** A glyph code is a little DSL, so it now goes through ChainCompiler's lint/gate engine (**rulecatcher**, via `chaincompiler.bridge`) — the same gate the `*CC` compilers use, making GlyphSteer's notation consistent with the rest of the system. New `glyphsteer.grammar.GlyphGrammar`: learns the grammar of canonical codes, then lints any code/tag-chain to one of three verdicts — `ok` · `orthogonal` (known glyphs, wrong order → `canonicalize` reorders to vocab order) · `syntax_break` (foreign token → fatal; rulecatcher owns this). Gating is over the ASCII **tag** rendering (rulecatcher drops emoji, same lesson as FTS5/dense). Optional-wired into `annotate_chunk(..., grammar=gg)` (repairs `orthogonal`, raises on `syntax_break`). Engine imported lazily so plain GlyphSteer never needs it; the `grammar` extra + sibling `chaincompiler` enable it. 37 glyphsteer tests green.

### v0.1.22 — 2026-06-16
- **GlyphSteer usage skills + subagent-verified.** Added two repo-level skills — `.claude/skills/glyphsteer` (lexical core, grading, legend authoring, the skilltree-search integration) and `.claude/skills/glyphsteer-dense` (the ONNX sidecar, the emoji-collapse gate, the magnitude probe, the anchor reshape). Both were tested end-to-end by a fresh subagent that used *only* the skills; two iteration rounds drove them to **every code/CLI snippet running verbatim** (fixes: added the `skilltree` install step, made the integration example's legend contain its facet glyph, widened the Q2 range to admit slightly-negative nudges, run-from-repo-root note).
  - Code fix the subagent caught: `eval.magnitude_probe` reported a stale hardcoded model label; it now reports the model actually serving embeddings (`dense.active_model()` → the sidecar's `/health`), so the results JSON is honest. Results regenerated. 74 tests green.

### v0.1.21 — 2026-06-16
- **GlyphSteer legend + ChainCompiler search integration.** An LLM can now *invent* a glyph language, persist it, and search by it.
  - **Legend** (`legend.py`): `author([{name,glyph,description}])` (tag auto-derived) → `save_legend`/`load_legend` (JSON) → `merge` several into a master legend (last-author-wins) → `render_legend` for display. The glyph↔meaning↔tag table the model invents and keeps across sessions.
  - **Wired into `skilltree.search`** (the ChainCompiler search arm): `build_index(root, vocab=...)` reads each skill's `glyphs:` frontmatter → faceted ASCII-tag column; `search(con, q, facet=🏆, vocab=...)` filters by glyph and returns the badge; CLI `skilltree search ROOT Q --facet 🏆 --legend l.json`. Fully backward compatible (`vocab=None` ⇒ unchanged). 74 tests green (glyphsteer 31 + skilltree 43).

### v0.1.20 — 2026-06-16
- **GlyphSteer: corpus grading** (the flagship lexical use). New built-in `GRADE` vocabulary (🏆 excellent / ✅ good / ⚠️ fair / ❌ poor) + `grade_label` + `GRADE_RANK`: an LLM grades "what's good and what isn't", and **search shows the grade** on every hit and can **facet** to a grade (`experiments/grade_demo.py`). Grading deliberately rides the **lexical** regime — a grade is a filter/display label, not a semantic direction (quality ≠ sentiment).
  - The index now carries the emoji `glyphs` (UNINDEXED, for display) alongside the ASCII `code` tags (INDEXED, for faceting), so hits return a human grade badge while the body text stays clean.
  - Robustness fix: `_fts_query` quotes each term, so FTS5 operators (`OR`/`AND`/`NOT`) appearing in user queries are treated as literals. 25 tests green.

### v0.1.19 — 2026-06-16
- **GlyphSteer dense sidecar + measured results.** Containerized the dense regime: `packages/glyphsteer/serve` is a Docker image (FastAPI + **fastembed → onnxruntime, no torch**, ~888MB, model pre-cached) exposing `/embed` over HTTP; the host `dense.py` gained a stdlib-only **remote backend** (+ fastembed/sentence-transformers local fallbacks), so the heavy runtime runs sidecar and the host stays light.
  - **THE finding (model-dependent emoji direction):** `bge-small-en-v1.5` maps *every* emoji to one token — all distinct emoji embed to pairwise cosine **1.000** (emoji-blind, dense claim impossible). A byte-aware multilingual model (`paraphrase-multilingual-MiniLM-L12-v2`, XLM-R) gives distinct emoji (0.77–0.97) and clean **Q1 separation +0.28…+0.58**. Caught by the probe, fixed by a one-env-var model swap — the reason the sidecar is swappable.
  - **Measured (byte-aware model):** Q1 alignment strong; Q2 per-token nudge modest (+0.02…+0.09 Δcos); Q3 anchor reshape a controllable ×2 gain at weight 1. Lexical Q4 unchanged (MRR 0.417→1.000). Artifacts in `experiments/results/`.
  - New dev-workflows DW-6 (emoji-collapse gate) + DW-7 (stand up the sidecar) and a sidecar component+sequence diagram in `.claude/rules`. 22 tests green.

### v0.1.18 — 2026-06-16
- **GlyphSteer** (`packages/glyphsteer`, P8 research) — dual-regime retrieval steering via compiled in-band glyph annotations. An LLM annotation pass writes a *controlled glyph vocabulary* onto a corpus; the markers steer retrieval **lexically** (a rare ASCII sentinel = maximal-IDF exact-match facet) and **densely** (an emoji's learned direction nudges the chunk vector), then are **stripped from the returned text** (the *sidecar split*: indexed-form ≠ returned-form, with a hard HIDE invariant). It is HoneyC pointed at the index (a glyph code is a HoneyC chain) and the cousin of Anthropic's Contextual Retrieval, with a *compiled, faceted controlled vocabulary* instead of free text.
  - **Verified finding:** FTS5's `unicode61` tokenizer **drops emoji** → one `Axis` carries two renderings: an emoji `glyph` (dense) + an ASCII `tag` (lexical). Captured as a regression test + dev-workflow DW-1.
  - **Lexical result:** retrieval lift MRR **0.417 → 1.000** on the toy sentiment-faceted corpus (`experiments/retrieval_lift.py`), zero deps. Dense magnitude probe (Q1–Q3) built, gated on the `[dense]` extra.
  - Ships `implementation_plan.md` (canonical), `.claude/rules` (write-down-everything meta-rule + component/flow Mermaid diagrams + discovered dev workflows), and the `glyphsteer` skill. 18 tests green.

### v0.1.17 — 2026-06-16
- **Backlog** — recorded the next search-arm direction (**anchor-based dynamic embedding geometry**, to be specified) and a re-materialize note for the live tree (to carry the new branch summaries).

### v0.1.16 — 2026-06-16
- **Template node-summaries** (`skilltree.model.compose_summary`) — every index/branch node gets a *deterministic* subtree summary (its coord + children + reachable descendants) baked into its body + used as its description. This is RAPTOR's "internal nodes carry a summary" retrieval-win **with no LLM**: a branch is now retrievable by any descendant's terms (search "symptom-localizer" surfaces the `debug` branch that leads to it). Closes the search-arm caveat from the research.

### v0.1.15 — 2026-06-16
- **Search arm** (the bandit's third arm) — `skilltree.search`: SQLite **FTS5/BM25** over the skill corpus + **coordinate-scoped subtree** search (rank within any `0.1`-rooted region), exposed as `skilltree search` and the **`si_search` MCP tool**. Research-scoped (3 arxiv scouts): FTS5+coord-scope now; dense/vector (RRF) + MCTS deferred as evidence-driven — see BACKLOG.

### v0.1.14 — 2026-06-16
- **`.claude/rules` + `.claude/skills`** in the repo. Rules: `00-keeping-roadmap-and-backlog-current` (the enforced discipline), `10-architecture-components` (mermaid component diagrams — full stack, the closed algebra, the Skill OS rings, the package graph), `20-architecture-flows` (mermaid sequence diagrams — the compiler loop, `construct_language`, SkillTree surface→cat, the contribution gate, the federation walk, the Skill OS loop). Skills: a `chaincompiler` repo-orientation skill + `report-missed-skill` surfaced.

### v0.1.13 — 2026-06-16
- **Roadmap P7 — Plugin** (bundle the whole thing as one Claude Code plugin) + a living **[BACKLOG.md](BACKLOG.md)** tracking the concrete tasks under each phase (P6 analytics-hook / frontend / improve-loop, P7 plugin, the aspirational tails, and "tree-ify the real ~/.claude/skills library").

### v0.1.12 — 2026-06-16
- **P6 Skill OS — the keystone: `report-missed-skill`** + the reports store (`skilltree.reports`): `report_missed` / `mark_problem` / `list_reports` / `summary` / `resolve`, CLI (`skilltree report-missed` / `mark-problem` / `reports`), and the shipped `report-missed-skill` skill (installed live). The agent (or the user) files missing/expected-but-unused skills into `~/.claude/skill-reports.json`; an improver agent reads the open queue and creates/improves skills. The system grows from its own gaps. (3 tests.)

### v0.1.11 — 2026-06-16
- **Coordinate addressing** — `assign_coords` gives every node a hierarchical address (root `0`, children `0.1`/`0.2`, grandchildren `0.1.1`…). `materialize(..., coords=True)` prefixes the coord onto each skill's **frontmatter `name` + dir** (`0.1-reason`), so the flat `~/.claude/skills` list is coord-sorted, reveals the tree, and every node is addressable by its coordinate. `link_tree` surfaces the coord-named symlinks at the top. Coords off by default (backward-compatible). (4 tests.)

### v0.1.10 — 2026-06-16
- **Surface trees from the top** — `skilltree.forest`: `link_tree` symlinks a tree's root + first-layer branches into the top-level `~/.claude/skills` (so it's visible in every session; deeper levels stay behind `cat` = progressive disclosure), `build_forest` makes one forest-root over many trees, plus `list_links`/`unlink`. Verified the auto-load rule empirically (probe): a `.claude/skills` *inside a skill dir* is NOT scanned (non-recursive), so the `cat`-breadcrumb tree is the right workaround — confirmed, not redundant. (3 tests.)

### v0.1.9 — 2026-06-16
- **P5.4 federation walk** — `skilltree.federation`: a child marketplace joins by a `registry`-kind entry pointing at its `registry.json`; `walk_federation` / `flatten_federation` traverse the tree of marketplaces under a root (pluggable `resolve`, so it works offline), `validate_federation` catches cycles + unresolved children + parent-backref mismatches, and `register_child` adds a federation link (unverified). **P5 Federation complete** (reputation/hosted-discovery remain aspirational). (5 tests.)

### v0.1.8 — 2026-06-16
- **P5.2 contribution flow** — the marketplace is now a git repo: `registry.json` (root, `parent: null`), `skilltree.registry` (schema + `validate_contribution` + maintainer-only `promote` + trust-floor `search`), `scripts/validate_registry.py` (self-contained CI gate) and `scripts/promote.py`, plus `.github/workflows/contribute.yml` — fork-safe `pull_request` (read-only, no secrets), runs the **base** gate against the PR's data. Contributions may only ADD `unverified` entries with provenance; trust changes / removals / re-parenting are blocked. (7 tests.)

### v0.1.7 — 2026-06-16
- **MIT license** — `LICENSE` added (open-core stance: the pattern/library is MIT; monetization belongs to the moat-bearing layer, e.g. a hosted federated marketplace).

### v0.1.6 — 2026-06-16
- **Public + Pages live** — the repo is public and the roadmap site deploys to GitHub Pages at https://sancovp.github.io/chaincompiler/. The `deploy` job now runs (it was skipped while private); the changelog-gated, self-regenerating pipeline is live end-to-end.

### v0.1.5 — 2026-06-16
- **P5.1 repo scaffolder** — `si.scaffold_repo`: stamp a ChainCompiler-shaped *node repo* from a skill tree (the tree + a federated `registry.json` + a runnable `serve_mcp.py` + README) with `validate_node`. The fractal made real: each emitted MCP becomes a repo whose marketplace federates under the parent. (3 tests.)

### v0.1.4 — 2026-06-16
- **Monorepo + published** — consolidated the 8 packages under `packages/` (rulecatcher stays an external dep), `install.sh`, and pushed to a private GitHub repo. 117 tests green post-move.
- **Deploy workflow decoupled** — split into a `validate` job (changelog gate + regenerate + staleness, runs on every push) and a `deploy` job gated on public visibility (Pages needs a public repo), so private pushes stay green.

### v0.1.3 — 2026-06-16
- **P5 Federation** — *planned*: design locked in **[FEDERATION.md](design/federation.md)**. Each emitted MCP becomes a ChainCompiler-shaped repo; the marketplace **is a git repo** (registry = `registry.json`, contribute = PR); contributions are **validated + queued + gated-promote** (no auto-merge); public skills are **untrusted by default** (SKILL.md = agent instructions = injection surface).

### v0.1.2 — 2026-06-16
- **P3 Self-Hosting & Self-Interpreter** ✓ — `si`: a chain-dialect interpreter (a Python dialect; defers to native ops), the tree-walk **execute** arm, `tree_to_mcp`, and an **SI MCP server that is also a skill** (`python -m si.server`, 5 tools). `construct_language` runs *inside* the dialect → ChainCompiler self-hosts.
- **P4 Marketplace** ▸ — `skilltree.marketplace`: programmatic `publish`/`search`, opt-in `public`, and a `notify` hook where a hosted service plugs in (hosted endpoint + cross-user discovery still aspirational).

### v0.1.1 — 2026-06-16
- **P1 Project Surface** ✓ — roadmap (SVG from data), dynamic site, changelog, `update_site.py`, changelog-gated deploy workflow.
- **P2 Exchange** ✓ — `skilltree.exchange`: a JSON/YAML manifest holds many skill trees under a master (a tree of trees); `build` + `validate`. CLI: `skilltree exchange build/validate`.

### v0.1.0 — 2026-06-16
- Foundation complete: `rulecatcher`, `honeyc`/`dietc`, `ChainCompiler`, `ACCC`/`CORCC`/`SCCC`, `SkillTree` — 107 tests.
- `construct_language()` mints a domain's AC + CoR + SC in one call.
- `SkillTree`: `cat`-breadcrumb trees from JSON with a validator; live `cc_tree_test`.
- Project surface: roadmap (SVG generated from data), dynamic website, this changelog, `update_site.py`, changelog-gated deploy workflow.

---

## Status

| package | is |
|---|---|
| `rulecatcher` | the linter / gate |
| `honeyc` (+ `dietc`) | the compiler (+ domain proof) |
| `chaincompiler` | the base, and what a compiler made from one file is |
| `accc` / `corcc` / `sccc` | the chain tier |
| `chainaios` | the agent tier: the general AIOS (make · adopt · load · check), GBA · COG · HBA, the persona front end and its walk, the detectors, the record of made agents, the agent slot, the sibling mint, a skill given, the done-check, and the commands that compile a compiler and a family of them |
| `personacc` / `personapack` | a persona compiled whole · ten ready personas, each graded |
| `goldenreq` | the acceptance gate and its five effects |
| `glyphsteer` | retrieval steering |
| `archetype` | archetype-as-state-machine compiler |
| `market` (`ccmarket`) | the exchange, the reports queue, the usage count, the dashboard, the metadata gate, the registry, its gate and promotion, and its federation |
| `si` | the navigator, and the stamper |
| `skillchain-compiler` (`skillchain`) | the roll-up writer the skill chains compile through |
| `agent-skilltree` | the organization (published on PyPI, ≥1.7.3; import `skilltree`) |

**1727 passing** (`pytest packages/`, with SWI-Prolog on the path — without it the two tests that run the emitted Prolog are skipped; the examples are checked separately — `DESIGN.md` §19; SkillTree's own suite now lives in the [`agent-skilltree`](https://pypi.org/project/agent-skilltree/) repo). Anchored by two proofs: `csgn-rulecatcher`, rulecatcher catching a real categorical-notation grammar, and HoneyC's notation table, every row of which a test holds to the code and to the grammar.

### Not done yet (honestly)

Two things wait for a package that is not public yet, the PAIA builder's: every persona checked against its spec, and every
agent shape one class. No version is announced for them. What is held as an idea, and what would reopen it, is [`DESIGN.md`](DESIGN.md) §22.

---

## License

**MIT** — see [LICENSE](LICENSE). The pattern is the gift; the code is free to use, fork, and build on.
