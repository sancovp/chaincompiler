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

import copy
import json
import os
import re
import shutil
from contextlib import contextmanager
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from types import SimpleNamespace
from typing import ClassVar, Tuple

from accc import IN_A_LINE
from accc.render import parse_ac
from skilltree import (Skill, SkillTree, TreeNode, assign_coords, build_index, materialize, placed, walkable, write_maps)
from skilltree.model import ManifestError
from skilltree.position import is_map_dir

from .aios import Folder
from .found import find
from .order import AS_GIVEN, BY_MEANING, SETTINGS, WHY, NobodySaid, Order, arrange, refuse_other, said_and_page, unfilled
from .bandit import roll_up_algebra, domain_bandit
from .detectors import _skill_kind as skill_kind
from .record import read_manifest, record_aios
from chaincompiler import refuse_taken, skill_markdown, slugify, stands   # the CC base
from chaincompiler.standing import NOTHING, WROTE, after_writing, changed, keep_beside, leave, left, not_as_left, sum_of
from chaincompiler.syntax import Field, Legend, Modes, Persona, Piece, Text, is_persona_text, register_syntax, rune_legend

# the skill that teaches the loop, shipped as this package's data (DESIGN.md §8) — the one copy every GBA receives,
# so an installed chainaios carries it as an editable one does
_BCS_SKILL = resources.files("chainaios") / "data" / "bandit-chain-system" / "SKILL.md"


@dataclass
class GBA(Folder):
    """A persistent General BanditAgent AIOS directory."""
    domain: str
    root: Path
    closed: bool
    report: dict = field(default_factory=dict)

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


def as_role(text: str, others: list[str] = ()) -> str:
    """A profile's role as the text a `CLAUDE.md` carries: a text a persona syntax rendered is written as it is; a
    role given as plain text renders through `GivenRoleSyntax`, with the other personas the agent carries. A
    rendered text names them in its own mode section, where that is APE's instruction alone."""
    if is_persona_text(text):
        opening, closing = (m.format(section="modes") for m in Persona.MARKERS)
        section = lambda modes: f"{opening}\n{modes.render()}\n{closing}"
        return text.replace(section(Modes()), section(Modes(others=others))) if text.count(section(Modes())) == 1 else text
    return GivenRoleSyntax(role=Text(text=text), modes=Modes(others=others)).render()


# ── the CLAUDE.md = ONE role block (the domain invariant = the persona) ──────
def _role_block(domain: str, bandit_name: str, others: list[str] = ()) -> str:
    """The main role block: who the agent IS in this domain. The domain invariant.
    Everything else (the loop, the law, the KB protocol) is a rule block (see below),
    appended into the CLAUDE.md by Claude Code from `.claude/rules/`. Rendered through `BanditRoleSyntax`."""
    return BanditRoleSyntax(identity=Text(text="\n".join([
        f"# {bandit_name}",
        "",
        f"You are the **{bandit_name}**, the base agent of this directory: the **ChainSelector for "
        f"`{domain}`**. Given a task in `{domain}` you pick an arm — **select** a proven chain (exploit) "
        f"or **construct** a new one (explore).",
    ])), modes=Modes(others=others)).render()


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
            "brackets**: `[FeelTheSoil]` ✓, `[Feel: the soil]` ✗ → parser error). `|...|` is the convergence. "
            f"Make {IN_A_LINE}. A chain of topics is a table of contents, and steers nobody; no gate sees it, so you do.",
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


# ── the manifest: the agent's tree as SkillTree holds it, written in `gba.json`'s own form ──
def _tree_of(manifest: dict, root: Path) -> SkillTree:
    """The tree a GBA's manifest states, its sources absolute: a branch's lord (`_lord`) and the agent's profile
    (`_profile`) are further keys of its nodes, which SkillTree keeps as they are (`TreeNode.extra`)."""
    return SkillTree.from_manifest({"skilltree": {k: v for k, v in manifest.items() if k != "domain"}}, base=root)


def _manifest_of(tree: SkillTree, gba: GBA) -> dict:
    """What `gba.json` states of a tree: the agent's domain and the root's own keys at the top, no machine's path, and of
    each node only what it holds. Coordinates are left out: they are given when the tree is written."""
    first = ("name", "kind", "description", "skill_src", "children")

    def own(node: dict) -> dict:
        node = {**node, "children": [own(c) for c in node["children"]]}
        held = {k: v for k, v in node.items() if k == "children" or (k != "coord" and v not in (None, [], {}))}
        return {**{k: held[k] for k in first if k in held}, **{k: v for k, v in held.items() if k not in first}}
    return {"domain": gba.domain, **own(tree.to_manifest(relative_to=gba.root)["skilltree"])}


def _held_tree(gba: GBA) -> SkillTree:
    return _tree_of(read_manifest(gba.manifest), gba.root)


def _reindex(gba: GBA) -> int:
    """Rebuild the FTS5 index over the WHOLE live tree (materialize spreads child nodes as
    siblings under root, so we rglob root, not just .claude/skills). DERIVED + persisted. Each page stands in it by its path from the
    agent's folder, so an agent handed on says nothing of the computer it was made on."""
    con = build_index(gba.root)                       # in memory: what is written over in a database's file can still be read there
    con.executemany("UPDATE skills SET path = ? WHERE rowid = ?",
                    [(Path(os.path.relpath(path, gba.root)).as_posix(), row) for row, path in con.execute("SELECT rowid, path FROM skills").fetchall()])
    con.commit()
    gba.index_db.unlink(missing_ok=True)
    con.execute("VACUUM INTO ?", (str(gba.index_db),))
    n = con.execute("SELECT count(*) FROM skills").fetchone()[0]
    con.close()
    return n


def _missing_sources(tree: SkillTree) -> list[str]:
    """Every source a tree's nodes name whose folder holds no SKILL.md."""
    return [n.skill_src for n in tree.nodes() if n.skill_src and not (Path(n.skill_src) / "SKILL.md").is_file()]


def _refuse_missing_sources(gba: GBA, tree: SkillTree) -> None:
    missing = _missing_sources(tree)
    if missing:
        raise FileNotFoundError(
            f"cannot rebuild the GBA at {gba.root}: {len(missing)} source(s) missing — {missing}. "
            f"A GBA rebuilds only together with its sibling `.{gba.root.name}.src/` folder.")


KEPT = ("kb", "registry.json", ".claude/agents")
"""What of an agent's folder no rebuild writes or takes away: its memory; its registry, which holds the trust a maintainer
gave and which only a publish writes; and its seats' definitions."""


def _remove(path: Path) -> None:
    shutil.rmtree(path) if path.is_dir() and not path.is_symlink() else path.unlink()


EARLIER = {
    "01-bandit-loop.md": {"ef6149eec093dd22"},
    "bandit-chain-system": {"b53aedc434b39e65", "56e782df42c5be53", "65a6abf26209fccc", "97c6c7a8e396a175", "b9ff58cc940eddf9",
                            "1fa938faf0151bf6", "ec4133a5dc21089e", "eb247d96ddf8e499", "bc0947692b2bf525", "6a07be6e489195f6",
                            "deb735cc07582967"}}
"""The sums of what 0.7.0 to 0.8.8 wrote where this version writes something else (a rule's with `@` for the agent's domain): an agent
of theirs left no sums, and these tell its own old texts from a person's words."""
_BCS = ".claude/skills/bandit-chain-system/SKILL.md"


