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

What each release changed: [CHANGELOG.md](CHANGELOG.md).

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
