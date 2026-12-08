"""gba.py — the General BanditAgent as a PERSISTENT native-CC AIOS (DESIGN.md §8, stage 1).

A GBA is a directory an agent *goes to and becomes*:

    <root>/
      CLAUDE.md                         the persona + the BanditChain loop (Select→exec|construct)
      .claude/skills/<domain>/SKILL.md   the LIVE SkillTree root (auto-loads; cat down to leaves)
      .claude/skills/.../                the gated AC/CoR/SC bodies, organized as Read-breadcrumbs
      kb/                                its own knowledge base (the reward record)
      .index.db                          the FTS5 search index (DERIVED, rebuildable)
      gba.json                           the tree manifest (so construct can re-materialize)

The minted gated bodies live in a sibling scratch (`.<name>.src/`, outside the indexed root) and are
referenced by `skill_src`, so `build_index` sees the tree and only the tree. The PERSISTENT artifact is
the AIOS dir; nothing is written to `/tmp`. `construct_into` mints a new chain, appends it to the tree,
re-materializes, and re-indexes — the Bandit's *construct* arm made to persist (DESIGN.md §8).
"""
from __future__ import annotations

import json
import os
import re
import shutil
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from types import SimpleNamespace
from typing import ClassVar, Tuple

from skilltree import Skill, SkillTree, TreeNode, materialize, validate, build_index, search as _tree_search

from .bandit import roll_up_algebra, domain_bandit
from .record import record_aios
from chaincompiler import skill_markdown, slugify   # the CC base
from chaincompiler.syntax import Field, Legend, Persona, Piece, Text, is_persona_text, register_syntax, rune_legend
from sccc.forge import files_below   # a folder read as an AIOS's walk reads it

# the skill that teaches the loop, shipped as this package's data (DESIGN.md §8) — the one copy every GBA receives,
# so an installed chainaios carries it as an editable one does
_BCS_SKILL = resources.files("chainaios") / "data" / "bandit-chain-system" / "SKILL.md"


@dataclass
class GBA:
    """A persistent General BanditAgent AIOS directory."""
    domain: str
    root: Path
    closed: bool
    report: dict = field(default_factory=dict)

    @property
    def claude_md(self) -> Path: return self.root / "CLAUDE.md"
    @property
    def skills_root(self) -> Path: return self.root / ".claude" / "skills"
    @property
    def rules_dir(self) -> Path: return self.root / ".claude" / "rules"
    @property
    def index_db(self) -> Path: return self.root / ".index.db"
    @property
    def manifest(self) -> Path: return self.root / "gba.json"
    @property
    def kb(self) -> Path: return self.root / "kb"


# ── the role blocks: persona syntaxes on APE's template (DESIGN.md §6 · §8) ──
EQUIPMENT = ("Your loop, your law, and your KB protocol are in your appended rules (`.claude/rules/`); your "
             "chains and the `bandit-chain-system` how-to are your skills (`.claude/skills/`).")


@register_syntax
class BanditRoleSyntax(Persona):
    """The bandit's role block, a GBA's `CLAUDE.md` when no persona is seated: who the agent is in its domain, then
    where its equipment is, in the rune chain, its legend carried."""
    SYNTAX: ClassVar[str] = "gba_bandit_role"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("identity", "equipment", "legend", "modes", "extra")
    LANGUAGE: ClassVar[str] = "rune"

    identity: Piece
    equipment: Piece = Field(default_factory=lambda: Text(text=EQUIPMENT))
    legend: Legend = Field(default_factory=rune_legend)


@register_syntax
class SeatedRoleSyntax(Persona):
    """A seated persona's role block, a GBA's `CLAUDE.md` when a chain of reasoning is seated at its root: who the
    agent is, then its melt-gauge, in the rune chain, its legend carried."""
    SYNTAX: ClassVar[str] = "gba_seated_role"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("identity", "gauge", "legend", "modes", "extra")
    LANGUAGE: ClassVar[str] = "rune"

    identity: Piece
    gauge: Piece
    legend: Legend = Field(default_factory=rune_legend)


@register_syntax
class LordRoleSyntax(Persona):
    """A branch lord's `CLAUDE.md`: who it is, its melt-gauge, its scope, and the way back up, in the rune chain,
    its legend carried."""
    SYNTAX: ClassVar[str] = "gba_lord"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("identity", "gauge", "scope", "up", "legend", "modes", "extra")
    LANGUAGE: ClassVar[str] = "rune"

    identity: Piece
    gauge: Piece
    scope: Piece
    up: Piece
    legend: Legend = Field(default_factory=rune_legend)


@register_syntax
class GivenRoleSyntax(Persona):
    """A role a caller gave as plain text (a profile's `role`), written as a GBA's `CLAUDE.md`: the text as its one
    section, in the rune chain, its legend carried."""
    SYNTAX: ClassVar[str] = "gba_given_role"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("role", "legend", "modes", "extra")
    LANGUAGE: ClassVar[str] = "rune"

    role: Piece
    legend: Legend = Field(default_factory=rune_legend)


def as_role(text: str) -> str:
    """A profile's role as the text a `CLAUDE.md` carries: a text a persona syntax rendered is written as it is; a
    role given as plain text renders through `GivenRoleSyntax`."""
    return text if is_persona_text(text) else GivenRoleSyntax(role=Text(text=text)).render()


# ── the CLAUDE.md = ONE role block (the domain invariant = the persona) ──────
def _role_block(domain: str, bandit_name: str) -> str:
    """The main role block: who the agent IS in this domain. The domain invariant.
    Everything else (the loop, the law, the KB protocol) is a rule block (see below),
    appended into the CLAUDE.md by Claude Code from `.claude/rules/`. Rendered through `BanditRoleSyntax`."""
    return BanditRoleSyntax(identity=Text(text="\n".join([
        f"# {bandit_name}",
        "",
        f"You are the **{bandit_name}**, the base agent of this directory: the **ChainSelector for "
        f"`{domain}`**. Given a task in `{domain}` you pick an arm — **select** a proven chain (exploit) "
        f"or **construct** a new one (explore).",
    ]))).render()