def _written(gba: GBA, tree: SkillTree) -> dict[str, str | None]:
    """Every file `_apply_tree` writes that a person may have changed: its path to its text, or to None for a page of the tree,
    whose text SkillTree makes."""
    texts: dict[str, str | None] = {p.relative_to(gba.root).as_posix(): None
                                    for p in (q.skill_folder / "SKILL.md" for q in placed(tree, gba.root))}
    texts.update({Folder(folder).claude_md.relative_to(gba.root).as_posix(): text for folder, text in _lord_texts(tree, gba.root)})
    texts.update({(Folder(gba.root).rules_dir / name).relative_to(gba.root).as_posix(): text for name, text in _rules_of(gba, tree).items()})
    return {**texts, "skilltree.json": None, "CLAUDE.md": _root_role(gba.domain, tree), _BCS: _BCS_SKILL.read_bytes().decode("utf-8")}


def by_hand(gba: GBA) -> list[str]:
    """The files of an agent that are no longer what was written there: by the sums it was left with; for an agent of an earlier
    version, which left none, by what its manifest says now, and by the texts that version is known to have written."""
    if left(gba.root / WROTE):
        return changed(gba.root / WROTE, gba.root)
    tree, found = _held_tree(gba), []
    assign_coords(tree.root)
    before = {"CLAUDE.md": _root_role(gba.domain, tree, named=False),       # what stood there before the other personas were named
              **{Folder(folder).claude_md.relative_to(gba.root).as_posix(): text for folder, text in _lord_texts(tree, gba.root, named=False)}}
    for name, text in _written(gba, tree).items():
        file = gba.root / name
        if text is None or not file.is_file() or (stood := file.read_bytes()) in (text.encode("utf-8"), before.get(name, text).encode("utf-8")):
            continue
        known = EARLIER["bandit-chain-system"] if name == _BCS else EARLIER.get(Path(name).name, set())
        if sum_of(stood) not in known and sum_of(stood.replace(f"{gba.domain}-loop".encode(), b"@-loop")) not in known:
            found.append(name)
    if not _missing_sources(tree):
        found += _edited_pages(gba.root, tree)
        if not _lists_the_same(gba.root, tree):
            found.append("skilltree.json")
    return found


def _lists_the_same(root: Path, stated: SkillTree) -> bool:
    """Whether the list a tree on disk states, `skilltree.json`, says what the agent's manifest makes it say. A
    source is named there by its path from the tree, so each is held as the place it leads to."""
    import tempfile

    def said(folder: Path):
        def places(held):
            if isinstance(held, dict):
                return {k: os.path.realpath(folder / v) if k == "skill_src" and isinstance(v, str) else places(v) for k, v in held.items()}
            return [places(v) for v in held] if isinstance(held, list) else held
        return places(json.loads((folder / "skilltree.json").read_text(encoding="utf-8")))
    bare = copy.deepcopy(stated)
    for node in bare.nodes():
        node.extra = {}
    with tempfile.TemporaryDirectory() as scratch:
        fresh = Path(scratch).resolve() / root.name
        materialize(bare, fresh, coords=True)
        made = said(fresh)
    try:
        return not (root / "skilltree.json").is_file() or said(root.resolve()) == made
    except ValueError:
        return False


def _edited_pages(root: Path, stated: SkillTree) -> list[str]:
    """The pages of a tree on disk that differ from what their sources materialize to, the tree written again in a scratch folder."""
    import tempfile
    with tempfile.TemporaryDirectory() as scratch:
        fresh = Path(scratch) / root.name
        materialize(stated, fresh, coords=True)
        return [rel.as_posix() for made in sorted(fresh.rglob("SKILL.md"))
                if (root / (rel := made.relative_to(fresh))).is_file() and (root / rel).read_bytes() != made.read_bytes()]


def refuse_by_hand(gba: GBA) -> None:
    """Refuse to write an agent again while a file of it holds what somebody changed by hand, and say how it is kept."""
    theirs = by_hand(gba)
    if theirs:
        how = "changed by hand since it was written" if left(gba.root / WROTE) else (
            "says something else than this version would write, and an earlier version, which left no sign by which to tell, may have "
            "written it or you")
        raise FileExistsError(
            f"{', '.join(theirs[:6])}{f' and {len(theirs) - 6} more' if len(theirs) > 6 else ''} of the agent at {gba.root} "
            f"{how}, and writing the agent again would lose it, so nothing was written. To keep what you wrote: "
            f"`chaincompiler gba keep {gba.root}`, then this again. To have it as it was made, yours copied beside: "
            f"`chaincompiler gba rebuild {gba.root} --keep-mine-beside`")


def keep_by_hand(root: str | Path) -> list[str]:
    """Take what was changed by hand into the agent's manifest, so that every writing after gives it back word for word: its
    `CLAUDE.md`, a lord's, and its rules, each whole as it stands. A page of its tree is made from its source and cannot be kept
    there: where one was changed, that is said and nothing is taken in. Returns the files kept."""
    gba = load_gba(root)
    theirs, tree = by_hand(gba), _held_tree(gba)
    pages = [name for name in theirs if name.endswith(("SKILL.md", "skilltree.json"))]
    if pages:
        raise ValueError(f"{', '.join(pages)}: a page of an agent's tree, and the tree's own list, is made from its sources, so your words belong there: in the "
                         f"page of that name below `.{gba.root.name}.src/`, beside the agent, or in a skill of your own that you "
                         f"give it, `chaincompiler gba give`. `chaincompiler gba rebuild {gba.root} --keep-mine-beside` writes the "
                         f"agent as it was made and keeps every changed file beside, as `<its name>.mine`. Nothing was taken in")
    if not theirs:
        return []
    assign_coords(tree.root)
    lords = {Folder(p.folder).claude_md.relative_to(gba.root).as_posix(): p.node for p in placed(tree, gba.root)
             if p.parent and p.node.extra.get("_lord")}
    profile = dict(tree.root.extra.get("_profile") or {})
    for name in theirs:
        text = (gba.root / name).read_bytes().decode("utf-8")
        if name == "CLAUDE.md":
            profile["by_hand"] = text
        elif name in lords:
            lords[name].extra["_lord"] = {**lords[name].extra["_lord"], "by_hand": text}
        else:
            profile["rules"] = {**(profile.get("rules") or default_rule_blocks(gba.domain, tree.root.name)), Path(name).name: text}
    tree.root.extra["_profile"] = profile
    _apply_tree(gba, tree)
    return theirs


def _take_away(gba: GBA, before: SkillTree, tree: SkillTree, rules: dict) -> None:
    """Take away what an earlier rebuild wrote beside the tree and this one does not write: the `CLAUDE.md` of a lord whose
    branch is gone, with the folder it leaves empty, and a rule the profile no longer holds."""
    lords = {folder for folder, _ in _lord_texts(tree, gba.root)}
    for folder, _ in _lord_texts(before, gba.root):
        if folder not in lords:
            Folder(folder).claude_md.unlink(missing_ok=True)
            for left in [folder, *folder.parents]:
                if left == gba.root or not left.is_dir() or any(left.iterdir()):
                    break
                left.rmdir()
    for name in _rules_of(gba, before).keys() - rules.keys():
        (gba.rules_dir / name).unlink(missing_ok=True)


def _rules_of(gba: GBA, tree: SkillTree) -> dict:
    return (tree.root.extra.get("_profile") or {}).get("rules") or default_rule_blocks(gba.domain, tree.root.name)


