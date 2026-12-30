# chaincompiler-si — the navigator over what is made with ChainCompiler, and the MCP server its plugin runs

`chaincompiler-si` (import `si`) moves among what is made with [ChainCompiler](https://github.com/sancovp/chaincompiler), a
compiler-compiler for cognition: it walks, searches and reads trees of skills, and lists every agent made on a machine. It
builds nothing and runs no program.

- `walk` and `reachable` traverse a materialized skill tree by its breadcrumbs, and `read_skill` finds a skill by name
  anywhere in a tree;
- `tree_to_mcp` turns a tree into an MCP server launcher. It names the tree by its whole path on your computer: before the file goes to anybody, write it with `relative=True`,
  which finds the tree from where the file sits. `scaffold_repo` stamps a federated node repository from a tree, with such a launcher in it;
- `si.server` is the navigator, the MCP server the ChainCompiler plugin registers, with the tools `si_walk`,
  `si_reachable`, `si_read_skill`, `si_search` and `si_aioses`, run by the console command `si-server`;
- `si-stamp <name> <a tree's folder or an agent's> --out <folder>` stamps an instance from a terminal.

**Up to 0.8.21 it also held `interpret` and the server `si-build-server`,** which ran any Python they were given. Both are gone
since 0.8.22. A program of yours imports the packages themselves: `import accc, corcc, sccc, chainaios, skilltree`.

## Install

```bash
python3 -m venv chaincompiler-env
source chaincompiler-env/bin/activate
pip install chaincompiler-si
```

It brings [`chainaios`](https://pypi.org/project/chainaios/) and the chain compilers at the same release, and
`agent-skilltree` and `fastmcp` from PyPI. To run the server without installing anything into your own Python, run it
through uv, the way the ChainCompiler plugin launches it:

```bash
uvx --from chaincompiler-si si-server
```

To work on it, clone the [repository](https://github.com/sancovp/chaincompiler) and run `./install.sh`, which installs all
fifteen packages editable.

## Use

```python
from chainaios import make_gba
from si import reachable, read_skill

agent = make_gba("triage", "./triage-agent", atoms=["[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|"])
print(reachable(agent.root, "triage"))                 # every skill of its tree
print(read_skill(agent.root, "triage-attention"))      # one of them, by its name
```

## Its design

The repository's [`DESIGN.md`](https://github.com/sancovp/chaincompiler/blob/main/DESIGN.md) §14 (this package) and §16
(the plugin that launches its server).

## License

MIT.