# ── the rule blocks (equipment): everything that ISN'T the role invariant ────
def default_rule_blocks(domain: str, root_node: str | None = None) -> dict[str, str]:
    """The four rule blocks every GBA writes by default — the loop, the law, the KB reward record,
    self-expansion — as {file name: body}, the bodies Claude Code appends to the CLAUDE.md from
    `.claude/rules/`. A custom `rule_blocks=` REPLACES these, so a caller that wants them kept
    passes `{**default_rule_blocks(domain), **its_own}`."""
    return {
        "01-bandit-loop.md": "\n".join([
            "# Rule: your default workflow is the loop flow-skill", "",
            f"Your default workflow is the **`{domain}-loop`** flow skill in your tree — find it "
            f"(`chaincompiler gba search <this-dir> loop`), Read it, and walk it "
            "(Task → Recall=Select(search→match) → Decide → Construct|Exec → Reward).",
            "",
            "**Opening a skill:** under each hit `gba search` prints the `SKILL.md` to open, relative to this "
            "directory. Open it with the Read tool at that path, never with `cat`: only the Read tool loads the "
            "role and the rules of the folder it enters.",
            "",
            "**Done is a check, never a feeling:** when the project you were given carries a done-check "
            "(`chaincompiler done show <project>`), the task is finished only when `chaincompiler done check "
            "<project>` exits 0. Until it does, keep the work moving — in your own chains, or handed to a sibling "
            "through its route.",
            "",
            "**Addressing:** every node has a coordinate (`0` → `0.1` → `0.1.1` …). "
            "`gba search <this-dir> \"<q>\" --scope 0.1` searches ONLY `0.1` + its descendants "
            "(*where you are = what you see*); add `--newest` to forward only the latest versions.",
            "**Attention-chain syntax** (for `gba construct`): `[Label] ⇒ [Label] ⇒ |Converge|` — each "
            "`[...]` is a **bare label** (one word/CamelCase, **no colon, no description inside the "
            "brackets**: `[Symptom]` ✓, `[Symptom: latency]` ✗ → parser error). `|...|` is the convergence.",
        ]),
        "02-the-law.md": "\n".join([
            "# Rule: everything is a skill", "",
            "Everything you make is a **skill** (a prompt): a chain (**SC**), an attention frame (**AC**), "
            "or a reasoning frame (**CoR**). Gate it — keep the **form** well-formed (the anti-melt gate) — "
            "fit it into the tree, re-index. **Never judge content; always gate form.**",
        ]),
        "03-kb-reward.md": "\n".join([
            "# Rule: the KB reward record", "",
            "Keep a knowledge base under `kb/`: one note per topic, each headed with a grade "
            "(🏆 ✅ ⚠️ ❌) = the reward. On a new task, surface your best-graded prior chains first "
            "(that is `Recall`). When a chain earns 🏆 twice, file a goldenization request (`goldenreq`) with the graded notes as evidence — it becomes golden only on an accepted verdict, never by itself; demote ❌ out of Recall.",
        ]),
        "04-self-expansion.md": "\n".join([
            "# Rule: place + expand (never drop a skill flat)", "",
            "Every skill you make is **placed, not dropped**: gate it → place it in the tree with a "
            "coordinate (`chaincompiler gba construct <this-dir> …` does this + re-indexes). A new domain or role "
            "that needs an agent of its own is a **sibling agent**, never a chain inside you: `chaincompiler gba "
            "mint <this-dir> <name> -a …` makes it beside your folder, with its own loop, index and `kb/`, and "
            "places a route to it in your tree. Minting is granted, never yours by default: the command refuses "
            "until the one you work for has granted it to you. When you need it, say so in your result and name "
            "your folder; the grant is theirs to give, and you never give it to yourself. When you *improve* a skill, bump its `version:` "
            "(keep the old as history); search forwards to the newest (`gba search … --newest`). Full "
            "protocol: the home-level **`adding-a-skill`** skill. This is how the tree self-expands.",
        ]),
    }


def _portable(d: dict, base: Path) -> dict:
    """A copy of a tree dict whose `skill_src` paths are RELATIVE to `base` (the GBA root), so
    the persisted `gba.json` names no machine's path. `_resolved` is the inverse."""
    out = dict(d)
    s = out.get("skill_src")
    if s and os.path.isabs(s):
        out["skill_src"] = Path(os.path.relpath(os.path.abspath(s), os.path.abspath(base))).as_posix()
    out["children"] = [_portable(c, base) for c in d.get("children", [])]
    return out


def _resolved(d: dict, base: Path) -> dict:
    """A copy of a tree dict whose relative `skill_src` paths are resolved against `base`."""
    out = dict(d)
    s = out.get("skill_src")
    if s and not os.path.isabs(s):
        out["skill_src"] = os.path.normpath(os.path.join(os.path.abspath(base), s))
    out["children"] = [_resolved(c, base) for c in d.get("children", [])]
    return out


def _node_from(d: dict) -> TreeNode:
    return TreeNode(d["name"], d.get("kind", "skill"), description=d.get("description"),
                    skill_src=d.get("skill_src"),
                    children=[_node_from(c) for c in d.get("children", [])])


def _reindex(gba: GBA) -> int:
    """Rebuild the FTS5 index over the WHOLE live tree (materialize spreads child nodes as
    siblings under root, so we rglob root, not just .claude/skills). DERIVED + persisted."""
    if gba.index_db.exists():
        gba.index_db.unlink()
    con = build_index(gba.root, db_path=str(gba.index_db))
    n = con.execute("SELECT count(*) FROM skills").fetchone()[0]
    con.close()
    return n


def _missing_sources(d: dict) -> list[str]:
    """Every `skill_src` in a tree dict whose folder holds no SKILL.md."""
    s = d.get("skill_src")
    own = [s] if s and not (Path(s) / "SKILL.md").is_file() else []
    return own + [m for c in d.get("children", []) for m in _missing_sources(c)]