def _apply_tree(gba: GBA, tree: SkillTree) -> tuple[int, int, int]:
    """The ONE path for any tree change. SkillTree writes the tree over the one that stands, every folder that remains
    the folder it was, so a shell standing in one keeps its working directory; what is the agent's own is written after
    it — the manifest, the role, the rules, the bandit-chain-system skill, the lords, the registry — then the index.
    Refuses a tree whose sources are missing: materialize would write a stub in place of each
    missing body, silently. Returns (violations, indexed_skills, lords)."""
    from ccmarket.onewriter import write_text_whole
    _refuse_missing_sources(gba, tree)
    before = _held_tree(gba) if gba.manifest.is_file() else None
    # coords=True ADDRESSES every node (root 0, children 0.1/0.2, …): the coord is baked into the name/desc, so the
    # index carries it and search can be SCOPED to a subtree — "where you are determines what you see exposed"
    # (DESIGN.md §10, the coordinates).
    # What the agent adds to its nodes stays in its own manifest, so the tree on disk states a tree and nothing else.
    assign_coords(tree.root)
    bare = copy.deepcopy(tree)
    for node in bare.nodes():
        node.extra = {}
    materialize(bare, gba.root, in_place=True, keep=KEPT)
    if settings_of(tree)["map"]:
        write_maps(gba.root, tree=bare)               # each node's page of where one is; a map no node has any more went with the old tree
    viol = walkable(gba.root)

    # the manifest carries `domain` and an optional `_profile` — a custom role block / rule set, e.g. for an HBA — so
    # identity survives every rebuild
    rules = _rules_of(gba, tree)
    if before:
        _take_away(gba, before, tree, rules)
    write_text_whole(gba.manifest, json.dumps(_manifest_of(tree, gba), indent=2))      # what a broken off write must not lose
    gba.claude_md.write_text(_root_role(gba.domain, tree))                  # CLAUDE.md = role block
    gba.rules_dir.mkdir(parents=True, exist_ok=True)                        # equipment: the rule blocks
    for fname, body in rules.items():
        (gba.rules_dir / fname).write_text(body)
    if not gba.kb.exists():
        gba.kb.mkdir()
        (gba.kb / "README.md").write_text(
            f"# {gba.domain} KB\n\nReward record. One note per topic, each headed with a grade "
            f"(🏆 ✅ ⚠️ ❌). See ../CLAUDE.md for the loop.\n")
    Skill.parse(_BCS_SKILL.read_bytes().decode("utf-8")).write(gba.skills_root / "bandit-chain-system")  # its bytes

    # THE LORDS — every `_lord` branch gets its own CLAUDE.md, so the tree is a FOREST OF LORDS you descend INTO
    # (rule 01) and not one lord holding N described personas.
    lords = _write_lords(tree, gba.root)
    _publish_own(gba, tree)      # the instance's own marketplace: it lists itself and every chain it holds (DESIGN.md §15)
    n = _reindex(gba)            # the persisted, rebuildable index
    leave(gba.root / WROTE, gba.root, _written(gba, tree))       # by which the next writing tells what a person changed
    return len(viol), n, lords


def _publish_own(gba: GBA, tree: SkillTree) -> None:
    """Bring the instance's own `registry.json` up to its tree: the AIOS itself and each chain of the tree as it was
    written, by kind. An entry keeps the trust and the provenance it had; the file stands through a rebuild, so a write
    that is refused leaves what it held."""
    from ccmarket import load_registry, publish
    from ccmarket.onewriter import one_writer, write_whole
    reg = gba.root / "registry.json"
    kinds = {"sc": "skillchain", "cor": "cor", "ac": "ac"}
    listed = {gba.root.name}
    stood = {e.get("name"): (e.get("kind"), e.get("manifest")) for e in load_registry(reg)["entries"]} if reg.is_file() else {}

    def enter(name: str, kind: str, path: str) -> None:
        if stood.get(name) != (kind, path):                    # one that stands as it is keeps all that was written into it since
            publish(reg, name, path, kind=kind, repo=".", by=gba.domain, registry_name=gba.root.name, now="made")
    enter(gba.root.name, "aios", ".")
    for place in placed(tree, gba.root):
        if place.node.kind in kinds:
            name = place.skill_folder.name
            enter(name, kinds[place.node.kind], place.skill_folder.relative_to(gba.root).as_posix())
            listed.add(name)
    with one_writer(reg):
        data = json.loads(reg.read_text(encoding="utf-8"))
        data["entries"] = [e for e in data["entries"] if e["name"] in listed      # a chain no longer held is not listed;
                           or e.get("provenance", {}).get("published_at") != "made"]   # what somebody entered here stays
        write_whole(reg, data)


def _root_role(domain: str, tree: SkillTree, named: bool = True) -> str:
    """The role block a GBA's `CLAUDE.md` carries, from its manifest's profile: a role the caller gave, written as a
    persona text; a persona seated at the root, rendered from its data; else the bandit's role block. Its mode section names the lords of its branches, but
    for `named` false: so a version before 0.8.13 wrote it."""
    others = _lords_named(tree, tree.root) if named else []
    prof = tree.root.extra.get("_profile") or {}
    if prof.get("by_hand"):                                   # what a person wrote there and had kept, whole
        return prof["by_hand"]
    if prof.get("role"):
        return as_role(prof["role"], others)
    if prof.get("persona"):
        return _persona_role_block(domain, SimpleNamespace(**prof["persona"]), others)
    return _role_block(domain, domain_bandit(domain).name, others)


def _one_line(persona) -> None:
    """Refuse, before anything is written, a persona whose name would be more than a name where an agent's text tells it."""
    if persona is not None and (not persona.name.strip() or not persona.name.isprintable() or "`" in persona.name):
        raise ValueError(f"the persona {persona.name!r} cannot be seated: its name stands in the agent's text, so it is one line of letters, with no backquote")


def _lords_named(tree: SkillTree, node: TreeNode) -> list[str]:
    """The lords of the branches below a node of a tree, each by its name and the page that is read to become it, told from the folder
    that node's own page stands in; one below another lord is that one's to name."""
    base = Path("/")
    assign_coords(tree.root)
    at = {id(p.node): (p, p.folder if p.parent else base) for p in placed(tree, base)}
    out = []

    def below(one: TreeNode) -> None:
        for child in one.children:
            lord = child.extra.get("_lord")
            if lord:
                page = Path(os.path.relpath(Folder(at[id(child)][1]).claude_md, at[id(node)][1])).as_posix()
                out.append(f"{' '.join(lord['name'].replace('`', ' ').split())} (`{page}`)")      # one an earlier version let in stays one line
            else:
                below(child)
    below(node)
    return out


def _persona_role_block(domain: str, persona, others: list[str] = (), blocks: str = "") -> str:
    """A role block derived from a CUSTOM CoR persona (not the bandit): who you ARE in this
    domain, with the melt-gauge loop (the ordered moves; the last is the held convergence).
    Rendered through `SeatedRoleSyntax`; `persona` is anything with a `name`, a `blurb` and `moves` named. `blocks` is
    more on who it is, a text that stands beneath that."""
    moves = " → ".join(m if isinstance(m, str) else m.name for m in persona.moves)
    return SeatedRoleSyntax(
        identity=Text(text="\n".join([
            f"# {persona.name}",
            "",
            f"You are the **{persona.name}**, the base agent of this directory: the compiled "
            f"chain-of-reasoning for `{domain}`. {persona.blurb}.",
            *(["", blocks] if blocks else []),
        ])),
        gauge=Text(text=(
            f"Your reasoning is the melt-gauge **{moves}** — perform the moves in order on every "
            "task (the last move is your held convergence; skipping or scrambling them = the persona "
            "is melting). Your loop, your law, and your KB protocol are in your appended rules "
            "(`.claude/rules/`); your chains and the `bandit-chain-system` how-to are your skills "
            "(`.claude/skills/`).")), modes=Modes(others=others)).render()


