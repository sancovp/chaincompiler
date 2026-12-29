"""bandit.py — the bandit's headline capability.

The default persona (`corcc.BANDIT`, the ChainSelector) does ONE big move: given a
domain, **roll up the AC→CoR→SC algebra and CLOSE it** into a self-contained
*bandit chain system* — a domain-specific persona (an AIOS dir) whose CoR is the
bandit, carrying instructions to (a) build its own KB and (b) walk that KB with
GlyphSteer chains to improve itself.

Then `hierarchicalize` applies the SAME move over everything the bandit is *made
of* (accc · corcc · sccc · glyphsteer · skilltree · si · honeyc ·
rulecatcher) — the homoicon: the bandit views its own composition as a domain and
mints a closed chain system for each part, organized into one granular self-view.

    roll_up_algebra(domain, atoms, ...) -> BanditChainSystem     (closed: bool)
    hierarchicalize(workdir, ...)        -> SelfView             (a tree of systems)

Exported from `chainaios` (the agent tier above the chain compilers — DESIGN.md §7);
the chaincompiler base never imports it.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import ClassVar, Tuple

import accc
import corcc
import sccc
from corcc.notation import BANDIT, Move, PersonaSpec

from .aios import Folder
from chaincompiler import refuse_others, slugify, stands, write_skill   # the CC base (chainaios is ABOVE CC + the *CC)
from chaincompiler.skillpack import place_tree, refuse_page
from chaincompiler.standing import WROTE, changed, place_texts
from chaincompiler.syntax import is_persona_text
from chaincompiler.syntax import Field, Legend, Persona, Piece, Text, register_syntax, rune_legend


@register_syntax
class PersonaAiosSyntax(Persona):
    """The persona AIOS's `CLAUDE.md` a roll-up writes: who it is, its closed algebra, its knowledge base, how it
    improves itself, its loop — in the rune chain, its legend carried."""
    SYNTAX: ClassVar[str] = "bandit_persona_aios"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("identity", "algebra", "kb", "improve", "loop", "legend", "modes",
                                           "extra")
    LANGUAGE: ClassVar[str] = "rune"

    identity: Piece
    algebra: Piece
    kb: Piece
    improve: Piece
    loop: Piece
    legend: Legend = Field(default_factory=rune_legend)


# ── the domain-specialized bandit (the selector, given a domain flavor) ──────
def domain_bandit(domain: str, blurb: str = "") -> PersonaSpec:
    """The BANDIT (ChainSelector) specialized to a domain. Same explore/exploit
    moves (Task→Recall→Decide→Execute→Reward); the domain rides in the name, the
    blurb, and an added Task cue. A *flavor* is a single proven chain; this is the
    selector itself, pointed at one domain — so it still chooses select-vs-construct."""
    b = blurb or (f"in the {domain} domain: frame the task, recall a proven {domain} "
                  f"chain, choose exploit (select a golden chain) vs explore "
                  f"(construct a new one), execute it, record the reward")
    moves = list(BANDIT.moves)
    moves[0] = Move("Task", BANDIT.moves[0].cues + (f"the {domain} task", f"in {domain}"))
    return PersonaSpec(name=f"{domain.capitalize()}Bandit", moves=tuple(moves), blurb=b)


# ── the two self-improvement instruction blocks the persona carries ──────────
def kb_instructions(domain: str) -> str:
    """How this persona builds its OWN knowledge base (the first self-instruction)."""
    return "\n".join([
        f"## Build your own KB ({domain})",
        "",
        "You maintain a knowledge base under `kb/`. It is yours — grow it as you work:",
        "",
        f"1. **Record** — every time you run a {domain} chain, write what happened to a",
        f"   `kb/<topic>.md` note: the task, the chain you chose (select vs construct),",
        "   the reward, and what you'd do differently. One note per topic; append, don't overwrite.",
        "2. **Tag** — head each note with a `glyphs:` line (a facet of your grade vocabulary, e.g.",
        "   `🏆`/`✅`/`⚠️`/`❌`) recording how well the chain worked. The grade is the reward signal.",
        "3. **Index** — the KB is a corpus; treat each note as a chunk. Your grade vocabulary,",
        "   `legend.json` (GlyphSteer's), is the controlled glyph vocabulary you annotate with.",
    ])


def glyphsteer_improve_instructions(domain: str) -> str:
    """How this persona walks its KB with GlyphSteer chains to improve ITSELF."""
    return "\n".join([
        f"## Improve yourself via GlyphSteer chains ({domain})",
        "",
        "Your KB is not static — you read it back through GlyphSteer to get better:",
        "",
        "1. **Annotate** the KB with your grade vocabulary (`glyphsteer.annotate_chunk`) so each note",
        "   carries its grade facet lexically (the ASCII tag) and densely (the emoji direction).",
        "2. **Steer** retrieval: when a new task arrives, `glyphsteer.search(con, task, facet=🏆)`",
        "   surfaces your *best-graded* prior chains first — that is the `Recall` move made real.",
        "   The markers steer the match and are stripped before you read (the HIDE invariant).",
        "3. **Promote** — when a constructed chain earns 🏆 twice, FILE A GOLDENIZATION REQUEST",
        "   (goldenreq) with the graded notes as evidence — never self-fold to golden; promotion",
        "   happens only on an accepted verdict. Demote ❌ chains out of `Recall`.",
        "4. **Loop** — this is your reward update: the KB + the grade vocabulary ARE your bandit policy,",
        "   improved by reading yourself. Re-run after every batch of tasks.",
    ])


@dataclass
class BanditChainSystem:
    """A rolled-up, CLOSED chain system for one domain — the bandit's output type.
    Every field is (a path to) the one type, a skill dir, except `closed`/`report`."""
    domain: str
    ac: list[Path]
    cor: Path
    sc: Path
    persona_dir: Path
    tree_root: Path
    closed: bool
    report: dict = field(default_factory=dict)


def refuse_chain(folder: str | Path) -> None:
    """Refuse to compile a skill chain into a folder that holds one of its two files and not the other."""
    files = [Path(folder) / "SKILL.md", Path(folder) / "chain.json"]
    refuse_others(files, lambda file: all(f.is_file() for f in files), instead="Give it another name, or name another folder")


def refuse_tree(folder: str | Path) -> None:
    """Refuse to write a tree into a folder that holds anything and no tree."""
    if stands(folder) and not (Path(folder) / "skilltree.json").is_file():
        refuse_others([folder], instead="Name another folder")


def _persona_folder(root: Path, domain: str, persona: PersonaSpec, selector: bool) -> Path:
    return root / slugify(f"{domain}-bandit-persona" if selector else f"{domain}-{persona.name}-persona")


def _refuse_a_roll_up(domain: str, acs: list[str], persona: PersonaSpec, pdir: Path, skills: Path, out: Path) -> None:
    """Everything a roll-up writes, asked for before its first write: its pages, its chain, its persona's folder, its tree."""
    for name in acs:
        refuse_page(skills / slugify(name), {"kind": "attention-chain"})
    refuse_page(skills / slugify(persona.name), {"kind": "chain-of-reasoning"})
    refuse_chain(out / slugify(domain))
    role = Folder(pdir).claude_md
    ours = role.is_file() and is_persona_text(role.read_text(encoding="utf-8", errors="replace"))
    refuse_others([role, pdir / "legend.json", pdir / "kb" / "README.md"], lambda file: ours, instead="Name another folder")
    refuse_tree(out / f"{slugify(domain)}-tree")
    for folder in (pdir, out / f"{slugify(domain)}-tree"):
        theirs = changed(folder / WROTE, folder)
        if theirs:
            raise FileExistsError(f"{', '.join(theirs)} in {folder} changed since it was made here, so nothing was written over it. To "
                                  f"make it anew, move it away first, with your words in it")


