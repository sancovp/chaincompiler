"""Exchange — many skill trees in one repo, under a master.

An exchange manifest (JSON or YAML) lists member skill trees and a master name:

    name: my-exchange
    master: cc-master
    trees:
      - name: cognition
        manifest: trees/cognition.skilltree.json
      - name: writing
        manifest: trees/writing.skilltree.json

`build` materializes each member tree under `<repo>/trees/<name>/`, then writes a
MASTER root whose Read-breadcrumbs point into each member tree's root. The master
is itself a SkillTree-of-trees — the closure again: a tree whose first layer is
the set of member roots. `validate` checks every member tree AND the master's
cross-tree breadcrumbs.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import tempfile

from skilltree import Skill, SkillTree, Violation, crumbs, materialize, skill_name, walkable
from skilltree.materialize import node_skill_md


# What Claude Code acts on by itself in a skill's page. This package stands beneath `chaincompiler`, whose `skillpack` asks every page
# made there for the same; `packages/sccc/tests/test_choice_step.py` holds each of these to one pattern.
ACTS = re.compile(r"(?P<run>(?:^|(?<=[\s\ufeff]))!`|```!)|(?P<file>(?:^|(?<=[\s\ufeff]))@(?=\S))", re.M)


@dataclass
class Member:
    name: str
    manifest: str


@dataclass
class Exchange:
    name: str
    master: str
    trees: list[Member]
    base: Path                      # dir the manifest paths resolve against


def load_exchange(path: str | Path) -> Exchange:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix in (".yaml", ".yml"):
        import yaml
        data = yaml.safe_load(text)
    else:
        data = json.loads(text)
    return Exchange(
        name=data["name"],
        master=data.get("master", "master"),
        trees=[Member(m["name"], m["manifest"]) for m in data.get("trees", [])],
        base=p.resolve().parent,
    )


def _refuse_others(exchange: Exchange, repo: Path) -> None:
    """Refuse, before the first write, a place that holds something no exchange of ours put there."""
    trees = [repo / "trees" / m.name for m in exchange.trees]
    taken = [d for d in trees if d.exists() and not (d / "skilltree.json").is_file() and (not d.is_dir() or any(d.iterdir()))]
    if not (repo / "exchange.lock.json").is_file():
        taken += [p for p in [node_skill_md(repo, exchange.master)] if p.exists()]
    if taken:
        raise FileExistsError(f"{', '.join(map(str, taken))} there already and not made by this, so nothing was written. Name "
                              f"another folder")


def _pages(exchange: Exchange, repo: Path) -> dict[str, str]:
    """The sum of every page of an exchange that stands in `repo`: each member tree's, with its manifest, and the master's."""
    pages = [node_skill_md(repo, exchange.master), *(p for m in exchange.trees for name in ("SKILL.md", "skilltree.json")
                                                      for p in (repo / "trees" / m.name).rglob(name))]
    return {p.relative_to(repo).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted(pages) if p.is_file()}


def _refuse_changed(exchange: Exchange, repo: Path) -> None:
    """Refuse, before the first write, to write over a page somebody changed: by the sums the last build left in the lock, or, for one
    of an earlier version, which left none, wherever a page differs from what its own tree's manifest materializes to, or the master's from what would be
    written now."""
    lock = repo / "exchange.lock.json"
    if not lock.is_file():
        return
    told, now = json.loads(lock.read_text(encoding="utf-8")).get("wrote"), _pages(exchange, repo)
    if told is None:
        with tempfile.TemporaryDirectory() as aside:
            build(exchange, Path(aside) / "now")
            master = node_skill_md(repo, exchange.master).relative_to(repo).as_posix()
            told = {**now, master: _pages(exchange, Path(aside) / "now")[master]}
            for m in exchange.trees:
                if (repo / "trees" / m.name / "skilltree.json").is_file():
                    tree = SkillTree.load(repo / "trees" / m.name / "skilltree.json")
                    materialize(tree, Path(aside) / "stood" / "trees" / m.name)
            told |= {page: held for page, held in _pages(exchange, Path(aside) / "stood").items() if page.endswith("SKILL.md")}
    theirs = [page for page, held in now.items() if told.get(page, held) != held]
    if theirs:
        raise FileExistsError(f"{', '.join(theirs)} in {repo} changed since it was made here, or left no sign by which to tell, so nothing "
                              f"was written over it. To make it anew, move it away first, with your words in it")


def build(exchange: Exchange, repo_dir: str | Path, *, localize: bool = False) -> Path:
    """Materialize every member tree + the master. Returns the master SKILL.md path.
    Breadcrumbs are portable (relative to the repo) unless `localize=True`."""
    for said in (exchange.name, exchange.master, *(m.name for m in exchange.trees)):          # the file may be anybody's
        if ACTS.search(str(said)):
            raise ValueError(f"nothing was written: the name {said!r} holds what Claude Code acts on by itself as a skill's page loads, "
                             "before anybody reads it: a command in backquotes after `!`, a fence opened with `!`, or a file named after an `@`")
    repo = Path(repo_dir).resolve()                    # its pages name each other by paths, from one resolved place to another
    _refuse_others(exchange, repo)
    _refuse_changed(exchange, repo)
    members: list[tuple[str, Path]] = []   # (member name, member root SKILL.md)
    for m in exchange.trees:
        tree = SkillTree.load((exchange.base / m.manifest).resolve())
        tree_dir = repo / "trees" / m.name
        materialize(tree, tree_dir, localize=localize, in_place=True)
        members.append((m.name, node_skill_md(tree_dir, skill_name(tree.root)).resolve()))

    master_md = node_skill_md(repo, exchange.master)
    from skilltree.model import PORTABLE_NOTE, crumb_path
    lines = [f"- {name} (tree): Read `{crumb_path(root_md, repo, localize=localize)}`"
              for name, root_md in members]
    body = (f"Master of the **{exchange.name}** exchange — {len(members)} skill tree(s).\n\n"
            "## Trees — pick one and **Read** (the Read tool) into its root\n"
            "Only this master is loaded. Read a tree's root below to load it (a Bash `cat` won't); "
            "each tree then walks its own breadcrumbs." + ("" if localize else f" {PORTABLE_NOTE}")
            + "\n\n"
            + "\n".join(lines))
    Skill.new(exchange.master, f"master of the {exchange.name} exchange", body).write(master_md.parent)

    (repo / "exchange.lock.json").write_text(json.dumps(
        {"name": exchange.name, "master": exchange.master,
         "trees": [{"name": n, "root": crumb_path(r, repo, localize=localize)} for n, r in members],
         "wrote": _pages(exchange, repo)},
        indent=2), encoding="utf-8")
    return master_md


def validate(repo_dir: str | Path, exchange: Exchange) -> list[Violation]:
    repo = Path(repo_dir)
    out: list[Violation] = []
    # 1. each member tree can be walked; what else its author owes it is between him and SkillTree
    for m in exchange.trees:
        for v in walkable(repo / "trees" / m.name):
            out.append(Violation(v.severity, f"{m.name}/{v.where}", v.message))
    # 2. the master root + its cross-tree breadcrumbs
    master_md = node_skill_md(repo, exchange.master)
    if not master_md.is_file():
        out.append(Violation("error", exchange.master, f"missing master SKILL.md at {master_md}"))
        return out
    if not Skill.read(master_md.parent, errors="replace").has_frontmatter:
        out.append(Violation("error", exchange.master, "master SKILL.md lacks frontmatter"))
    found = {c.path.resolve() for c in crumbs(master_md.parent)}
    expected = {
        node_skill_md(repo / "trees" / m.name,
                      skill_name(SkillTree.load((exchange.base / m.manifest).resolve()).root)).resolve()
        for m in exchange.trees
    }
    for missing in expected - found:
        out.append(Violation("error", exchange.master, f"no master breadcrumb for tree root → {missing}"))
    for p in found:
        if not Path(p).is_file():
            out.append(Violation("error", exchange.master, f"dead master breadcrumb: `{p}` does not resolve"))
    return out


def is_valid(repo_dir: str | Path, exchange: Exchange) -> bool:
    return not any(v.severity == "error" for v in validate(repo_dir, exchange))