def _lord_block(lord: dict, *, coord: str, gba_root: Path, n_children: int,
                node_dir: Path | None = None, others: list[str] = ()) -> str:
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
            "`.claude/skills/`, and they loaded when you read in here. "
            f"Search only your own region, from this folder: `chaincompiler gba search {up} \"<q>\" "
            f"--scope {coord}`.",
        ])),
        up=Text(text="\n".join([
            "## Up",
            "",
            f"Read `{up}/CLAUDE.md` (relative to this folder) for the domain frame, the loop, the law, and the KB "
            "protocol. You are a seat inside it — return what you produced; do not re-plan the whole "
            "task from here.",
        ])), modes=Modes(others=others)).render()


def _lord_texts(tree: SkillTree, gba_root: Path, named: bool = True) -> list[tuple[Path, str]]:
    """The `CLAUDE.md` of every branch of a tree carrying a `_lord`, as (its folder, its text), each folder and coordinate
    the ones SkillTree gives the node when the tree is written — so nothing on disk is read, and a tree
    whose folders were pruned gives the same texts as a whole one."""
    assign_coords(tree.root)
    return [(p.folder, p.node.extra["_lord"].get("by_hand") or
             _lord_block(p.node.extra["_lord"], coord=p.node.coord, gba_root=gba_root,
                         n_children=len(p.node.children), node_dir=p.folder, others=_lords_named(tree, p.node) if named else []))
            for p in placed(tree, gba_root) if p.parent and p.node.extra.get("_lord")]


def _write_lords(tree: SkillTree, gba_root: Path) -> int:
    """Write the `CLAUDE.md` of every branch carrying a `_lord`. Returns how many lords were seated."""
    lords = _lord_texts(tree, gba_root)
    for folder, text in lords:
        folder.mkdir(parents=True, exist_ok=True)
        Folder(folder).claude_md.write_text(text)
    return len(lords)


def role_texts(root: str | Path) -> dict[str, str]:
    """The persona texts a GBA's every rebuild writes (`_apply_tree`), read from its own manifest alone, as {path relative
    to the folder: text}: its role block, `CLAUDE.md`, and the `CLAUDE.md` of each branch lord. Neither its sources nor
    its materialized tree is read, so an agent whose sources are gone, or whose folders were pruned, is still answered. A committed agent whose files
    differ from these holds a persona text its writer no longer writes."""
    root = Path(root).resolve()
    manifest = json.loads((root / "gba.json").read_text(encoding="utf-8"))
    tree = _tree_of(manifest, root)
    texts = {"CLAUDE.md": _root_role(manifest.get("domain", tree.root.name), tree)}
    for folder, text in _lord_texts(tree, root):
        texts[Folder(folder).claude_md.relative_to(root).as_posix()] = text
    return texts


def _node_of(domain: str, sysd, *, root: bool, persona=None) -> TreeNode:
    """The node of a tree a rolled-up BanditChainSystem is (skill_src = gated bodies).
    `persona` (a custom CoR seat) overrides the default domain bandit for the node's name/blurb.

    A NON-root node carries `_lord` — the persona's identity + moves — so `_apply_tree` can
    write that branch's own `CLAUDE.md` at every rebuild. That is what makes the
    branch a LORD you can descend INTO and BECOME (rule 01: *a branch becomes an actual lord
    when it carries a CLAUDE.md at that dir*), rather than a persona merely DESCRIBED in a
    skill. The root's persona needs none — it IS the root role block."""
    seated = persona is not None          # the WARRANT: a caller seated a bespoke CoR here
    persona = persona or domain_bandit(domain)
    cor = TreeNode(slugify(persona.name) if root else slugify(f"{domain}-cor"), "cor", description=persona.blurb,
                   skill_src=str(sysd.cor.parent),
                   children=[TreeNode(p.parent.name, "ac", description=f"attend ({domain})", skill_src=str(p.parent))
                             for p in sysd.ac])
    if root:
        return TreeNode(slugify(domain), "sc", description=f"{domain} — {persona.blurb}", skill_src=str(sysd.sc.parent),
                        children=[cor])
    # THE WARRANT for a lord (rule 01: grow lords on warrant, never one-per-leaf) — a caller
    # SEATED a distinct persona here, so this branch deserves its own curator. A sub-domain
    # that took the default bandit gets NO lord: it is the root lord's own region, curated
    # from above by `search --scope <coord>`.
    if seated:
        cor.extra["_lord"] = {"name": persona.name, "blurb": persona.blurb, "domain": domain,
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
        f"({IN_A_LINE}; gated + coord-addressed + re-indexed; follow the `adding-a-skill` discipline — place it, AIOS it).",
        "5. **Execute** — run the chosen/built chain.",
        "6. **Reward** — write a graded note to `kb/`. Your KB + tree ARE your policy.",
    ])