def _write_persona_aios(domain: str, persona: PersonaSpec, ac: list[Path], cor: Path,
                        sc: Path, root: Path, *, selector: bool = True) -> Path:
    """Write the domain-specific persona as an AIOS dir: CLAUDE.md (the persona) +
    legend.json (its grade vocabulary, GlyphSteer's; the CLAUDE.md's legend section is the rune
    chain's, and the text never calls the two by one word) + kb/ (its own knowledge base) + a skills/ pointer.
    A persona IS a CLAUDE.md inside a dir — not a single SKILL.md.

    `selector=True` = the default bandit (the ChainSelector); False = a custom
    PersonaSpec CoR — same AIOS shape (KB + glyphsteer self-improvement), but the
    role text and loop render from the persona's own moves."""
    pdir = _persona_folder(root, domain, persona, selector)
    texts: dict[str, str] = {}

    # the grade vocabulary this persona annotates its KB with (GlyphSteer's built-in GRADE)
    try:
        from glyphsteer import GRADE
        from glyphsteer.legend import to_legend
        texts["legend.json"] = json.dumps(to_legend(GRADE), indent=2, ensure_ascii=False)
        legend_line = "Grade vocabulary: `legend.json` (GlyphSteer GRADE: 🏆 ✅ ⚠️ ❌), apart from the rune chain's Legend."
    except Exception:  # glyphsteer not installed — the persona still stands
        legend_line = "Grade vocabulary: install `glyphsteer` to enable it."

    moves = " → ".join(m.name for m in persona.moves)
    who = "the ChainSelector" if selector else "a chain-of-reasoning persona"
    kind = "a bandit chain system" if selector else "a rolled-up chain system"
    claude_md = PersonaAiosSyntax(
        identity=Text(text="\n".join([
            f"# {persona.name} — {kind} for `{domain}`",
            "",
            f"You are the **{persona.name}**: {who} ({moves}), specialized to the "
            f"`{domain}` domain. {persona.blurb}.",
        ])),
        algebra=Text(text="\n".join([
            "## Your closed algebra (the chains you were rolled up from)",
            "",
            "These three skill dirs are your minted, closed AC→CoR→SC algebra:",
            "",
            *[f"- **AC** (how to think): `{p.parent.name}`" for p in ac],
            f"- **CoR** ({'the bandit, spoken' if selector else 'spoken — the melt-gauge'}): `{cor.parent.name}`",
            f"- **SC** (the rollup): `{sc.parent.name}`",
            "",
            legend_line,
        ])),
        kb=Text(text=kb_instructions(domain)),
        improve=Text(text=glyphsteer_improve_instructions(domain)),
        loop=Text(text="\n".join([
            "## The loop",
            "",
            ("`Task → Recall (search your KB, 🏆-faceted) → Decide (select golden vs construct new) "
             "→ Execute → Reward (grade it, write the KB note)` — then improve yourself by reading the KB back."
             if selector else
             f"`{moves}` — perform the moves in order on every task (the last move is your held "
             "convergence; skipping or scrambling them = the persona is melting). Grade each run in "
             "the KB, then improve yourself by reading the KB back."),
        ]))).render()
    place_texts(pdir, {**texts, "CLAUDE.md": claude_md})
    note = pdir / "kb" / "README.md"
    note.parent.mkdir(exist_ok=True)
    if not note.exists():                                     # the knowledge base is the persona's own from then on
        note.write_text(f"# {domain} KB\n\nThis persona's knowledge base. One note per topic, each headed "
                        f"with a `glyphs:` grade line. See `../CLAUDE.md` for the protocol.\n", encoding="utf-8")
    return pdir


