<div align="center">

# ChainCompiler — Roadmap

*The path from "a closed algebra over one type" to a self-hosting, self-publishing, federated skill OS.*

<img src="assets/roadmap.svg" alt="ChainCompiler roadmap" width="980"/>

</div>

> This image and the [live site](site/) are **generated** from [`roadmap.json`](roadmap.json) +
> the README changelog by [`scripts/update_site.py`](scripts/update_site.py). Edit the data, run the
> script, everything downstream updates. **This prose mirrors `roadmap.json` — keep them in sync**
> (see [`.claude/rules/00-keeping-roadmap-and-backlog-current.md`](.claude/rules/00-keeping-roadmap-and-backlog-current.md)).

---

## P0 — Foundation &nbsp;`✓ done`

The closed algebra over one type — the **skill dir**. `rulecatcher` (lint) + `honeyc` (compile, +
`dietc` domain proof) + `ChainCompiler` (substrate + `construct_language()`) + `ACCC`/`CORCC`/`SCCC`
(the three layers) + `SkillTree` (cat-breadcrumb organization). **107 tests green.**

## P1 — Project Surface &nbsp;`✓ done`

Visible, publishable, and self-updating: this **roadmap** (SVG regenerated from data), a **website**
that renders it dynamically, a **changelog** in the README, the **`update_site.py`** generator, and a
**deploy workflow** gated on a new changelog entry (`scripts/check_changelog.py`).

## P2 — Exchange &nbsp;`✓ done`

A **YAML/JSON exchange format** so a repo can hold **multiple skill trees at once** under a **master
system**, with a loader + validator. The portable unit of "a whole cognition library."

## P3 — Self-Hosting & Self-Interpreter &nbsp;`✓ done`

The literal **self-interpreter** (`packages/si`) — an SI for the chain dialect (a Python dialect; it
defers to native Python ops rather than re-wrapping them). Shipped as an **SI MCP that is also a
skill**, able to turn **trees and masters into MCPs** — and ChainCompiler **compiles itself**.

## P4 — Marketplace &nbsp;`✓ done`

ChainCompiler's own marketplace: it lists what an instance of ChainCompiler makes and holds — an AIOS, a skillchain, a
chain of reasoning, an attention chain and a syntax — beside a skill, a tree, an exchange, a tool server and a child
registry, and an instance publishes to it by itself. **Local registry + publish/search ✓** and **opt-in public + notify
hook ✓**. The five kinds are in the registry ✓, the marketplace's code is the package `chaincompiler-market` ✓, and an
instance publishes what it makes by itself ✓ (v0.4.0). A hosted endpoint and discovery across users are the
enclosing network's, no part of this project.

## P5 — Federation &nbsp;`✓ done`

A stamped instance's registry joins under its parent's, so the registries of replicated instances form a tree. **Repo
scaffolder (MCP → node repo) ✓**, the **marketplace IS a git repo** (`registry.json`) ✓, a **contribution gate**
(validate + queue + gated, maintainer-only promote; untrusted-by-default, fork-safe CI, provenance) ✓, and **child
marketplaces federate under a parent** ✓. A reputation tier is the enclosing network's.

## P6 — Skill OS &nbsp;`✓ done`

Organize → observe → improve the global skill namespace; one shared human/agent interface.
**Coordinate addressing over `~/.claude/skills` ✓**, **`report-missed-skill` + the reports store ✓**,
the **FTS5/BM25 + coord-scoped search arm ✓**, the **usage hook and `ccmarket usage` ✓**, the **dashboard
(`ccmarket dashboard`) ✓**, the **metadata gate (`ccmarket check-metadata`) ✓** and the **improve loop — the
`skill-improver` agent working the report queue ✓**. The repository's own dev skills are one tree under one root ✓ (v0.6.0).

## P7 — Plugin &nbsp;`✓ done`

Bundle the whole thing as **ONE installable Claude Code plugin**. Done: `.claude-plugin/plugin.json` +
`.claude-plugin/marketplace.json`, the capability skills under `skills/`, and the SI MCP in `.mcp.json` (the plugin's
launcher `server/launch.py`, which answers Claude Code at once and starts `si-server` from
`chaincompiler-si==<release>` behind it), two slash commands, the `skill-improver` agent and the usage hook. Its icon and its dependency on the base skill package, installed with it ✓ (v0.6.0). Installing and verifying it from its marketplace is
P10.