_NAMED_ATOM = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9 _-]*?)\s*=\s*((?:[\[|{]|[^\x00-\x7f\w\s]).*)$", re.S)


def named_atoms(domain: str, atoms: list[str], *, taken: tuple[str, ...] = ()) -> list[str] | dict[str, str]:
    """Read the name each attention chain is given: `<name>=<chain>` names the chain `<name>`, and a chain written
    alone keeps the name the roll-up gives it (`<domain>-attention`, or `<domain>-attention-<n>` when several are
    unnamed). A list with no named chain is returned as it came, its chains' names checked like any other. An `=`
    before a chain's first bracket or bar always names it, so what follows must open the chain with a bracket, a bar,
    a brace or a glyph: a text such as `x = 1 ⇒ |B|`, an assignment to the notation, is refused rather than read as a
    chain named `x` that lost its first term. Raises `ValueError` for a name that cannot be read, a name given twice, and a name the tree already
    uses (`taken`): two nodes of one name would be one folder."""
    parsed: list[tuple[str | None, str]] = []
    for a in atoms:
        head = a.split("[", 1)[0].split("|", 1)[0]          # what stands before the chain's first bracket or bar
        if "=" not in head:
            parsed.append((None, a))
            continue
        m = _NAMED_ATOM.match(a)
        chain = m.group(2).strip() if m else ""
        if not m or not chain or not slugify(m.group(1)):
            raise ValueError(f"cannot read the name of the attention chain {a!r}: write <name>=<chain>, the name in "
                             f"letters, digits, spaces, '-' and '_', the chain after one '=', opening with a bracket, "
                             f"a bar, a brace or a glyph — a bare word, number or quote there is an assignment to the "
                             f"notation")
        parsed.append((m.group(1), chain))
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
    return out if any(name for name, _ in parsed) else atoms


def _names_of(domain: str, atoms: list[str] | dict) -> set[str]:
    """The names an agent's attention chains are made under, `atoms` as `named_atoms` gives them back."""
    if isinstance(atoms, dict):
        return {slugify(name) for name in atoms}
    return {slugify(f"{domain}-attention" if len(atoms) == 1 else f"{domain}-attention-{i + 1}") for i in range(len(atoms))}


def _taken_at_the_root(domain: str, persona=None) -> tuple[str, ...]:
    """The names an agent's own nodes have before any chain is given: its root, its loop and its chain of reasoning."""
    return slugify(domain), slugify(f"{domain}-loop"), slugify((persona or domain_bandit(domain)).name)


def check_chains(domain: str, atoms: list[str], *, persona=None) -> None:
    """Refuse, with `ValueError` and before anything is written, attention chains `make_gba` would refuse: a name that
    cannot be read, is given twice or is the agent's own node's, and a text that is no attention chain."""
    named = named_atoms(domain, atoms, taken=_taken_at_the_root(domain, persona))
    for chain in named.values() if isinstance(named, dict) else named:
        parse_ac(chain)


@contextmanager
def leaves_nothing(*folders: Path):
    """The making of `folders`: when it fails, each one that was not there before, or was there and empty, is as it
    was, so a refused make leaves no half of an agent behind. A folder that held something is never cleared."""
    absent = [f for f in folders if not f.exists()]
    above = {p for f in absent for p in f.parents if not p.exists()}          # made on the way to one of them
    empty = [f for f in folders if f.is_dir() and not stands(f)]
    try:
        yield
    except BaseException:
        for left in [*absent, *(entry for f in empty for entry in f.iterdir() if entry.name not in NOTHING)]:
            if left.exists() or left.is_symlink():
                _remove(left)
        for folder in sorted(above, key=lambda p: len(p.parts), reverse=True):
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
        raise


def _refuse_what_is_not_ours(root: Path) -> None:
    """Refuse a folder that holds anything and is no agent of ours, and one whose sources' place beside it somebody else has."""
    adopt = (f", or take this one for the AIOS it is: `chaincompiler aios adopt {root}` writes one file, `aios.json`"
             if Folder(root).devdir.is_dir() else "")
    refuse_taken(root, "An agent is made in a folder of its own: name another" + adopt)
    src = root.parent / f".{root.name}.src"
    if not (src / ".cc.db").is_file():
        refuse_taken(src, "An agent's sources are kept there: give the agent's folder another name")


def refuse_where_one_stands(root: str | Path) -> None:
    """Refuse, with `FileExistsError`, to make an agent by command in a folder that holds anything. Where one of ours stands,
    making it again would write its tree from the chains named this time, so every part it was given since would be gone:
    says what stands there and by which commands a part is added. A forge that makes its own agent again calls `make_gba`
    itself."""
    root = Path(root)
    if (root / "cog.json").is_file():
        raise FileExistsError(f"a COG stands in {root} already, its three seats and what they hold: nothing was made. A "
                              f"chain for one of them: `chaincompiler gba construct {root}/G <name> '<chain>'`. Another "
                              f"COG: name another folder")
    if not (root / "gba.json").is_file():
        return _refuse_what_is_not_ours(root)
    tree = _held_tree(load_gba(root))
    parts = [node.name for node in tree.nodes() if node is not tree.root]
    held = ", ".join(parts[:12]) + (f" and {len(parts) - 12} more" if len(parts) > 12 else "")
    raise FileExistsError(f"the agent {tree.root.name!r} stands in {root} already and holds {held}: made anew, it would lose "
                          f"every part it was given, so nothing was made. A chain more: `chaincompiler gba construct {root} "
                          f"<name> '<chain>'`. A skill more: `chaincompiler gba give {root} <the skill's folder>`. Another "
                          f"agent: name another folder")


# ── make a GBA (the keystone: a persistent AIOS, not /tmp) ───────────────────
def make_gba(domain: str, root: str | Path, *, atoms: list[str] | dict, blurb: str = "",
             role_block: str | None = None, rule_blocks: dict | None = None,
             persona=None, seats: list | None = None, record: bool = True,
             order: str | None = None, map: bool | None = None, unit: str | None = None, asked: list[str] | None = None) -> GBA:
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
    that cannot be seated is refused here, before anything is written, and so is a folder that holds anything and no agent of
    ours: an agent of ours is made again in its place. A make that fails leaves nothing of the
    agent where nothing stood. `record=False` leaves the agent off the record of made agents (one that is made to be
    looked at and removed). `order` and `map` are the two settings of its tree (`settings_of`). `unit` is the name of the published unit
    it was made for, and `asked` the names of its skills somebody can ask it for; both are kept in the manifest's `_profile`."""
    refuse_other(order)
    for one in (persona, *(seats or [])):
        _one_line(one)
    if isinstance(atoms, list):
        atoms = named_atoms(domain, atoms, taken=_taken_at_the_root(domain, persona))
    held = {*_taken_at_the_root(domain, persona), *_names_of(domain, atoms)}
    for seat in seats or []:
        seat_chain(seat)
        name = slugify(seat.name)
        clash = held & {name, f"{name}-cor", f"{name}-attention"}
        if clash:
            raise ValueError(f"cannot seat the persona {seat.name!r}: the agent already has a node of the name "
                             f"'{sorted(clash)[0]}', and two nodes of one name would be one folder")
        held |= {name, f"{name}-cor", f"{name}-attention"}
    root = Path(root).resolve()
    src = root.parent / f".{root.name}.src"           # gated bodies, OUTSIDE the indexed root
    if (root / "gba.json").is_file():
        refuse_by_hand(load_gba(root))
    else:
        _refuse_what_is_not_ours(root)
    with leaves_nothing(root, src):
        gba = _make(domain, root, src, atoms, blurb, role_block, rule_blocks, persona, seats, order, map, unit, asked)
    if not record:
        gba.report["recorded"] = False
        return gba
    try:                                       # the navigator's record of every AIOS made here; an agent is made
        record_aios(root, domain=domain)        # whether or not its row could be written, and the report says which
        gba.report["recorded"] = True
    except OSError as exc:
        gba.report["recorded"], gba.report["record_error"] = False, str(exc)
    return gba


def _make(domain: str, root: Path, src: Path, atoms: list[str] | dict, blurb: str, role_block: str | None,
          rule_blocks: dict | None, persona, seats: list | None, order: str | None = None, map: bool | None = None,
          unit: str | None = None, asked: list[str] | None = None) -> GBA:
    """What `make_gba` writes: the agent's folder at `root` and its gated bodies at `src`."""
    root.mkdir(parents=True, exist_ok=True)
    src.mkdir(parents=True, exist_ok=True)
    # a persona seated with no role given is kept as data in the profile, so every rebuild renders its role block
    seated = ({"name": persona.name, "blurb": persona.blurb, "moves": [m.name for m in persona.moves]}
              if persona is not None and role_block is None else None)

    # CONSTRUCT the closed AC/CoR/SC algebra (gated bodies land in `src`, which persists)
    sysd = roll_up_algebra(domain, atoms, db=str(src / ".cc.db"),
                           skills_dir=str(src / "skills"), out_dir=str(src / "dist"),
                           persona_root=str(src / "personas"), blurb=blurb, persona=persona)
    tree = SkillTree(_node_of(domain, sysd, root=True, persona=persona))
    said = {slugify(name): atom[1] for name, atom in atoms.items() if isinstance(atom, tuple) and atom[1]} if isinstance(atoms, dict) else {}
    for node in tree.nodes():
        node.description = said.get(node.name, node.description)         # a chain told with its own line stands in the tree by that line

    # the default workflow, as a flow-skill IN the tree (agent = persona + skills + skillCHAIN + skilltree)
    loop_src = src / "loop"
    loop = Skill.parse(skill_markdown(f"{domain}-loop", f"the {domain} default workflow (BanditChain) — walk it", _loop_flow(domain)))
    page = loop_src / "SKILL.md"
    theirs = [page] if not_as_left(loop_src, ["SKILL.md"], by="chaincompiler") and page.read_text(encoding="utf-8") != loop.text() else []
    kept = [str(copy) for copy in keep_beside(theirs)]                 # a source somebody changed, or an earlier version's
    loop.write(loop_src)
    after_writing(loop_src, ["SKILL.md"], by="chaincompiler")
    tree.root.children.append(TreeNode(slugify(f"{domain}-loop"), "sc", skill_src=str(loop_src),
                                       description=f"the {domain} default workflow — walk it"))

    if role_block or rule_blocks or seated or unit or asked:
        tree.root.extra["_profile"] = {"role": role_block, "rules": rule_blocks, **({"persona": seated} if seated else {}), **({"unit": unit} if unit else {}), **({"asked": asked} if asked else {})}

    _set(tree, order, map)
    gba = GBA(domain=domain, root=root, closed=sysd.closed, report=dict(sysd.report))
    viol, n, lords = _apply_tree(gba, tree)
    gba.report.update({"violations": viol, "indexed_skills": n, "lords": lords, "kept_beside": kept,
                       "persistent": True, "root": str(root)})
    gba.closed = sysd.closed and viol == 0
    seated = [seat_persona(gba, p) for p in (seats or [])]
    if seated:
        gba.report["seats"] = [p.name for p in seats]
        gba.closed = gba.closed and all(s.closed for s in seated)
    return gba


# ── construct INTO a live GBA (the Bandit's explore arm, persisted) ──────────
def construct_into(gba: GBA, name: str, atoms: list[str], *, blurb: str = "", persona=None):
    """Mint a new AC/CoR/SC chain system, append it to the GBA's tree, re-materialize + re-index.
    The output PERSISTS into the agent's own directory (DESIGN.md §8). Returns the
    BanditChainSystem (so a Challenger can gate its `.report['sequence']`). `persona` seats a
    custom CoR for the constructed subsystem — e.g. a minted character's own reasoning (the
    Aegis `SDNA_Synth` arm: each new character constructed carries its OWN persona, not the bandit).
    Each atom is `<name>=<chain>` to name its chain, or a chain alone (`named_atoms`). A name the agent already holds
    — a chain's, a chain of reasoning's, or `name` itself constructed before — is refused before anything is minted."""
    _one_line(persona)
    refuse_by_hand(gba)
    src = gba.root.parent / f".{gba.root.name}.src"
    tree = _held_tree(gba)
    # every chain and persona the agent's tree holds is one folder of `src/skills`, whichever make or construct wrote
    # it, so a name any of them has is taken, given or not
    held = _held_names(tree)
    branch, seat = slugify(f"{name}-cor"), slugify((persona or domain_bandit(name)).name)
    for own in (branch, seat):
        if own in held:
            raise ValueError(f"cannot construct {name!r}: the agent already has a node of the name '{own}', and two "
                             f"nodes of one name would be one folder — give what you construct a name of its own")
    if isinstance(atoms, list):
        atoms = named_atoms(name, atoms, taken=(slugify(name), branch, seat, *held))
    _refuse_missing_sources(gba, tree)                 # before minting anything into `src`
    sysd = roll_up_algebra(name, atoms, db=str(src / ".cc.db"),
                           skills_dir=str(src / "skills"), out_dir=str(src / "dist"),
                           persona_root=str(src / "personas"), blurb=blurb, persona=persona)
    tree.root.children.append(_node_of(name, sysd, root=False, persona=persona))
    _, n, lords = _apply_tree(gba, tree)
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


def _held_names(tree: SkillTree) -> set[str]:
    """Every name a tree's nodes have, and the chains' and personas' packages behind them (each a folder of the
    agent's `skills`), since a branch's node and its persona's folder differ."""
    behind = [Path(n.skill_src) for n in tree.nodes() if n.skill_src]
    return {n.name for n in tree.nodes()} | {src.name for src in behind if src.parent.name == "skills"}


def spawn_sibling(gba: GBA, name: str, atoms: list[str] | dict, *, blurb: str = "", persona=None,
                  role_block: str | None = None, rule_blocks: dict | None = None) -> GBA:
    """Mint NAME as an agent of its own beside this one, and place a route to it in this agent's tree.

    The minted agent is a whole GBA (`make_gba`) in the folder next to the minter's — its own role, loop, chains,
    index and `kb/` — and the minter's tree gains one skill, the route, whose body says where the sibling is and that
    reading into its folder is becoming it. Nothing of the sibling is copied into the minter: `construct_into` grows
    an agent's own chains, and this makes another agent. The sibling's tree is set up as the minter's is. It is made without the grant; it asks for its own.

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
    refuse_by_hand(gba)
    if not re.search(r"[A-Za-z0-9]", name or ""):
        raise ValueError(f"cannot mint {name!r}: an agent's name needs a letter or a digit")
    slug = slugify(name)
    home = gba.root.parent
    sibling, sibling_src = home / slug, home / f".{slug}.src"
    route = slugify(f"to-{name}")
    route_src = home / f".{gba.root.name}.src" / "routes" / route
    for taken in (sibling, sibling_src, grant_file(sibling), route_src):
        if taken.exists():
            raise FileExistsError(f"cannot mint {name!r}: {taken.relative_to(home)} already stands beside the agent")
    before = gba.manifest.read_text()
    tree = _tree_of(json.loads(before), gba.root)
    _refuse_missing_sources(gba, tree)
    if route in {n.name for n in tree.nodes()}:
        raise ValueError(f"cannot mint {name!r}: the agent's tree already holds a skill named {route!r}")
    try:
        made = make_gba(name, sibling, atoms=atoms, blurb=blurb, persona=persona, role_block=role_block,
                        rule_blocks=rule_blocks, **settings_of(tree))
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
        tree.root.children.append(TreeNode(route, "skill", description=described, skill_src=str(route_src)))
        _, n, lords = _apply_tree(gba, tree)
    except Exception:
        for left in (sibling, sibling_src, route_src):    # none of them stood before this call
            if left.exists():
                shutil.rmtree(left)
        if gba.manifest.read_text() != before:            # the minter as it was: its tree without the route
            _apply_tree(gba, _tree_of(json.loads(before), gba.root))
        raise
    gba.report.update({"indexed_skills": n, "lords": lords})
    made.report["route"] = route
    return made


GIVEN = "given"
"""Where, among an agent's sources, the skills made elsewhere and given to it stand."""
PAGE = ("SKILL.md", "chain.json")
"""What of a skill's folder is given: its page, and the steps of a compiled skill chain, which say what kind it is."""


class _Given:
    """The folder a given skill's page stands in among the agent's sources, where a person is sent to change it: written over with
    each file they changed copied beside first, everything else in it left alone, and put back as it was when the give fails."""

    def __init__(self, folder: Path):
        self.folder, self.stood = folder, folder.is_dir()
        self.before = {f: (folder / f).read_bytes() for f in (*PAGE, WROTE) if (folder / f).is_file()}
        self.copies: list[Path] = []

    def put(self, pages: dict[str, bytes]) -> None:
        theirs = not_as_left(self.folder, PAGE, by="chaincompiler")
        self.copies = keep_beside(self.folder / f for f in theirs if (self.folder / f).read_bytes() != pages.get(f))
        self.folder.mkdir(parents=True, exist_ok=True)
        for file in PAGE:
            if file in pages:
                (self.folder / file).write_bytes(pages[file])
            else:
                (self.folder / file).unlink(missing_ok=True)
        after_writing(self.folder, pages, by="chaincompiler")

    def back(self) -> None:
        for copy in self.copies:
            copy.unlink()
        for file in (*PAGE, WROTE):
            if file in self.before:
                (self.folder / file).write_bytes(self.before[file])
            else:
                (self.folder / file).unlink(missing_ok=True)
        if not self.stood and self.folder.is_dir() and not any(self.folder.iterdir()):
            self.folder.rmdir()


def names_held(gba: GBA) -> set[str]:
    """Every name that is taken in the agent's tree, its nodes' and its own chains'."""
    return _held_names(_held_tree(gba))


def skills_held(gba: GBA) -> set[str]:
    """The names of the skills given to the agent and of its own chains: what a thing it is to hold may speak of."""
    return {node.name for node in _held_tree(gba).nodes() if node.skill_src}


def settings_of(tree: SkillTree) -> dict:
    """The two settings of an agent's tree, kept in its manifest (DESIGN.md §10): `order`, `by-meaning` or `as-given`, None for an agent nobody
    was asked about, which goes on as it was made; and `map`, whether each node holds a page of where in the tree one is."""
    held = tree.root.extra.get(SETTINGS) or {}
    return {"order": held.get("order"), "map": bool(held.get("map"))}


def _set(tree: SkillTree, order: str | None, map: bool | None) -> None:
    """Write what is told of the two settings into a tree, and leave the other as it is."""
    refuse_other(order)
    held = settings_of(tree)
    told = {**({"order": order} if order not in (None, held["order"]) else {}), **({"map": map} if map not in (None, held["map"]) else {})}
    if told:
        tree.root.extra[SETTINGS] = {**(tree.root.extra.get(SETTINGS) or {}), **told}


def _is_given(node: TreeNode) -> bool:
    return bool(node.skill_src) and Path(node.skill_src).parent.name == GIVEN


def places_in(tree: SkillTree) -> dict[str, str]:
    """What a skill that is given may be a part of, beside another given with it, each with its line: what was given before, the places made for
    such, and each branch with a persona of its own. The agent's own chains are none: they are how it thinks."""
    return {node.name: " ".join((node.description or "").split()) for node in tree.nodes()
            if node is not tree.root and (_is_given(node) or not node.skill_src or "_lord" in node.extra)}


def unsaid(tree: SkillTree) -> list[TreeNode]:
    """The skills given to an agent that stand directly under its root, and nobody said why."""
    return [node for node in tree.root.children if _is_given(node) and WHY not in node.extra]


def order_given(gba: GBA) -> "tuple[dict, dict, set]":
    """What is asked about when an agent's skills are to be ordered: (`unsaid`: name -> its line and page, the places there are, every name taken).
    One that stands under a node already stays: a chain may choose among what stands there."""
    tree = _held_tree(gba)
    pile = {node.name: said_and_page(node) for node in unsaid(tree)}
    return pile, {name: line for name, line in places_in(tree).items() if name not in pile}, _held_names(tree)


def _held_already(name: str, given: bool) -> ValueError:
    return ValueError(f"cannot give the skill {name!r}: the agent already has a node of that name"
                      + (", given before; `again` puts this one in its place" if given else ", and two nodes of one name would be one folder"))


def _was_given(gba: GBA, node: TreeNode | None) -> bool:
    return bool(node and node.skill_src and Path(node.skill_src).parent == gba.root.parent / f".{gba.root.name}.src" / GIVEN)


def asked_about(gba: GBA, sources, *, again: bool = False) -> "tuple[dict, dict, set]":
    """As `order_given`, of skills that are about to be given, each by its folder: only those the agent does not hold yet. One it would not take
    is refused here, before anybody is asked where the others go."""
    tree = _held_tree(gba)
    nodes, names = {node.name: node for node in tree.nodes()}, _held_names(tree)
    for source in map(Path, sources):
        name = slugify(Skill.read(source).name) if (source / "SKILL.md").is_file() else None
        if name in names and not (again and _was_given(gba, nodes.get(name))):
            raise _held_already(name, _was_given(gba, nodes.get(name)))
    held = set(nodes)
    pile = {}
    for source in map(Path, sources):
        if (source / "SKILL.md").is_file() and loads(skill := Skill.read(source)) and slugify(skill.name) not in held:
            pile[slugify(skill.name)] = (skill.description, skill.content)
    return pile, places_in(tree), _held_names(tree)


def put_in_order(gba: GBA, order: Order) -> None:
    """Move the skills an order names in the agent's tree, or leave the agent as it was."""
    refuse_by_hand(gba)
    before, tree = gba.manifest.read_text(encoding="utf-8"), _held_tree(gba)
    _refuse_missing_sources(gba, tree)
    arrange(tree.root, {node.name: node for node in tree.nodes()}, order)
    try:
        viol, n, lords = _apply_tree(gba, tree)
        if viol:
            raise ValueError(f"the agent's tree could not be walked in that order: {viol} violation(s)")
    except BaseException:
        _apply_tree(gba, _tree_of(json.loads(before), gba.root))
        raise
    gba.report.update({"indexed_skills": n, "lords": lords})


def give_skill(gba: GBA, *sources: str | Path, under: str | None = None, again: bool = False, why: str | None = None,
               order: "str | Order | None" = None) -> list[dict]:
    """Give the agent skills that are made already, whatever compiler made them: each of `sources` is a skill's folder. The
    page is copied among the agent's own sources, so the agent rebuilds without the folder it came from, and becomes a
    node of its tree — under the node named `under`, which is made when the tree has none, so that a skill chain can
    choose among what is given there (`[choice:<under>]`); else under the root.

    An agent whose tree is ordered by what its skills mean (`settings_of`) takes none before somebody said what it is a part of: `under`, with
    `why`, or an `Order` (`order.read`, `order.ask`), which says it of each; the root by its own name for what is a part of nothing there. Else
    `NobodySaid` is raised, and nothing written. `order="as-given"` puts them under the root this once, unasked.

    Everything is asked before anything is written, and a give that fails leaves the agent as it was. Refused: a folder
    that holds no skill Claude Code would load, and a name the agent already holds — unless it was given before and
    `again` says that this one takes its place: what somebody changed in the page it replaces is copied beside it first. Returns,
    for each, its `name`, its `coord`, `left`, the files beside its page, which a tree does not carry, and `kept_beside`."""
    if not sources:
        raise ValueError("name the folder of at least one skill to give")
    refuse_by_hand(gba)
    before = gba.manifest.read_text(encoding="utf-8")
    tree = _held_tree(gba)
    _refuse_missing_sources(gba, tree)
    home = gba.root.parent / f".{gba.root.name}.src" / GIVEN
    held, nodes = _held_names(tree), {n.name: n for n in tree.nodes()}
    if under is not None and not re.search(r"[A-Za-z0-9]", under):
        raise ValueError(f"cannot give anything under {under!r}: a node's name needs a letter or a digit")
    under = slugify(under) if under else None
    made: dict[str, tuple[dict[str, bytes], Skill, str, list[str]]] = {}
    for source in map(Path, sources):
        if not (source / "SKILL.md").is_file():
            raise FileNotFoundError(f"{source} is no skill's folder: it holds no SKILL.md")
        skill = Skill.read(source)
        if not loads(skill):
            raise ValueError(f"the skill in {source} would not load: its frontmatter gives no name and description")
        name = slugify(skill.name)
        if name in made:
            raise ValueError(f"two of the skills given are called {name!r}, and two nodes of one name would be one folder")
        given = _was_given(gba, nodes.get(name))
        if name == under or name in held and not (given and again):
            raise _held_already(name, given)
        kind = {"skillchain": "sc", "cor": "cor", "ac": "ac"}.get(skill_kind(source), "skill")
        pages = {file: (source / file).read_bytes() for file in PAGE if (source / file).is_file()}
        made[name] = (pages, skill, kind, sorted(p.name for p in source.iterdir() if p.name not in (*PAGE, WROTE)))

    new = [name for name in made if name not in nodes]
    told = order if isinstance(order, Order) else None
    if told is None:
        refuse_other(order)
    elif under or sorted(told.skills) != sorted(new):
        raise ValueError(f"the order speaks of {', '.join(sorted(told.skills))}, and what is new to the agent is {', '.join(sorted(new)) or 'nothing'}" if not under else
                         "say the place by `under` or by an order, not by both")
    if why and unfilled(why):
        raise ValueError(f"`why` still holds the words that ask for it, {why.strip()!r}: say in their place what makes it so")
    if why and not under:
        raise ValueError("`why` says what makes a skill a part of the node named with `under`, and none is named")
    if new and not under and told is None and (order or settings_of(tree)["order"]) == BY_MEANING:
        raise NobodySaid(new, places_in(tree), tree.root.name)

    homes = {name: _Given(home / name) for name in made}
    try:
        parent = tree.root
        if under:
            parent = nodes.get(under)
            if parent is None:
                parent = TreeNode(under, "skill", description=f"{under}: what this agent can choose from")
                tree.root.children.append(parent)
        for name, (pages, skill, kind, _) in made.items():
            homes[name].put(pages)
            if name in nodes:
                nodes[name].description, nodes[name].kind = skill.description, kind
            else:
                nodes[name] = TreeNode(name, kind, description=skill.description, skill_src=str(home / name),
                                       extra={WHY: " ".join((why or "").split()) or "no reason was given"} if under else {})
                parent.children.append(nodes[name])
        if told:
            arrange(tree.root, nodes, told)
        viol, n, lords = _apply_tree(gba, tree)
        if viol:
            raise ValueError(f"the agent's tree could not be walked with what is given: {viol} violation(s)")
    except BaseException:
        for held_page in homes.values():
            held_page.back()
        if home.is_dir() and not any(home.iterdir()):
            home.rmdir()
        _apply_tree(gba, _tree_of(json.loads(before), gba.root))
        raise
    gba.report.update({"indexed_skills": n, "lords": lords})
    where = {place.node.name: place.node.coord for place in placed(tree, gba.root)}
    return [{"name": name, "coord": where[name], "left": beside,
             "kept_beside": [str(copy) for copy in homes[name].copies]} for name, (_, _, _, beside) in made.items()]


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
    """Select's search half: BM25 over the GBA's live tree (the agent does the neural-match), a name written together found by its single
    words as well (`found.find`). `scope_coord` restricts to a subtree (`0.1` → only `0.1` + descendants) — where you are = what you
    see. `newest_only` forwards only the newest `version` per logical skill — the self-expansion routing."""
    return find(gba.root, query, scope_coord=scope_coord, limit=limit, newest_only=newest_only)


def rebuild_gba(root: str | Path, *, mine_beside: bool = False, order: str | None = None, map: bool | None = None) -> tuple[int, int, int]:
    """Write a GBA again from its own manifest, its sources beside it — the one path every tree change takes
    (`_apply_tree`), here with the tree it already holds, so a generator's change or a new release reaches what it wrote.
    What a person changed by hand is refused, or, with `mine_beside`, copied beside itself first (`keep_beside`). `order` and `map` change a setting
    of its tree (`settings_of`). Returns (violations, indexed_skills, lords)."""
    refuse_other(order)
    g = load_gba(root)
    if mine_beside:
        keep_beside(g.root / name for name in by_hand(g))
    else:
        refuse_by_hand(g)
    tree = _held_tree(g)
    _set(tree, order, map)
    return _apply_tree(g, tree)


def _manifest(root: Path) -> dict:
    """The manifest of the GBA at `root`; `FileNotFoundError` naming the folder when it holds none, `OSError` naming the
    file when it cannot be read as one."""
    if not (root / "gba.json").is_file():
        raise FileNotFoundError(f"{root} is no GBA: it holds no gba.json")
    return read_manifest(root / "gba.json")


def load_gba(root: str | Path) -> GBA:
    """Re-open an existing GBA from disk (cold) by reading its manifest; `FileNotFoundError` for a folder with none."""
    root = Path(root).resolve()
    man = _manifest(root)
    return GBA(domain=man.get("domain", man.get("name", root.name)), root=root, closed=True)


def loads(skill: Skill) -> bool:
    """Whether Claude Code's loader reads a skill: the frontmatter SkillTree's skill type finds, read as YAML, is a
    mapping whose `name` and `description` are text (the market package's `loader_frontmatter`)."""
    from ccmarket.metadata import loader_frontmatter
    fm = loader_frontmatter(skill)
    return isinstance(fm, dict) and isinstance(fm.get("name"), str) and isinstance(fm.get("description"), str)


def _shape(tree: SkillTree) -> list[tuple]:
    """Each node's name, kind and depth, in order — what the manifest and the tree on disk must agree on."""
    return [(p.node.name, p.node.kind, p.depth) for p in placed(tree, "")]


def check_gba(root: str | Path) -> dict:
    """Re-check a GBA's closure on disk, after the fact — the gate `closed` names: every body its manifest names is
    present beside it; its materialized tree (`skilltree.json`) has the manifest's shape and can be walked, with zero
    violations; every `SKILL.md` in the folder is a node of that tree or the `bandit-chain-system` copy, so a skill
    written by hand into it is UNLISTED; and every `SKILL.md`, read through SkillTree's skill type, has a frontmatter YAML reads as a
    mapping with a `name` and a `description`. A folder below it holding its own `gba.json` is another agent — it and its `.<name>.src/` beside it
    are checked on their own. The folder is read as an AIOS's walk reads it: no folder no program's source lives in,
    and no other checkout below it (`Folder.files_named`). Every node's `SKILL.md` is also compared, byte for byte, with what its source
    materializes to — the manifest's tree written again into a scratch folder — so a body edited by hand inside
    the tree is EDITED; and every other file the agent was written with, its role and its rules among them, is held to the sum it was
    left with, so that one changed since is CHANGED BY HAND (`by_hand`). `make_gba` reports `closed` once, at creation; this reads it again."""
    root = Path(root).resolve()
    manifest = _manifest(root)
    stated = _tree_of(manifest, root)
    missing = _missing_sources(stated)
    edited = [] if missing else _edited_pages(root, stated)       # with a source missing there is nothing to compare a body with
    theirs = [name for name in by_hand(load_gba(root)) if name not in edited]
    violations = [str(v) for v in walkable(root)]
    expected = {(Folder(root).skills_root / "bandit-chain-system").resolve()}
    try:                                                      # the tree on disk, each node where it was written
        standing = SkillTree.load_written(root / "skilltree.json")
        expected |= {p.skill_folder.resolve() for p in placed(standing, root)}
        tree_matches = bool(standing.root.coord) and _shape(standing) == _shape(stated)
    except (OSError, ManifestError):
        tree_matches = False
    nested = {d for p in Folder(root).files_named("gba.json") if p.parent.resolve() != root   # another agent and its sources
              for d in (p.parent.resolve(), p.parent.resolve().parent / f".{p.parent.name}.src")}
    skills, unparsed, unlisted = Folder(root).files_named("SKILL.md"), [], []
    skills = [p for p in skills if not is_map_dir(p.parent)]          # a node's map is no skill
    for p in skills:
        rel = p.relative_to(root).as_posix()
        if p.parent.resolve() not in expected and not any(n in p.resolve().parents for n in nested):
            unlisted.append(rel)
        if not loads(Skill.read(p.parent, errors="replace")):
            unparsed.append(rel)
    return {"root": str(root), "skills": len(skills), "missing_sources": missing, "violations": violations,
            "tree_matches_manifest": tree_matches, "unlisted_skills": unlisted, "unparsed_frontmatter": unparsed,
            "edited_bodies": edited, "changed_by_hand": theirs,
            "unsaid": sorted(node.name for node in unsaid(stated)) if len(unsaid(stated)) > 1 and settings_of(stated)["order"] != AS_GIVEN else [],
            "closed": bool(skills) and not missing and not violations and tree_matches and not unlisted
                      and not unparsed and not edited and not theirs}
