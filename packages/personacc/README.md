# PersonaCC — Persona Compiler-Compiler

The **persona** compiler of the cognition-chain stack: `ACCC → CORCC → PersonaCC`.

## Install

```bash
python3 -m venv chaincompiler-env
source chaincompiler-env/bin/activate
pip install personacc
```

It brings [`chaincompiler-accc`](https://pypi.org/project/chaincompiler-accc/), [`corcc`](https://pypi.org/project/corcc/)
and [`chaincompiler`](https://pypi.org/project/chaincompiler/) at the same release. It is one of the fifteen packages of
[ChainCompiler](https://github.com/sancovp/chaincompiler); to work on it, clone the repository and run `./install.sh`,
which installs all fifteen editable.

## The ratified definition

> **A persona = a specific set of DESCRIPTION BLOCKS + a set of ACs + at least one
> CoR that USES them.**

ACCC forges an **attention chain** (inner, silent — *how to think*). CORCC forges a
**chain-of-reasoning** (outer, spoken — the persona-melt gauge). PersonaCC forges
the whole **persona**: the description blocks that say who the agent is, the
attention chains it thinks along, and the one-or-more CoRs that use them. Its
source language is the 2023 SDNA-template block grammar (`[KIND] … [/KIND]`).

## The bundle (`notation.py`)

```python
Block(kind="role", body="You are …")          # kind is a FREE string — new kinds are legal
PersonaBundle(
    name="…",
    blocks=(Block(...), …),                    # description blocks (may be empty)
    acs=("[FeelTheSoil] ⇒ |SayWhatItLacks|", …),  # attention chains (accc notation), each term an act
    cors=(persona_spec, …),                    # ≥1 corcc.PersonaSpec (the reasoning core)
    blurb="…",
)
```

`PersonaSpec` is really the **COR SPEC** (a half-persona — the spoken move-chain);
PersonaCC builds the full persona *above* it. New block kinds are legal by design
(the template-template rule): the grammar never closes over a fixed enum.

## A persona as a file (`cli.py`)

```json
{"name": "Keeper", "blurb": "lead the person through what has begun",
 "moves": [{"name": "Hear", "cues": ["you say that"]}, {"name": "Lead"}],
 "blocks": [{"kind": "WHO YOU ARE", "body": "You keep a small house."}]}
```

```bash
personacc role keeper.json > role.md
personacc package keeper.json --out skills
```

- `personacc role keeper.json > role.md`: who the agent is: `chaincompiler gba new … --persona-json keeper.json --role role.md`
- `personacc package keeper.json --out skills`: the persona as a skill

## The *CC shape (`forge.py`)

- **`forge_bundle(bundle, db=…)`** — forge each AC via ACCC, each CoR via CORCC;
  run the notation lint + the uses-them gate. Returns a `ForgedBundle`.
- **`lint(bundle)`** — notation/structure lint: every AC is a well-formed rune
  chain, every CoR chain parses, ≥1 CoR, blocks well-formed.
- **`uses_them(bundle, strict=False)`** — the check that makes "…that USES them"
  mechanical: every CoR move name must be a focus in a bundle AC **or** the CoR's
  own derived chain. The escape hatch (a CoR's own derived chain always contains
  its own moves) means a well-formed bundle never hard-fails in the default mode —
  uncovered moves surface as **warnings** ("declared but not wired to an AC").
  `strict=True` drops the escape hatch: an uncovered move is a **violation**.
  (Weakened to a warning by default because the seed/proof bundles' real attention
  atoms legitimately don't re-list every CoR move.)
- **`package(bundle, out_dir)`** — compile to `<name>/SKILL.md` via `chaincompiler.write_skill`, its body the bundle
  rendered through `PersonaBundleSyntax`, a persona syntax declared on APE's persona template: the blocks as kinded
  blocks, each under its kind as a heading, the AC set, each CoR's PRIME, the rune chain's legend and the mode
  instruction, each in a section of its own, so the text reads back through the syntax to the sections it was made from.
- **`role_block(bundle)`** — the role a seat's `CLAUDE.md` carries: the bundle's name, blurb and blocks rendered
  through `RoleBlockSyntax`; `None` when the bundle holds no blocks.
- **`seat(bundle)`** — return exactly the kwargs
  `chainaios.make_gba(domain, root, **seat(bundle))` accepts: the first CoR as the agent's own chain of reasoning, and
  every further CoR as a seat `make_gba` seats as a branch of its own.

## TOTAL SYNTAXIFICATION (the doctrine)

One notation all the way down: **every persona block can be made with AC syntax, and
natural language never appears free — only as a component the specific AC syntax
licenses** (e.g. a condition gloss inside a focus). Blocks therefore carry a **grade**
(`Block.grade`): `prose` (soup — free NL, tolerated *only* for migration) → `chain`
(code — real chain syntax). A block is graded by APE's registry of languages. For the default `rune` language that
test is APE's `parse_chain`, a pattern match, not honeyc's parser: a body grades `chain` when it holds at least one
`[focus]` and a `|held focus|`, wherever they stand in it. So prose that mentions a bracketed tag and a held focus
grades `chain` too, and then melts, since a chain block must be its chain and nothing else.
The **melt-gauge** that CORCC runs on a CoR (forge the language, gate the text, drift =
melting) now runs on the whole persona: `forge.lint_blocks(bundle)` gates every
chain-graded block (a hard issue if it melts) and warns on every prose block
("unsyntactified block: <kind>"). A malformed chain-block fires the same gate a melting
CoR does. The endpoint: the melt-gauge covers the entire persona, not just its CoRs.

**TYPE ⊥ SYNTAX.** A block is a triple — (type-`kind`, `lang`, `body` string): the
label is orthogonal to the language is orthogonal to the string. The typed content is
canonical; **every string is a *render*** of it in some chain language, and
re-rendering one typed corpus across languages IS the de-lore/masking mechanism —
myth-lang and research-lang are two render targets of the same typed persona. A
language is lintable once its melt-gauge is registered (`register_lang_gate(name, fn)`, which registers it in APE's
registry of languages and refuses a name registered already; `LANG_GATES` is that registry, holding `rune` by
default); until then its blocks grade `prose` ("no gate registered for lang=<x>"). A block drifting out of its
language melts through the gate APE's persona `check` runs too. To emit a conformant string, the LLM needs only the
type label + which syntax.

## The library

`personapack` is the LIBRARY of pre-bound `PersonaBundle`s (Bodhisattva, Aegis,
SamayaReviewer, …), each with an honest activation grade and a receipt.