def _forge_gated(name: str, atom: str, *, db: str, strict: bool = True):
    """Forge the language of one attention chain and gate the chain against it, the gate strict when the forge is.
    A constructor forges a language from the very chain it packages, and a chain is never refused by the language
    made from it (measured on every corpus under `packages/accc/examples`), so pinning the vocabulary here refuses
    no chain a caller gives; what it gives is a language that is this chain's own, which a chain of the same shape
    in other words does not pass. The language is made of this chain alone (`replace=True`): a name minted again
    with another chain, into a store that already holds its language, gets the new chain's language and is never
    refused by the old one's rules. Raises `ValueError` naming the violations when the gate refuses the chain."""
    language = accc.forge(name, [atom], db=db, strict=strict, replace=True)
    violations, _ = accc.gate(language, atom)
    if violations:
        raise ValueError(f"the attention chain {name!r} does not pass its own gate: "
                         f"{[getattr(v, 'message', str(v)) for v in violations]}")
    return language


def roll_up_algebra(domain: str, atoms: list[str] | dict[str, str | tuple[str, str]],
                    *, db: str, skills_dir: str,
                    out_dir: str, blurb: str = "", persona_root: str | None = None,
                    sequence: str | None = None,
                    persona: PersonaSpec | None = None, strict: bool = True) -> BanditChainSystem:
    """Mint a domain's AC(s) + CoR + SC, build its persona AIOS, and CLOSE it.

    Each attention chain is forged with its vocabulary pinned (`strict=True`) and gated against the language
    forged from it before it is packaged; `strict=False` forges its shape alone.

    `atoms` = the attention-chain strings (the inner templates): a list (auto-named
    `{domain}-attention[-N]`) or a dict `name -> atom` / `name -> (atom, description)`
    to control the minted AC package names. The CoR defaults to the domain-specialized
    BANDIT (not a flavor — the selector itself); pass `persona=` a custom `PersonaSpec`
    to seat a domain CoR instead (e.g. an SDNA v2 profile's melt-gauge chain) — same
    AIOS + KB + glyphsteer self-improvement, role text rendered from its moves.
    Closure = every minted artifact is the one type AND the organizing SkillTree
    validates.
    """
    from skilltree import SkillTree, TreeNode, walkable

    skills_dir = str(skills_dir)
    # 1. AC(s) — accc forges + packages each atom into a skill dir
    if isinstance(atoms, dict):
        normalized = [(name, *(val if isinstance(val, tuple) else (val, None)))
                      for name, val in atoms.items()]
    else:
        normalized = [((f"{domain}-attention" if len(atoms) == 1
                        else f"{domain}-attention-{i+1}"), atom, None)
                      for i, atom in enumerate(atoms)]
    selector = persona is None
    persona = persona or domain_bandit(domain, blurb)
    _refuse_a_roll_up(domain, [name for name, _, _ in normalized], persona,
                      _persona_folder(Path(persona_root or out_dir), domain, persona, selector), Path(skills_dir), Path(out_dir))
    ac_paths: list[Path] = []
    for name, atom, desc in normalized:
        _forge_gated(name, atom, db=db, strict=strict)
        ac_paths.append(Path(accc.package(name, atom, out_dir=skills_dir, description=desc)))

    # 2. CoR — the domain-specialized bandit by default, or the supplied persona
    forged = corcc.forge_persona(persona, db=db)
    cor = Path(corcc.package(forged, out_dir=skills_dir))

    # 3. SC — roll the AC(s) + the bandit CoR up into one sequence (the closure op)
    seq = sequence or (
        " ⇒ ".join(f"[ac:{p.parent.name}]" for p in ac_paths)
        + f" ⇒ [cor:{cor.parent.name}] ⇒ |{domain.capitalize()}|")
    sccc.forge(domain, [seq], db=db)
    sc = Path(sccc.package(domain, seq, out_dir=out_dir, skills_dir=skills_dir))

    # 4. the domain-specific persona AIOS (CLAUDE.md + legend + KB + glyphsteer self-improve)
    persona_dir = _write_persona_aios(
        domain, persona, ac_paths, cor, sc, Path(persona_root or out_dir), selector=selector)

    # 5. CLOSE — organize into a SkillTree, and ask whether it can be walked (the algebra closes ⇔ no violations)
    tree = SkillTree(TreeNode(slugify(domain), "sc", description=f"{domain} — {persona.blurb}",
        children=[TreeNode(slugify(persona.name), "cor", description=persona.blurb, children=[
            TreeNode(slugify(p.parent.name), "ac", description=f"attend ({domain})") for p in ac_paths
        ])]))
    tree_root = Path(out_dir) / f"{slugify(domain)}-tree"
    place_tree(tree, tree_root)
    violations = walkable(tree_root)
    minted_ok = all(p.exists() and p.name == "SKILL.md" for p in [*ac_paths, cor, sc])
    closed = minted_ok and len(violations) == 0

    return BanditChainSystem(
        domain=domain, ac=ac_paths, cor=cor, sc=sc, persona_dir=persona_dir,
        tree_root=tree_root, closed=closed,
        report={"sequence": seq, "minted_ok": minted_ok, "violations": len(violations),
                "moves": [m.name for m in persona.moves]})