def _refuse_missing_sources(gba: GBA, tree_dict: dict) -> None:
    missing = _missing_sources(tree_dict)
    if missing:
        raise FileNotFoundError(
            f"cannot rebuild the GBA at {gba.root}: {len(missing)} source(s) missing — {missing}. "
            f"A GBA rebuilds only together with its sibling `.{gba.root.name}.src/` folder.")


def _materialize_in_place(tree: SkillTree, root: Path) -> None:
    """Materialize `tree` as the contents of `root` while `root` and every folder the new tree still has stay the
    folders they were. `materialize` deletes the folder it writes and makes a new one, and a shell standing in a
    deleted folder has no working directory — at the root or in a branch an agent read into; so the tree is written
    into a sibling folder and merged in: a folder both hold is kept and merged, a file is replaced, and what the
    new tree no longer has is removed last, once everything new is in place. `root`'s `kb/` is never touched."""
    build = root.parent / f".{root.name}.build"
    if build.exists():
        shutil.rmtree(build)
    materialize(tree, build, coords=True)
    root.mkdir(parents=True, exist_ok=True)
    _merge_folder(build, root, keep=("kb",))
    shutil.rmtree(build)


def _is_folder(path: Path) -> bool:
    return path.is_dir() and not path.is_symlink()


def _remove(path: Path) -> None:
    shutil.rmtree(path) if _is_folder(path) else path.unlink()


def _merge_folder(src: Path, dst: Path, keep: tuple[str, ...] = ()) -> None:
    """Make `dst` hold what `src` holds, moving `src`'s entries in: a folder in both is merged, anything else is
    replaced, and an entry only `dst` has is removed after the new ones are in — but for the names in `keep`."""
    names = set()
    for new in sorted(src.iterdir()):
        names.add(new.name)
        old = dst / new.name
        if _is_folder(new) and _is_folder(old):
            _merge_folder(new, old)
            continue
        if old.exists() or old.is_symlink():
            _remove(old)
        shutil.move(str(new), str(old))
    for old in list(dst.iterdir()):
        if old.name not in names and old.name not in keep:
            _remove(old)


def _apply_tree(gba: GBA, tree_dict: dict) -> tuple[int, int, int]:
    """The ONE path for any tree change. The folder's contents are written anew while the folder itself and its
    `kb/` stay in place; the seat definitions under `.claude/agents` are carried across, and the role, the rules,
    the manifest and the bandit-chain-system skill are written again, then the index.
    Refuses a tree whose sources are missing: materialize would write a stub in place of each
    missing body, silently. Returns (violations, indexed_skills, lords)."""
    _refuse_missing_sources(gba, tree_dict)
    # 1. carry the seat definitions (.claude/agents) across the rewrite; kb/ is never touched.
    #    (CLAUDE.md / .claude/rules are regenerated below from the profile.)
    agents_bak = gba.root.parent / f".{gba.root.name}.agentsbak"
    agents_dir = gba.root / ".claude" / "agents"
    if agents_dir.exists():
        if agents_bak.exists():
            shutil.rmtree(agents_bak)
        shutil.copytree(agents_dir, agents_bak)

    registry = gba.root / "registry.json"
    old_registry = registry.read_text(encoding="utf-8") if registry.is_file() else None

    # 2. materialize the live tree as the AIOS root's contents, the root folder kept in place.
    #    coords=True ADDRESSES every node (root 0, children 0.1/0.2, …): the coord is baked into the
    #    name/desc, so the index carries it and search can be SCOPED to a subtree — "where you are
    #    determines what you see exposed" (DESIGN.md §10, the coordinates).
    _materialize_in_place(SkillTree(_node_from(tree_dict)), gba.root)
    viol = validate(gba.root)
    if agents_bak.exists():                                   # restore seat subagent defs (HBA)
        shutil.copytree(agents_bak, gba.root / ".claude" / "agents", dirs_exist_ok=True)
        shutil.rmtree(agents_bak)

    # 3. restore the sidecars (the manifest carries `domain` + an optional `_profile` — a custom
    #    role block / rule set, e.g. for an HBA — so identity survives every re-materialize)
    gba.manifest.write_text(json.dumps({"domain": gba.domain, **_portable(tree_dict, gba.root)}, indent=2))
    prof = tree_dict.get("_profile") or {}
    rules = prof.get("rules") or default_rule_blocks(gba.domain, tree_dict["name"])
    gba.claude_md.write_text(_root_role(gba.domain, tree_dict))             # CLAUDE.md = role block
    gba.rules_dir.mkdir(parents=True, exist_ok=True)                        # equipment: the rule blocks
    for fname, body in rules.items():
        (gba.rules_dir / fname).write_text(body)
    if not gba.kb.exists():
        gba.kb.mkdir()
        (gba.kb / "README.md").write_text(
            f"# {gba.domain} KB\n\nReward record. One note per topic, each headed with a grade "
            f"(🏆 ✅ ⚠️ ❌). See ../CLAUDE.md for the loop.\n")
    Skill.parse(_BCS_SKILL.read_bytes().decode("utf-8")).write(gba.skills_root / "bandit-chain-system")  # its bytes

    # 4. THE LORDS — every `_lord` branch gets its own CLAUDE.md, so the tree is a
    #    FOREST OF LORDS you descend INTO (rule 01) and not one lord holding N described
    #    personas. Written after materialize because materialize rmtree's the root.
    lords = _write_lords(tree_dict, gba.root, gba.root)

    # 5. the instance's own marketplace: it lists itself and every chain it holds (DESIGN.md §15)
    _publish_own(gba, old_registry)

    # 6. the persisted, rebuildable index
    n = _reindex(gba)
    return len(viol), n, lords


