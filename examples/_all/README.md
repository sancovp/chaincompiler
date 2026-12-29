# `examples/_all` — the everything example

One domain — **`reviewer`** (a cognition system that reviews & grades a claim) —
taken through **every package** in the monorepo, end to end, each stage asserting.

This is the **dogfood**: if `./install.sh` worked, this runs green from a clean
clone and shows every package at work in one run. Its test watches the run and refuses a
package whose code is never executed.

```bash
./install.sh
python3 examples/_all/run_all.py
```

- `./install.sh`: once
- `python3 examples/_all/run_all.py`: → 12 stages, every package

## The 12 stages

| # | stage | package(s) | what it proves |
|---|-------|-----------|----------------|
| 1 | **persona → AIOS** | `chainaios.persona` | a glyph-persona program compiles to a legend (5 axes) + a gated chain + a `SKILL.md` |
| 2 | **honeyc** | `honeyc` | a dense-rune chain parses into normalized statements |
| 3 | **gate** | `rulecatcher` (via `chaincompiler.bridge`) | a learned grammar admits a valid chain (0 violations) and flags a malformed one (≥1) |
| 4 | **construct** | `accc` · `corcc` · `sccc` | `construct_language` mints the reviewer **AC + CoR + SC** in one call |
| 5 | **organize** | `skilltree` | the cognition becomes a tree an agent walks with the Read tool — materialized, validated, searchable |
| 6 | **steer** | `glyphsteer` | a glyph facet pins the right chunk; the marker is **stripped from the returned text** (HIDE invariant) |
| 7 | **interpret** | `si` | the self-interpreter walks the tree to its leaves and runs a chain-dialect snippet |
| 8 | **library** | `personapack` → `personacc` | a ready persona lints clean and is packaged as a skill |
| 9 | **archetype** | `archetype` | the reviewer's archetype is well-formed and written as a skill |
| 10 | **roll up** | `skillchain-compiler` | the skills made above compose into one chain, itself a skill |
| 11 | **promote** | `goldenreq` | filing a request marks nothing; a handler's accept does |
| 12 | **publish** | `market` | the chain is listed `unverified`, and an entry that verifies itself is refused |

## What it shows

Tests inside each package prove *that package* does what it says. `_all` shows them together. The stages that make
something — the persona, the language, the tree, the library's persona, the archetype, the roll-up — each make the one
type, a skill dir, and what one stage made is taken by a later one with no adapter between: the self-interpreter walks the
tree, the roll-up composes the archetype, the persona and the attention chain, and the registry lists the roll-up. The
engine's stages, honeyc, the gate and the steering, work on text of their own.