# ── the bandit's own composition (what it is MADE OF) ───────────────────────
# Each entry: name -> (what that part IS, [its REAL operations as attention chains]).
# The atoms decompose each component into its actual public moves, so the self-view
# is genuinely granular: root → component → that component's operations.
COMPONENTS: dict[str, tuple[str, list[str]]] = {
    "accc":        ("attention chains — how to think; inner, silent templates", [
                    "[Examples] ⇒ [Grammar] ⇒ |Forge|",
                    "[AC] ⇒ [Grammar] ⇒ |Gate|",
                    "[Language] ⇒ [Foci] ⇒ |Package|"]),
    "corcc":       ("chains of reasoning — spoken, end in a decision", [
                    "[PersonaSpec] ⇒ [InnerAC] ⇒ |ForgePersona|",
                    "[CoRText] ⇒ [Moves] ⇒ |Lint|",
                    "[Persona] ⇒ [Chain] ⇒ |Package|"]),
    "sccc":        ("skill chains — sequence AC+CoR+skills into the closed composite", [
                    "[Sequence] ⇒ [StepRefs] ⇒ |Parse|",
                    "[Steps] ⇒ [Packages] ⇒ |Resolve|",
                    "[Sequence] ⇒ [Rollup] ⇒ |Package|"]),
    "glyphsteer":  ("dual-regime retrieval steering — glyph facets, hidden on return", [
                    "[Chunk] ⇒ [Glyph] ⇒ |Annotate|",
                    "[Chunks] ⇒ [FTS5] ⇒ |Index|",
                    "[Query] ⇒ [Facet] ⇒ |Search|",
                    "[Indexed] ⇒ [Clean] ⇒ |Hide|"]),
    "skilltree":   ("progressive-disclosure tree of skill dirs (Read-breadcrumbs)", [
                    "[Tree] ⇒ [Dirs] ⇒ |Materialize|",
                    "[Root] ⇒ [Breadcrumbs] ⇒ |Validate|",
                    "[Corpus] ⇒ [BM25] ⇒ |Search|"]),
    "si":          ("self-interpreter — walk + execute the tree", [
                    "[Root] ⇒ [Reachable] ⇒ |Walk|",
                    "[Name] ⇒ [SkillMd] ⇒ |Read|",
                    "[Source] ⇒ [Env] ⇒ |Interpret|"]),
    "honeyc":      ("the compiler — a dense-rune chain rendered many ways", [
                    "[Rune] ⇒ [AST] ⇒ |Parse|",
                    "[AST] ⇒ [Statements] ⇒ |Normalize|",
                    "[Statements] ⇒ [Lens] ⇒ |Render|"]),
    "rulecatcher": ("the gate — learn a grammar, lint to ok/orthogonal/syntax_break", [
                    "[Examples] ⇒ [Rules] ⇒ |Learn|",
                    "[Text] ⇒ [Rules] ⇒ |Lint|",
                    "[Violations] ⇒ [Verdict] ⇒ |Classify|"]),
}