def _publish_own(gba: GBA, old_registry: str | None) -> None:
    """Write the instance's own `registry.json`: the AIOS itself and each chain of its materialized tree, by kind.
    The folder is written anew on every rebuild, so the registry is too; an entry keeps the trust and the
    provenance it had."""
    from ccmarket import publish
    reg = gba.root / "registry.json"
    if old_registry is not None:
        reg.write_text(old_registry, encoding="utf-8")
    kinds = {"sc": "skillchain", "cor": "cor", "ac": "ac"}
    listed = {gba.root.name}
    publish(reg, gba.root.name, ".", kind="aios", repo=".", by=gba.domain, registry_name=gba.root.name,
            now="made")
    tree = json.loads((gba.root / "skilltree.json").read_text(encoding="utf-8"))["skilltree"]

    def walk(node: dict, node_dir: Path) -> None:
        kind = kinds.get(node.get("kind"))
        if kind:
            name = f"{node['coord']}-{node['name']}"
            where = (node_dir / ".claude" / "skills" / name).relative_to(gba.root).as_posix()
            publish(reg, name, where, kind=kind, repo=".", by=gba.domain, now="made")
            listed.add(name)
        for c in node.get("children", []):
            walk(c, node_dir / c["name"])

    walk(tree, gba.root)
    data = json.loads(reg.read_text(encoding="utf-8"))
    data["entries"] = [e for e in data["entries"] if e["name"] in listed]     # a chain no longer held is not listed
    reg.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _root_role(domain: str, tree_dict: dict) -> str:
    """The role block a GBA's `CLAUDE.md` carries, from its manifest's profile: a role the caller gave, written as a
    persona text; a persona seated at the root, rendered from its data; else the bandit's role block."""
    prof = tree_dict.get("_profile") or {}
    if prof.get("role"):
        return as_role(prof["role"])
    if prof.get("persona"):
        return _persona_role_block(domain, SimpleNamespace(**prof["persona"]))
    return _role_block(domain, domain_bandit(domain).name)


def _persona_role_block(domain: str, persona) -> str:
    """A role block derived from a CUSTOM CoR persona (not the bandit): who you ARE in this
    domain, with the melt-gauge loop (the ordered moves; the last is the held convergence).
    Rendered through `SeatedRoleSyntax`; `persona` is anything with a `name`, a `blurb` and `moves` named."""
    moves = " → ".join(m if isinstance(m, str) else m.name for m in persona.moves)
    return SeatedRoleSyntax(
        identity=Text(text="\n".join([
            f"# {persona.name}",
            "",
            f"You are the **{persona.name}**, the base agent of this directory: the compiled "
            f"chain-of-reasoning for `{domain}`. {persona.blurb}.",
        ])),
        gauge=Text(text=(
            f"Your reasoning is the melt-gauge **{moves}** — perform the moves in order on every "
            "task (the last move is your held convergence; skipping or scrambling them = the persona "
            "is melting). Your loop, your law, and your KB protocol are in your appended rules "
            "(`.claude/rules/`); your chains and the `bandit-chain-system` how-to are your skills "
            "(`.claude/skills/`)."))).render()


def _lord_block(lord: dict, *, coord: str | None, gba_root: Path, n_children: int,
                node_dir: Path | None = None) -> str:
    """The branch lord's own `CLAUDE.md` — who you BECOME by reading into this dir.

    Scoped, not a copy of the root: it carries this seat's melt-gauge, its curation scope
    (`--scope <coord>` = *where you are is what you see*), and the way back UP to the domain
    frame — so every region stays reachable from every other (rule 01's traversability clause).
    Paths are relative to THIS folder (the lord's dir), so the file names no machine's path."""
    moves = " → ".join(lord["moves"])
    up = (Path(os.path.relpath(os.path.abspath(gba_root), os.path.abspath(node_dir))).as_posix()
          if node_dir is not None else str(gba_root))
    return LordRoleSyntax(
        identity=Text(text="\n".join([
            f"# {lord['name']}",
            "",
            f"You are the **{lord['name']}**, the lord of this branch of `{lord['domain']}`. "
            f"{lord['blurb']}.",
        ])),
        gauge=Text(text=(
            f"Your reasoning is the melt-gauge **{moves}** — perform the moves in order on every "
            "task (the last move is your held convergence; skipping or scrambling them = the "
            "persona is melting).")),
        scope=Text(text="\n".join([
            "## Your scope",
            "",
            f"You curate THIS subtree ({n_children} frame(s) below) — your chains are in "
            "`.claude/skills/`, and they loaded when you read in here."
            + (f" Search only your own region, from this folder: `chaincompiler gba search {up} \"<q>\" "
               f"--scope {coord}`." if coord else ""),
        ])),
        up=Text(text="\n".join([
            "## Up",
            "",
            f"Read `{up}/CLAUDE.md` (relative to this folder) for the domain frame, the loop, the law, and the KB "
            "protocol. You are a seat inside it — return what you produced; do not re-plan the whole "
            "task from here.",
        ]))).render()


def _lord_texts(node: dict, node_dir: Path, gba_root: Path) -> list[tuple[Path, str]]:
    """The `CLAUDE.md` of every branch carrying a `_lord`, as (its folder, its text), each lord's coordinate read from
    the materialized tree on disk."""
    out: list[tuple[Path, str]] = []
    lord = node.get("_lord")
    if lord and node_dir.resolve() != gba_root.resolve():
        skills = node_dir / ".claude" / "skills"
        hit = next(iter(sorted(skills.glob(f"*-{node['name']}"))), None)   # coord from ground truth
        coord = hit.name.split("-", 1)[0] if hit else None
        out.append((node_dir, _lord_block(lord, coord=coord, gba_root=gba_root,
                                          n_children=len(node.get("children", [])), node_dir=node_dir)))
    for child in node.get("children", []):
        out += _lord_texts(child, node_dir / child["name"], gba_root)
    return out


def _write_lords(node: dict, node_dir: Path, gba_root: Path) -> int:
    """Emit a `CLAUDE.md` at every branch carrying a `_lord` (post-materialize, since
    `materialize` rmtree's the root). Returns how many lords were seated."""
    lords = _lord_texts(node, node_dir, gba_root)
    for folder, text in lords:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "CLAUDE.md").write_text(text)
    return len(lords)


