# chaincompiler-market

ChainCompiler's marketplace (import `ccmarket`, command `ccmarket`): the exchange, the reports queue, and the registry
with its federation. Part of [ChainCompiler](https://github.com/sancovp/chaincompiler); its design is that repository's
`DESIGN.md` §15.

```
python3 -m venv chaincompiler-env
source chaincompiler-env/bin/activate
pip install chaincompiler-market
```

- **An exchange** holds several skill trees in one repository under one master: `ccmarket exchange build <manifest>
  <repo>`, `ccmarket exchange validate <manifest> <repo>` (exits 1 on any error). A manifest is JSON or YAML.
- **The reports queue** records a skill that was needed and missing, or should have been used: `ccmarket report-missed`,
  `ccmarket mark-problem`, `ccmarket reports`, `ccmarket resolve`. Several programs may file at once.
- **The registry** is the marketplace's one list (`registry.json`): entries that point at what was made, each
  `unverified`, `verified` or `featured`. It takes a skill, a tree, an exchange, a tool server, a child registry, and
  the five kinds an instance of ChainCompiler makes: an AIOS, a skillchain, a chain of reasoning, an attention chain and
  a syntax. `ccmarket registry publish|search|validate|promote`. A contribution may only add `unverified` entries; a
  maintainer promotes. A registry that lists child registries federates into a tree (`walk_federation`), and a child is
  admitted only when it names, as its parent, the registry that lists it — one naming no parent is refused like one
  naming another (`validate_federation`).