@dataclass
class SelfView:
    """The bandit's granular view of itself: a closed chain system per component,
    organized into one master SkillTree."""
    systems: list[BanditChainSystem]
    tree_root: Path
    closed: bool
    report: dict = field(default_factory=dict)


def hierarchicalize(*, workdir: str | Path, components: dict | None = None) -> SelfView:
    """Apply `roll_up_algebra` over everything the bandit is composed of — a closed
    chain system per part — and assemble them into ONE master SkillTree: the bandit's
    more-granular view of itself (the homoicon, the self-application)."""
    from skilltree import SkillTree, TreeNode, walkable

    components = components or COMPONENTS
    work = Path(workdir)
    refuse_tree(work / "bandit-self-tree")
    work.mkdir(parents=True, exist_ok=True)
    db = str(work / "self.db")
    skills = work / "skills"; skills.mkdir(exist_ok=True)
    dist = work / "dist"; dist.mkdir(exist_ok=True)
    personas = work / "personas"; personas.mkdir(exist_ok=True)

    systems: list[BanditChainSystem] = []
    for name, (blurb, atoms) in components.items():
        systems.append(roll_up_algebra(
            name, atoms, db=db, skills_dir=str(skills), out_dir=str(dist),
            blurb=blurb, persona_root=str(personas)))

    # the master self-view: root "bandit-self" over each component's rolled-up system
    master = SkillTree(TreeNode("bandit-self", "sc",
        description="the bandit's granular view of its own composition", children=[
            TreeNode(slugify(s.domain), "cor", description=components[s.domain][0],
                     children=[TreeNode(slugify(p.parent.name), "ac",
                                        description=f"attend ({s.domain})") for p in s.ac])
            for s in systems]))
    tree_root = work / "bandit-self-tree"
    place_tree(master, tree_root)
    violations = walkable(tree_root)
    closed = all(s.closed for s in systems) and len(violations) == 0

    return SelfView(systems=systems, tree_root=tree_root, closed=closed,
                    report={"components": list(components), "violations": len(violations),
                            "all_closed": all(s.closed for s in systems)})