def role_texts(root: str | Path) -> dict[str, str]:
    """The persona texts a GBA's every rebuild writes (`_apply_tree`), read from its own manifest and its materialized
    tree, as {path relative to the folder: text}: its role block, `CLAUDE.md`, and the `CLAUDE.md` of each branch lord.
    Its sources are not read, so an agent whose sources are gone is still answered. A committed agent whose files
    differ from these holds a persona text its writer no longer writes."""
    root = Path(root).resolve()
    manifest = json.loads((root / "gba.json").read_text(encoding="utf-8"))
    domain = manifest.get("domain", manifest.get("name", root.name))
    texts = {"CLAUDE.md": _root_role(domain, manifest)}
    for folder, text in _lord_texts(manifest, root, root):
        texts[(folder / "CLAUDE.md").relative_to(root).as_posix()] = text
    return texts


def _node_dict(domain: str, sysd, *, root: bool, persona=None) -> dict:
    """Build a tree manifest node from a rolled-up BanditChainSystem (skill_src = gated bodies).
    `persona` (a custom CoR seat) overrides the default domain bandit for the node's name/blurb.

    A NON-root node carries `_lord` — the persona's identity + moves — so `_apply_tree` can
    re-emit that branch's own `CLAUDE.md` after every re-materialize. That is what makes the
    branch a LORD you can descend INTO and BECOME (rule 01: *a branch becomes an actual lord
    when it carries a CLAUDE.md at that dir*), rather than a persona merely DESCRIBED in a
    skill. The root's persona needs none — it IS the root role block."""
    seated = persona is not None          # the WARRANT: a caller seated a bespoke CoR here
    persona = persona or domain_bandit(domain)
    cor = {"name": slugify(persona.name) if root else slugify(f"{domain}-cor"), "kind": "cor",
           "description": persona.blurb, "skill_src": str(sysd.cor.parent),
           "children": [{"name": p.parent.name, "kind": "ac",
                         "description": f"attend ({domain})", "skill_src": str(p.parent)}
                        for p in sysd.ac]}
    if root:
        return {"name": slugify(domain), "kind": "sc",
                "description": f"{domain} — {persona.blurb}", "skill_src": str(sysd.sc.parent),
                "children": [cor]}
    # THE WARRANT for a lord (rule 01: grow lords on warrant, never one-per-leaf) — a caller
    # SEATED a distinct persona here, so this branch deserves its own curator. A sub-domain
    # that took the default bandit gets NO lord: it is the root lord's own region, curated
    # from above by `search --scope <coord>`.
    if seated:
        cor["_lord"] = {"name": persona.name, "blurb": persona.blurb, "domain": domain,
                        "moves": [m.name for m in persona.moves]}
    return cor


def _loop_flow(domain: str) -> str:
    """The BanditChain default workflow, as a walkable FLOW-skill (so the agent's skillchain lives IN
    the tree, not only as a rule). Mirrors the COG's flow skill — agent = persona+skills+skillchain+tree."""
    return "\n".join([
        f"This is your **default workflow** for `{domain}` — the BanditChain. Walk it on every task; "
        "it is a flow, not a function.",
        "",
        "1. **Task** — frame what's being asked.",
        "2. **Recall = Select (search → neural-match)** — `chaincompiler gba search <this-dir> \"<query>\"` "
        "(`--scope <coord>` to look only in your region; `--newest` for the latest versions). Read the "
        "hits and intuitively pick the best fit.",
        "3. **Decide** — a fit → **exec** it. Nothing fits → **construct**.",
        "4. **Construct** — `chaincompiler gba construct <this-dir> <name> \"[Focus] ⇒ [Focus] ⇒ |Converge|\"` "
        "(gated + coord-addressed + re-indexed; follow the `adding-a-skill` discipline — place it, AIOS it).",
        "5. **Execute** — run the chosen/built chain.",
        "6. **Reward** — write a graded note to `kb/`. Your KB + tree ARE your policy.",
    ])


_NAMED_ATOM = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9 _-]*?)\s*=\s*(.+)$", re.S)


def named_atoms(domain: str, atoms: list[str], *, taken: tuple[str, ...] = ()) -> list[str] | dict[str, str]:
    """Read the name each attention chain is given: `<name>=<chain>` names the chain `<name>`, and a chain written
    alone keeps the name the roll-up gives it (`<domain>-attention`, or `<domain>-attention-<n>` when several are
    unnamed). A list with no named chain is returned as it came. A chain's own text never holds `=` before its first
    bracket, so the split is exact. Raises `ValueError` for a name given twice, and for a name the tree already uses
    (`taken`): two nodes of one name would be one folder."""
    parsed: list[tuple[str | None, str]] = []
    for a in atoms:
        head = a.split("[", 1)[0].split("|", 1)[0]          # what stands before the chain's first bracket or bar
        if "=" not in head:
            parsed.append((None, a))
            continue
        m = _NAMED_ATOM.match(a)
        chain = m.group(2).strip() if m else ""
        if not m or not chain or chain.startswith("=") or not slugify(m.group(1)):
            raise ValueError(f"cannot read the name of the attention chain {a!r}: write <name>=<chain>, the name in "
                             f"letters, digits, spaces, '-' and '_', the chain after one '='")
        parsed.append((m.group(1), chain))
    if not any(name for name, _ in parsed):
        return atoms
    unnamed = sum(1 for name, _ in parsed if name is None)
    out: dict[str, str] = {}
    n = 0
    for name, chain in parsed:
        if name is None:
            n += 1
            name = f"{domain}-attention" if unnamed == 1 else f"{domain}-attention-{n}"
        name = slugify(name)
        if name in out:
            raise ValueError(f"two attention chains would be named '{name}': give each chain its own name")
        if name in taken:
            raise ValueError(f"an attention chain cannot be named '{name}': the agent already has a node of that "
                             f"name, and two nodes of one name would be one folder")
        out[name] = chain
    return out