## P8 — GlyphSteer (research) &nbsp;`✓ done`

Dual-regime retrieval steering (`packages/glyphsteer`): an LLM annotates a corpus with a **compiled
glyph vocabulary** that steers search **lexically** (rare ASCII tag = maximal-IDF facet) and **densely**
(an emoji's learned direction) and is **hidden at return time** (the sidecar split: indexed-form ≠
returned-form, hard HIDE invariant). Shipped: the **sidecar split ✓**, **one axis / two renderings**
(emoji=dense, ASCII=lexical; FTS5 drops emoji) ✓, the **lexical regime** (MRR 0.417 → 1.000 on the toy
corpus) ✓, the **bilinear anchor reshape** (pure numpy) ✓, the **ONNX/fastembed dense sidecar** (no
torch, `/embed` over HTTP) ✓, and **dense Q1–Q3 measured** (emoji-direction real but model-dependent —
`bge-en` collapses, XLM-R doesn't) ✓. **Dense Q4 on a real corpus ✓** (v0.6.0): MRR 0.410 with no glyph, 0.413 with it, 0.608 for a filter on the annotation (13,054 real reviews) — the
glyph barely moves a dense ranking, and the annotation used as a filter does the steering. The short paper is a held
idea (`DESIGN.md` §22).

## P9 — The chapter rung (SkillTome's) &nbsp;`✓ done`

A layer knows itself and what is beneath it, never what is above: a chapter is SkillTome's (`DESIGN.md` §13). The
chapter rung's package, its chain and its six stage skills were built here through v0.3.6 and left this folder in
v0.4.0; SkillTome takes them from this repository's history.

## P10 — Distribution &nbsp;`✓ done`

The plugin installs and works anywhere (`DESIGN.md` §16 · §18). Done in v0.3.0: one version line — the release version
in every package, both plugin manifests and every pin, written by `scripts/set_version.py` and gated by
`scripts/check_versions.py`; the GBA's `bandit-chain-system` skill shipped as `chainaios` package data; the MCP server
and every shipped skill run from PyPI through uv; the fifteen packages made units of the publishing manifest; the
plugin proof built (`scripts/plugin_proof.py`). In v0.3.1: the fifteen on PyPI under their names, the chapter rung's
package named `skill2framework`. In v0.3.2: the plugin's server answering Claude Code inside its thirty seconds on a new
machine, through its launcher, and the plugin proof passing — installed signed out into an empty configuration, then a
headless session that connects the server, calls it and runs a skill's Python through uv. In v0.3.3: a release's own
checks in one command before its PR (`scripts/release_check.py`), and PyPI's state read from each version's JSON and the
simple index, never the project's JSON. In v0.3.4: the install from PyPI waits until no cache can still serve pip or uv
a copy from before the upload — both forms of the simple index listing the release, every upload older than its cache
life. In v0.3.5: the release published only by the source home's absorber, which tags its publish commit `v<version>`
and publishes nothing for a merge that is not a release, and the plugin listed in the `sancrev-marketplace` catalog.

## P11 — Replication &nbsp;`✓ done`

What ChainCompiler is for (`DESIGN.md` §0 · §14 · §20): it specializes itself and puts out an instance of itself — its
library, its build tool and its agent, with a registry of what that instance holds — which another person fills with
their own syntaxes, chains and agents and runs as their own. A fork is the same instance with another filling. In
v0.4.0: ChainCompiler's detectors for SkillTree ✓; the stamped instance carrying ChainCompiler itself, finding its tree
from where it sits and registering with its parent ✓; the self-interpreter as two servers, the navigator with its
record of every agent made ✓; the agent slot general for any made agent ✓; every maker opening the base skill package
first ✓. In v0.6.0: the plugin installs the base skill package as
its dependency ✓.

## P12 — The SDK &nbsp;`✓ done`

chainaios as the SDK every maker calls (`DESIGN.md` §7 · §8 · §21, v0.7.0): the general AIOS, `chainaios.aios`, made
or adopted — adopting a folder writes only its own manifest and nothing else — with a workspace where its main
skillchain runs and a dev space where its program changes, exploit in the one and explore in the other; choice points
inside the one main skillchain, each reading its options' grades; the record and the agent slot taking any AIOS with a
manifest; every `SKILL.md` read and written through SkillTree's skill type; the registry's gate and promotion in the
market package; the plugin proof on the base skill package's clean seat and release check. In v0.7.0: every part ✓, on SkillTree 1.1.0 and the base skill package 0.2.0, the dev skills' tree built
through chainaios's door ✓, and an existing project adopted and checked with every file it holds unchanged ✓.

## P14 — An AIOS reads its own folder &nbsp;`done`

An AIOS's skills, kinds and chains read from its own folder, down to an AIOS inside it, which is read on its own, and
every finding carrying why it is wrong — so a viewer measures each AIOS once (`DESIGN.md` §8 · §21, v0.7.1). In v0.7.1:
every part ✓, the stale installs a renamed package left removed by `install.sh` ✓, and this machine's environments
installed again after every merge ✓.

## P15 — An AIOS measured once &nbsp;`done`

An AIOS's own skills, kinds and every name it gives read from one walk of its folder, each skill file read at most
once by its own readers, the AIOS detector reading that walk and the AIOS's own folder, and no walk entering another checkout below the
AIOS — so a viewer measures every AIOS of a tree in the time its dev flow allows (`DESIGN.md` §8 · §16 · §21, v0.7.2).
In v0.7.2: every part ✓, the plugin proof refusing a seat's listing it could not read ✓, and the README read by a
fresh reader before the merge ✓.

## P16 — A manifest changed in place is seen &nbsp;`done`

The measure's stamp holding every manifest the walk reads, so a check after one is edited in place judges it as it
is and the choice points read from `chain.json` follow it, and the release check searching every package's import
roots for a descent written with `cat` (`DESIGN.md` §8 · §17 · §21, v0.7.3). In v0.7.3: every part ✓.

## P17 — What the review of the SDK sprint found &nbsp;`done`

The release check reading the flat layout's import roots, a federation's child registry admitted only when it names
its parent, the record of made AIOSes leaving out a removed agent, the dev copy of SkillTree's skill pointing only
inside the folder, and the design's fenced state written into the backlog, each fence kept until what it describes is
built (`DESIGN.md` §7 · §10 · §15 · §17 · §21, v0.7.4). In v0.7.4: every part ✓, the release check reading a file of
another encoding without stopping ✓.

## P18 — The persona on APE &nbsp;`done`

Every persona text ChainCompiler writes rendered through APE 0.3.0's persona template, each a syntax it declares, naming
the language its persona is written in and carrying that language's legend in a section of its own: a `PersonaBundle`
a persona syntax, corcc's `PersonaSpec` APE's chain-of-reasoning type with a decision, personacc's language registry
APE's, and every agent made from those texts made again (`DESIGN.md` §6 · §7 · §8 · §21, v0.8.0). In v0.8.0: every
part ✓, each persona text rendered before and after from one input and read back through its syntax ✓.

## P13 — The design covers the code &nbsp;`planned`

`DESIGN.md` is what anyone reads instead of the code (the host AIOS's design law): every file of the code named in it or a page of
`design/` it reaches, with why it exists and what it connects to, and every written file beside it placed in it or
absorbed — the ground-truth process run on ChainCompiler.

## P19 — What the review of 0.8.0 found &nbsp;`planned`

A persona whose moves share a name carried to APE's chain of reasoning and back with every move's own cue phrases,
`role_texts` giving a lord's text from the agent's manifest alone so a pruned tree gives the same text, and personacc's
README saying that a rune block is graded by APE's registry of languages, a pattern match, never honeyc's parser
(`DESIGN.md` §5 · §6 · §8); and what a fresh reader of 0.8.0's code found: personacc's `lint` and `forge_bundle`
saying that a persona of one move is refused, that refusal tested at every door §5 names, and two test comments
saying what they are about rather than a count of runs or a version; and the release flow's stage 7 saying what `pip check` must show in an environment whose other
projects carry broken requirements of their own, and a pre-merge proof refused when the code it reads changed
after it ran.

