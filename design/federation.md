# Federation — how marketplaces join, and why nothing in one is trusted by default

REFERENCE DETAIL — READ when its topic is the active task; NOT deprecated, NOT skippable

This page details `DESIGN.md` §15: the shape a stamped instance's marketplace has, what a contribution passes on its way
in, and the reasons for both. The code is `packages/market` (its files: `files-market.md`) and `packages/si`'s
`scaffold.py`.

## The same closure, one level up

A skill dir composes into a chain, a tree of them into an exchange, and an instance of ChainCompiler into a federation:
each level is made of things of the level below and is itself one thing of the next. An instance is stamped with its
tree, its tool server and a registry of its own, and that registry joins under its parent's, so the marketplaces form a
tree that mirrors the tree of instances.

## The marketplace is a repository

There is no backend. The registry is one file in a git repository, `registry.json`; a contribution is a pull request; a
child marketplace is a reference to another repository. An entry is data, a pointer, and never code anyone here runs:

| field | what it holds |
|---|---|
| `name` · `kind` · `repo` | what it is called, which kind of thing it is (`KINDS` in `registry.py`), and where it lives |
| `manifest` · `version` | the file that describes it there, and its version |
| `trust` | `unverified`, `verified` or `featured` |
| `provenance` | who added it and when, and who promoted it |

The registry itself names its `parent`, `null` at the root. A consumer sets a trust floor, and a search returns nothing
below it.

## What a contribution passes

1. A pull request adds an entry, and only `registry.json`.
2. The base branch's own copy of the gate judges it, read as data, in a job with a read-only token and no secrets: a
   contribution that changes only the registry never brings the gate that judges it, and no workflow with write access
   or a secret runs over what a stranger sent. That check is a help to the contributor and decides nothing, since a
   pull request may change the workflow too: the check that decides is the maintainer's, who runs the same gate in the
   source home before writing the entry there, and reads the entry, since a secret of a shape the gate does not know
   passes it.
3. The gate admits an entry only as `unverified` and only with its provenance. It refuses one that raises its own
   trust, removes an entry, changes anything of the registry but its entries, holds a secret of a shape it knows or a
   field that names a credential (it says which, never the secret), or changes anything of an entry a maintainer has promoted: its trust was given to what it pointed at.
4. What the gate admits is written into the registry of the marketplace's source home. Where the public repository is
   a mirror written whole at every release, as ChainCompiler's is, the pull request is closed and never merged, naming
   the release that carries the entry: merged there, it would be gone at the next publish.
5. A maintainer promotes an entry, by hand, and never automatically.

**Why there is no automatic merge.** The body of a skill is instructions a model will follow. A registry that agents
load from, and that merged what strangers sent by itself, would spread a planted instruction from one agent to the
next. So an entry waits as `unverified`, promotion is a person's act, and no agent runs a public skill without a
decision to trust it.

## Who published it

An entry's provenance travels up the federation with it, so a parent shows who added and who promoted what a child
lists. A signature that proves who published it, by the trust layer's keys, is a held idea (`DESIGN.md` §22).