# ── make a GBA (the keystone: a persistent AIOS, not /tmp) ───────────────────
def make_gba(domain: str, root: str | Path, *, atoms: list[str] | dict, blurb: str = "",
             role_block: str | None = None, rule_blocks: dict | None = None,
             persona=None, seats: list | None = None) -> GBA:
    """Emit a persistent GBA AIOS dir: CLAUDE.md + live SkillTree + persisted index + KB.
    `role_block` / `rule_blocks` override the defaults (e.g. an HBA) and persist as a `_profile`
    in the manifest, so they survive every re-materialize (construct doesn't clobber identity).
    `persona` (a custom `corcc` `PersonaSpec`) seats a real chain-of-reasoning as the GBA's CoR
    instead of the generic domain bandit (the melt-gauge seam, chainaios cc3af4e); when given
    without an explicit `role_block`, the CLAUDE.md role is derived from that persona's moves.
    `atoms` is the agent's attention chains: a list, each `<name>=<chain>` to name it or a chain alone
    (`named_atoms`), or a dict `name -> chain`.
    `seats` is every further chain of reasoning the agent holds beside `persona` (a persona bundle with several
    CoRs): each is seated as a branch of its own — a lord with its own `CLAUDE.md`, its CoR and one attention
    chain, its own moves in order — so reading into that branch is becoming that persona (`seat_persona`). A seat
    that cannot be seated is refused here, before anything is written."""
    for seat in seats or []:
        seat_chain(seat)
    if isinstance(atoms, list):
        atoms = named_atoms(domain, atoms, taken=(
            slugify(domain), slugify(f"{domain}-loop"), slugify((persona or domain_bandit(domain)).name)))
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    src = root.parent / f".{root.name}.src"           # gated bodies, OUTSIDE the indexed root
    src.mkdir(parents=True, exist_ok=True)
    # a persona seated with no role given is kept as data in the profile, so every rebuild renders its role block
    seated = ({"name": persona.name, "blurb": persona.blurb, "moves": [m.name for m in persona.moves]}
              if persona is not None and role_block is None else None)

    # CONSTRUCT the closed AC/CoR/SC algebra (gated bodies land in `src`, which persists)
    sysd = roll_up_algebra(domain, atoms, db=str(src / ".cc.db"),
                           skills_dir=str(src / "skills"), out_dir=str(src / "dist"),
                           persona_root=str(src / "personas"), blurb=blurb, persona=persona)
    tree_dict = _node_dict(domain, sysd, root=True, persona=persona)

    # the default workflow, as a flow-skill IN the tree (agent = persona + skills + skillCHAIN + skilltree)
    loop_src = src / "loop"
    Skill.parse(skill_markdown(f"{domain}-loop", f"the {domain} default workflow (BanditChain) — walk it",
                               _loop_flow(domain))).write(loop_src)
    tree_dict["children"].append({
        "name": slugify(f"{domain}-loop"), "kind": "sc",
        "description": f"the {domain} default workflow — walk it", "skill_src": str(loop_src)})

    if role_block or rule_blocks or seated:
        tree_dict["_profile"] = {"role": role_block, "rules": rule_blocks}
        if seated:
            tree_dict["_profile"]["persona"] = seated

    gba = GBA(domain=domain, root=root, closed=sysd.closed, report=dict(sysd.report))
    viol, n, lords = _apply_tree(gba, tree_dict)
    gba.report.update({"violations": viol, "indexed_skills": n, "lords": lords,
                       "persistent": True, "root": str(root)})
    gba.closed = sysd.closed and viol == 0
    seated = [seat_persona(gba, p) for p in (seats or [])]
    if seated:
        gba.report["seats"] = [p.name for p in seats]
        gba.closed = gba.closed and all(s.closed for s in seated)
    try:                                       # the navigator's record of every AIOS made here; an agent is made
        record_aios(root, domain=domain)        # whether or not its row could be written, and the report says which
        gba.report["recorded"] = True
    except OSError as exc:
        gba.report["recorded"], gba.report["record_error"] = False, str(exc)
    return gba


# ── construct INTO a live GBA (the Bandit's explore arm, persisted) ──────────
def construct_into(gba: GBA, name: str, atoms: list[str], *, blurb: str = "", persona=None):
    """Mint a new AC/CoR/SC chain system, append it to the GBA's tree, re-materialize + re-index.
    The output PERSISTS into the agent's own directory (DESIGN.md §8). Returns the
    BanditChainSystem (so a Challenger can gate its `.report['sequence']`). `persona` seats a
    custom CoR for the constructed subsystem — e.g. a minted character's own reasoning (the
    Aegis `SDNA_Synth` arm: each new character constructed carries its OWN persona, not the bandit).
    Each atom is `<name>=<chain>` to name its chain, or a chain alone (`named_atoms`)."""
    src = gba.root.parent / f".{gba.root.name}.src"
    if isinstance(atoms, list):
        # every chain and persona of the agent is one folder of `src/skills`, whichever make or construct wrote it,
        # so a name any of them holds is taken
        held = tuple(p.name for p in (src / "skills").iterdir() if p.is_dir()) if (src / "skills").is_dir() else ()
        atoms = named_atoms(name, atoms, taken=(
            slugify(name), slugify(f"{name}-cor"), slugify((persona or domain_bandit(name)).name), *held))
    tree_dict = _resolved(json.loads(gba.manifest.read_text()), gba.root)
    _refuse_missing_sources(gba, tree_dict)            # before minting anything into `src`
    sysd = roll_up_algebra(name, atoms, db=str(src / ".cc.db"),
                           skills_dir=str(src / "skills"), out_dir=str(src / "dist"),
                           persona_root=str(src / "personas"), blurb=blurb, persona=persona)
    tree_dict["children"].append(_node_dict(name, sysd, root=False, persona=persona))
    _, n, lords = _apply_tree(gba, tree_dict)
    gba.report.update({"indexed_skills": n, "lords": lords})
    return sysd


def grant_file(root: str | Path) -> Path:
    """Where an agent's mint grant is kept: `.<name>.mint-grant.json` beside its folder, never inside it. A seated
    agent's commands write only inside its own folder and the project it was given, so it cannot write its own."""
    root = Path(root)
    return root.parent / f".{root.name}.mint-grant.json"


def may_mint(gba: GBA) -> bool:
    """Whether the making of sibling agents was granted to this agent: the grant file beside its folder names it,
    who accepted and on which request. Only an accepted `mint-grant` request writes that file (goldenreq's effect) —
    never the agent's maker, and never the agent; nothing inside the agent's own folder counts as a grant."""
    try:
        grant = json.loads(grant_file(gba.root).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return (isinstance(grant, dict) and grant.get("agent") == gba.root.name
            and bool(grant.get("by")) and bool(grant.get("request")))


def _tree_names(node: dict) -> set[str]:
    return {node.get("name")} | {n for c in node.get("children", []) for n in _tree_names(c)}


def spawn_sibling(gba: GBA, name: str, atoms: list[str] | dict, *, blurb: str = "", persona=None,
                  role_block: str | None = None, rule_blocks: dict | None = None) -> GBA:
    """Mint NAME as an agent of its own beside this one, and place a route to it in this agent's tree.

    The minted agent is a whole GBA (`make_gba`) in the folder next to the minter's — its own role, loop, chains,
    index and `kb/` — and the minter's tree gains one skill, the route, whose body says where the sibling is and that
    reading into its folder is becoming it. Nothing of the sibling is copied into the minter: `construct_into` grows
    an agent's own chains, and this makes another agent. The sibling is made without the grant; it asks for its own.

    Refused, before anything is written: an agent the making of siblings was not granted to (`PermissionError`), a
    name with no letter or digit, and a route name the minter's tree already holds (`ValueError`), and a name whose
    folder, sources or grant file already stand beside the minter (`FileExistsError`). A mint that fails part-way
    removes what it made and leaves the minter's manifest as it was. Returns the sibling; its report's `route` names
    the skill placed."""
    if not may_mint(gba):
        raise PermissionError(
            f"minting was not granted to the agent at {gba.root}. A person grants it, never the agent: "
            f"`goldenreq file mint-grant {gba.root} --requester <the agent's name>`, then "
            f"`goldenreq accept <the request> --by <your own name>`")
    if not re.search(r"[A-Za-z0-9]", name or ""):
        raise ValueError(f"cannot mint {name!r}: an agent's name needs a letter or a digit")
    slug = slugify(name)
    home = gba.root.parent
    sibling, sibling_src = home / slug, home / f".{slug}.src"
    for taken in (sibling, sibling_src, grant_file(sibling)):
        if taken.exists():
            raise FileExistsError(f"cannot mint {name!r}: {taken.name} already stands beside the agent")
    route = slugify(f"to-{name}")
    before = gba.manifest.read_text()
    tree_dict = _resolved(json.loads(before), gba.root)
    _refuse_missing_sources(gba, tree_dict)
    if route in _tree_names(tree_dict):
        raise ValueError(f"cannot mint {name!r}: the agent's tree already holds a skill named {route!r}")
    route_src = home / f".{gba.root.name}.src" / "routes" / route
    try:
        made = make_gba(name, sibling, atoms=atoms, blurb=blurb, persona=persona, role_block=role_block,
                        rule_blocks=rule_blocks)
        described = f"route to the sibling agent {slug} — an agent of its own beside this one"
        Skill.parse(skill_markdown(route, described, "\n".join([
            f"# Route to the sibling agent `{slug}`", "",
            f"`{slug}` is an agent of its own, minted by this one. Its folder is `../{slug}/`, beside this agent's "
            f"folder, with its own role, loop, chains, index and `kb/`. None of it is a chain of this agent.", "",
            f"- To hand it a task, or to become it: Read `../{slug}/CLAUDE.md`, a path relative to this agent's "
            f"folder. Reading into its folder loads its role and its rules, and that is the switch of identity.",
            f"- To see what it holds: `chaincompiler gba search ../{slug} \"<words>\"`.",
            f"- What it makes it places in its own tree and records in its own `kb/`. This agent's tree holds only "
            f"this route.",
            f"- A task handed across this route is finished when the project's done-check passes "
            f"(`chaincompiler done check <project>`), whichever agent did the last of it."]))).write(route_src)
        tree_dict["children"].append({"name": route, "kind": "skill", "description": described,
                                      "skill_src": str(route_src)})
        _, n, lords = _apply_tree(gba, tree_dict)
    except Exception:
        for left in (sibling, sibling_src, route_src):    # none of them stood before this call
            if left.exists():
                shutil.rmtree(left)
        if gba.manifest.read_text() != before:            # the minter as it was: its tree without the route
            _apply_tree(gba, _resolved(json.loads(before), gba.root))
        raise
    gba.report.update({"indexed_skills": n, "lords": lords})
    made.report["route"] = route
    return made


def seat_persona(gba: GBA, persona):
    """Seat one more chain of reasoning in a live GBA, as a branch of its own: the persona's CoR, and under it one
    attention chain that is the persona's own moves in order, the last one held — the inner template its spoken
    chain performs. The branch is a lord (`construct_into` with `persona=`), named for the persona. Returns the
    BanditChainSystem `construct_into` returns."""
    return construct_into(gba, slugify(persona.name), [seat_chain(persona)], blurb=persona.blurb, persona=persona)


def seat_chain(persona) -> str:
    """The attention chain a seated persona's branch carries: its moves in order, the last one held. Raises
    `ValueError` for a persona that cannot be seated — fewer than two moves, or a move with no letter or digit in
    its name — so a maker checks every seat before it writes anything."""
    labels = ["".join(w[:1].upper() + w[1:] for w in re.findall(r"[A-Za-z0-9]+", m.name)) for m in persona.moves]
    if len(labels) < 2 or not all(labels):
        raise ValueError(f"cannot seat the persona {persona.name!r}: it needs two moves or more, each with a name "
                         f"in letters or digits")
    return " ⇒ ".join(f"[{label}]" for label in labels[:-1]) + f" ⇒ |{labels[-1]}|"


def search(gba: GBA, query: str, *, scope_coord: str | None = None, limit: int = 5,
           newest_only: bool = False) -> list[dict]:
    """Select's search half: BM25 over the GBA's live tree (the agent does the neural-match).
    `scope_coord` restricts to a subtree (`0.1` → only `0.1` + descendants) — where you are = what you
    see. `newest_only` forwards only the newest `version` per logical skill — the self-expansion routing. SkillTree's
    search hands a query's words to FTS5 unquoted, so it raises on a query with no word and on an operator word (`NOT`,
    `AND`); this door sends it the query's words alone, lowercased — FTS5's operators are capitals and its index folds
    case — and answers a query with no word with nothing."""
    words = re.findall(r"\w+", query.lower())
    if not words:
        return []
    con = build_index(gba.root, db_path=":memory:")
    hits = _tree_search(con, " ".join(words), scope_coord=scope_coord, limit=limit, newest_only=newest_only)
    con.close()
    return hits


def rebuild_gba(root: str | Path) -> tuple[int, int, int]:
    """Write a GBA again from its own manifest, its sources beside it — the one path every tree change takes
    (`_apply_tree`), here with the tree it already holds, so a generator's change or a new release reaches what it wrote.
    Returns (violations, indexed_skills, lords)."""
    g = load_gba(root)
    return _apply_tree(g, _resolved(json.loads(g.manifest.read_text()), g.root))


def load_gba(root: str | Path) -> GBA:
    """Re-open an existing GBA from disk (cold) by reading its manifest."""
    root = Path(root).resolve()
    man = json.loads((root / "gba.json").read_text())
    return GBA(domain=man.get("domain", man.get("name", root.name)), root=root, closed=True)


def loads(skill: Skill) -> bool:
    """Whether Claude Code's loader reads a skill: the frontmatter SkillTree's skill type finds, read as YAML, is a
    mapping whose `name` and `description` are text (the market package's `loader_frontmatter`)."""
    from ccmarket.metadata import loader_frontmatter
    fm = loader_frontmatter(skill)
    return isinstance(fm, dict) and isinstance(fm.get("name"), str) and isinstance(fm.get("description"), str)


def _shape(node: dict) -> tuple:
    """A tree node's name, kind and children, in order — what the manifest and the materialized tree must agree on."""
    return (node.get("name"), node.get("kind"), tuple(_shape(c) for c in node.get("children", [])))


def _materialized_dirs(node: dict, node_dir: Path, out: set) -> bool:
    """Where `materialize` puts each node's `SKILL.md`: `<node dir>/.claude/skills/<coord>-<name>/`, the root's node
    dir being the GBA root and a child's its parent's node dir plus the child's name. False when a node has no coord."""
    if "coord" not in node:
        return False
    out.add((node_dir / ".claude" / "skills" / f"{node['coord']}-{node['name']}").resolve())
    return all(_materialized_dirs(c, node_dir / c["name"], out) for c in node.get("children", []))


def check_gba(root: str | Path) -> dict:
    """Re-check a GBA's closure on disk, after the fact — the gate `closed` names: every body its manifest names is
    present beside it; its materialized tree (`skilltree.json`) has the manifest's shape and validates with zero
    violations; every `SKILL.md` in the folder is a node of that tree or the `bandit-chain-system` copy, so a skill
    written by hand into it is UNLISTED; and every `SKILL.md`, read through SkillTree's skill type, has a frontmatter YAML reads as a
    mapping with a `name` and a `description`. A folder below it holding its own `gba.json` is another agent — it and its `.<name>.src/` beside it
    are checked on their own. The folder is read as an AIOS's walk reads it: no folder no program's source lives in,
    and no other checkout below it (`sccc.forge.files_below`). Every node's `SKILL.md` is also compared, byte for byte, with what its source
    materializes to — the manifest's tree written again into a scratch folder — so a body edited by hand inside
    the tree is EDITED. `make_gba` reports `closed` once, at creation; this reads it again."""
    import tempfile
    root = Path(root).resolve()
    manifest = json.loads((root / "gba.json").read_text())
    missing = _missing_sources(_resolved(manifest, root))
    edited: list[str] = []
    if not missing:                       # with a source missing there is nothing to compare a body with
        with tempfile.TemporaryDirectory() as scratch:
            fresh = Path(scratch) / root.name
            materialize(SkillTree(_node_from(_resolved(manifest, root))), fresh, coords=True)
            for made in sorted(fresh.rglob("SKILL.md")):
                rel = made.relative_to(fresh)
                held = root / rel
                if held.is_file() and held.read_bytes() != made.read_bytes():
                    edited.append(rel.as_posix())
    violations = [str(v) for v in validate(root)]
    tree_file = root / "skilltree.json"
    tree = json.loads(tree_file.read_text()).get("skilltree") if tree_file.is_file() else None
    expected = {(root / ".claude" / "skills" / "bandit-chain-system").resolve()}
    tree_matches = (tree is not None and _shape(tree) == _shape(manifest)
                    and _materialized_dirs(tree, root, expected))
    nested = {d for p in files_below(root, "gba.json") if p.parent.resolve() != root   # another agent and its sources
              for d in (p.parent.resolve(), p.parent.resolve().parent / f".{p.parent.name}.src")}
    skills, unparsed, unlisted = files_below(root, "SKILL.md"), [], []
    for p in skills:
        rel = p.relative_to(root).as_posix()
        if p.parent.resolve() not in expected and not any(n in p.resolve().parents for n in nested):
            unlisted.append(rel)
        if not loads(Skill.read(p.parent, errors="replace")):
            unparsed.append(rel)
    return {"root": str(root), "skills": len(skills), "missing_sources": missing, "violations": violations,
            "tree_matches_manifest": tree_matches, "unlisted_skills": unlisted, "unparsed_frontmatter": unparsed,
            "edited_bodies": edited,
            "closed": bool(skills) and not missing and not violations and tree_matches and not unlisted
                      and not unparsed and not edited}
