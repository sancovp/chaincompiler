"""PersonaCC — the Persona Compiler-Compiler. Composes ACCC + CORCC.

Same *CC shape as ACCC / CORCC / SCCC: catch the notation, LINT it (so the model
never emits a malformed persona), compile it to a markdown body, and PACKAGE that
as `<name>/SKILL.md`. PersonaCC judges no content — only the SYNTAX and the
STRUCTURE of the bundle (the ratified definition: blocks + ACs + ≥1 CoR that uses
them).

Where it sits: ACCC forges an attention chain; CORCC forges a CoR (embedding an
AC); PersonaCC forges the whole PERSONA (a set of blocks + ACs + ≥1 CoR that uses
them) and SEATS it into `chainaios.make_gba(persona=…)`. ACCC → CORCC → PersonaCC.

The headline check is `uses_them` — the lint that makes the "…that USES them"
clause of the definition mechanically checkable. See its docstring for the rule
and the honest weakening.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
from pathlib import Path
import re
import tempfile
from typing import ClassVar, List, Optional, Tuple

from accc import Language as ACLanguage
from accc import forge as ac_forge
from accc import parse_ac
from corcc import Persona, PersonaSpec, cor_chain, forge_persona, prime_text
from chaincompiler import slugify, write_skill  # made FROM CC (CC re-exports APE's write_skill/slugify)
from chaincompiler.syntax import (LANGUAGES, AttentionChain, ChainOfReasoning, Field, KindedBlock, Legend, Piece, Text,
                                  gate_body, parse_chain, register_block, register_language, register_syntax,
                                  rune_legend)
from chaincompiler.syntax import Persona as PersonaTemplate   # APE's one persona template

from .notation import Block, PersonaBundle


# ── notation helpers ─────────────────────────────────────────────────────────
def _focus_set(chains: list[str]) -> set[str]:
    """Every focus (ordered `[Focus]` term AND the `|Held|`) across the chains."""
    foci: set[str] = set()
    for ch in chains:
        try:
            ordered, held = parse_ac(ch)
        except Exception:
            continue  # malformed chains are caught by `lint`, not here
        foci.update(ordered)
        if held:
            foci.add(held)
    return foci


def _derived_focus_set(bundle: PersonaBundle) -> set[str]:
    """The union of every CoR's OWN derived chain foci (= all its move names)."""
    return _focus_set([cor_chain(cor) for cor in bundle.cors])


# ── the notation lint (syntax + structure) ───────────────────────────────────
def lint(bundle: PersonaBundle) -> list[str]:
    """Syntax/structure lint of a persona bundle's NOTATION (the *CC check).

    Checks, without judging any content:
      - every AC string is a well-formed rune attention chain (parseable, has a
        bounded `|Held|`);
      - every CoR's derived chain is well-formed;
      - the bundle has ≥1 CoR and every block has a non-empty kind.

    Returns a list of human-readable issue strings (empty = clean notation), save for
    a CoR of fewer than two moves: it has no chain to lint, so corcc's `cor_chain`
    refuses it with a `ValueError` naming it, here and at every door that makes a
    chain from a CoR (`uses_them`, `forge_bundle`, `package`). This is the "is it
    well-formed?" gate; the "does the CoR use the ACs?" gate is the separate
    `uses_them` below.
    """
    issues: list[str] = []
    if not bundle.cors:
        issues.append("bundle has no CoR (a persona needs ≥1 CoR)")
    for i, ac in enumerate(bundle.acs):
        try:
            _, held = parse_ac(ac)
        except Exception as e:
            issues.append(f"AC[{i}] {ac!r}: not a well-formed attention chain ({e})")
            continue
        if not held:
            issues.append(f"AC[{i}] {ac!r}: no bounded |Held| convergence")
    for cor in bundle.cors:
        chain = cor_chain(cor)
        try:
            parse_ac(chain)
        except Exception as e:
            issues.append(f"CoR {cor.name!r} derived chain {chain!r}: malformed ({e})")
    for b in bundle.blocks:
        if not b.kind.strip():
            issues.append("a block has an empty kind")
    # TOTAL SYNTAXIFICATION: a chain-graded block that MELTS its own gauge is a hard
    # notation issue (folded in here). Prose blocks are only WARNINGS (soup is tolerated
    # for migration), so they ride the warnings channel of `lint_blocks` — folding them
    # in as issues would wrongly fail every migration-era bundle.
    block_issues, _block_warnings = lint_blocks(bundle)
    issues.extend(block_issues)
    return issues


# ── the language registry (TYPE ⊥ SYNTAX) — APE's own ─────────────────────────
# A block is (type, LANGUAGE, string). Each LANGUAGE carries its own melt-gauge: a callable
# `gate(body: str) -> list[str]` returning violation strings (empty = clean). The registry is APE's
# (`prompt_engineering.languages`): the rune chain is built in, and a language registered here is
# registered there, so APE's persona `check` and this package's lint run the one gate.

LANG_GATES = LANGUAGES   # APE's registry itself, never a copy


def register_lang_gate(name: str, fn) -> None:
    """Register a melt-gauge for a LANGUAGE in APE's registry: `fn(body: str) -> list[str]` (violations).

    TYPE ⊥ SYNTAX: registering a gate makes a language LINTABLE — blocks written in it then grade
    "chain" and are melt-gauged like any rune block. Until a language has a gate it is unlintable =
    soup-grade (its blocks grade "prose"). A name registered already is refused (`ValueError`), so no
    caller replaces another's gate."""
    register_language(name, fn)


def lint_blocks(bundle: PersonaBundle) -> tuple[list[str], list[str]]:
    """Block-level syntaxification gate → `(issues, warnings)`, dispatched by `lang`.

    For each description block, split on its `grade` (APE's registry of languages):
      - "chain" → run the language's gate through APE's registry (`gate_body`). A chain block
        that drifts out of its language is a hard ISSUE.
      - "prose" → a WARNING: "unsyntactified block: <kind>" for an unparsed rune body, or
        "no gate registered for lang=<x>" for a block in an unknown (unlintable) language.
        Tolerated soup, but flagged so the migration to one-notation-all-the-way-down is
        visible.

    Mirrors `uses_them`'s (violations, warnings) split.
    """
    issues: list[str] = []
    warnings: list[str] = []
    for b in bundle.blocks:
        if b.grade == "chain":
            for v in gate_body(b.body, b.lang):
                issues.append(f"block {b.kind!r} (lang={b.lang}) MELTS the gate: {v}")
        elif b.lang not in LANG_GATES:
            warnings.append(f"no gate registered for lang={b.lang}")
        else:
            warnings.append(f"unsyntactified block: {b.kind}")
    return issues, warnings


# ── the "…that USES them" lint (the headline check) ──────────────────────────
def uses_them(bundle: PersonaBundle, *, strict: bool = False) -> tuple[list[str], list[str]]:
    """Check the "…that USES them" clause of the persona definition.

    THE RULE (as ratified):
        Every CoR move name must appear as a FOCUS in at least one of the bundle's
        AC chains, OR in the CoR's OWN derived chain (`corcc.cor_chain(cor)`).

    Honest implementation note (the weakening, stated loudly). A CoR's own derived
    chain is `[m0] ⇒ [m1] ⇒ … ⇒ |m_last|` — so it ALWAYS contains every one of
    that CoR's move names. Taken literally, the "OR the CoR's own derived chain"
    escape hatch means a well-formed bundle can NEVER hard-fail. That is by design
    for the seed/proof bundles, whose ACs (their real attention atoms) legitimately
    do NOT re-list every CoR move — failing them would be wrong. So:

      - DEFAULT (`strict=False`): the escape hatch is ON. A move grounded by a real
        bundle AC is clean; a move grounded ONLY by its CoR's own derived chain is
        a WARNING ("declared but not wired to an attention chain"); a move grounded
        by NEITHER is a hard VIOLATION (only reachable via a structurally broken
        spec). This is the "weaken to a warning and SAY SO" mode.

      - STRICT (`strict=True`): the escape hatch is OFF. A move must be a focus in
        a real bundle AC or it is a VIOLATION. This is the teeth: it fires on any
        bundle whose CoR is not actually wired to its attention chains.

    Returns `(violations, warnings)` — lists of human-readable strings.
    """
    ac_foci = _focus_set(list(bundle.acs))
    violations: list[str] = []
    warnings: list[str] = []
    for cor in bundle.cors:
        own_foci = _focus_set([cor_chain(cor)])
        for move in cor.moves:
            n = move.name
            if n in ac_foci:
                continue  # grounded by a real bundle AC — fully wired
            if strict:
                violations.append(
                    f"{cor.name}.{n}: CoR move is not a focus in any bundle AC (strict)")
            elif n in own_foci:
                warnings.append(
                    f"{cor.name}.{n}: grounded only by the CoR's own derived chain, "
                    "not surfaced as a focus in any bundle AC")
            else:
                violations.append(
                    f"{cor.name}.{n}: move appears in neither the bundle ACs nor the "
                    "CoR's own derived chain (structurally broken)")
    return violations, warnings


# ── forge ────────────────────────────────────────────────────────────────────
@dataclass
class ForgedBundle:
    """The compiled artifacts of a persona bundle."""
    bundle: PersonaBundle
    ac_languages: list[ACLanguage]      # one forged AC language per bundle AC (via ACCC)
    personas: list[Persona]             # one forged persona per CoR (via CORCC)
    uses_violations: list[str] = field(default_factory=list)
    uses_warnings: list[str] = field(default_factory=list)
    notation_issues: list[str] = field(default_factory=list)  # includes any melted chain-block issues
    block_warnings: list[str] = field(default_factory=list)    # prose (unsyntactified) blocks — tolerated

    @property
    def name(self) -> str:
        return self.bundle.name

    @property
    def clean(self) -> bool:
        return not self.notation_issues and not self.uses_violations


def forge_bundle(bundle: PersonaBundle, *, db: str, strict_uses: bool = False) -> ForgedBundle:
    """Forge a persona bundle: forge each AC via ACCC, forge each CoR via CORCC.

    - Each AC string is forged into its own `accc` Language (ACCC → the `ac:` kind).
    - Each CoR (`corcc.PersonaSpec`) is forged into a `corcc.Persona` (which itself
      forges the CoR's inner attention chain — CORCC composes ACCC).
    - The bundle is linted (`lint`) for notation validity and gated by `uses_them`
      for the "…that uses them" clause.

    `strict_uses` selects the `uses_them` mode (see its docstring). An issue `lint`
    or `uses_them` reports never raises here — it is recorded on the `ForgedBundle`
    so the caller decides. A CoR of fewer than two moves does raise: `cor_chain`
    refuses it with a `ValueError` naming it, since no chain can be made of it.
    """
    notation_issues = lint(bundle)                 # already includes melted chain-block issues
    _block_issues, block_warnings = lint_blocks(bundle)  # recover the prose-block warnings
    ac_languages = [
        ac_forge(f"{slugify(bundle.name)}-ac{i}", [ac], db=db)
        for i, ac in enumerate(bundle.acs)
    ]
    personas = [forge_persona(cor, db=db) for cor in bundle.cors]
    violations, warnings = uses_them(bundle, strict=strict_uses)
    return ForgedBundle(
        bundle=bundle, ac_languages=ac_languages, personas=personas,
        uses_violations=violations, uses_warnings=warnings, notation_issues=notation_issues,
        block_warnings=block_warnings,
    )


# ── the persona syntaxes: a bundle on APE's persona template ─────────────────
BUNDLE_INTRO = ("This is a **persona** — a set of DESCRIPTION BLOCKS, a set of ATTENTION CHAINS "
                "(how to think), and one or more CHAINS OF REASONING (spoken, ending in a decision) "
                "that use them. Adopt the blocks; think along the attention chains; perform the CoR.")


@register_block
class TitledBlock(KindedBlock):
    """A description block on APE's template: a kinded block whose text carries its kind as a `##` heading — the kind
    the bundle gave (`title`, any string), while `kind` is the name the block is marked by (`marker_kind`). Registered
    in APE's block registry, and the type of both syntaxes' `blocks`, so a persona's declarative spec builds it again."""
    title: Optional[str] = None

    def render(self) -> str:
        return f"## {(self.title or self.kind).replace('_', ' ').strip().title()}\n\n{self.body.strip()}"


def _marker_taken(name: str) -> bool:
    """Whether APE's kinded block takes `name` as a block's kind (its own rule for a marker's name)."""
    try:
        KindedBlock(kind=name, body="")
        return True
    except ValueError:
        return False


def marker_kind(kind: str) -> str:
    """The name a description block of `kind` is marked by in a persona text. A block's kind is any string (notation's
    `Block`), while APE marks a kinded block by its kind, takes only a name of letters, digits, `-` and `_`, and refuses
    one that names a section of the syntax, since its marker would be read as that section's. So the kind is its own
    marker when APE takes it, it names no section of personacc's syntaxes and it is not of the made form below; any
    other kind is marked `block-<its letters>-<six hex of its hash>`, a name no such kind can be, one per kind."""
    sections = set(PersonaBundleSyntax.SECTIONS) | set(RoleBlockSyntax.SECTIONS)
    if _marker_taken(kind) and kind not in sections and not kind.startswith("block-"):
        return kind
    letters = re.sub(r"[^A-Za-z0-9_-]+", "-", kind).strip("-_") or "kind"
    return f"block-{letters}-{hashlib.sha1(kind.encode('utf-8')).hexdigest()[:6]}"


def kinded(block: Block) -> TitledBlock:
    """A description block as APE's kinded block: marked by `marker_kind`, headed by its own kind, its body, its
    language."""
    return TitledBlock(kind=marker_kind(block.kind), title=block.kind, body=block.body, lang=block.lang)


def attention_chain(ac: str) -> AttentionChain:
    """An attention-chain string as APE's attention chain."""
    foci, held = parse_chain(ac)
    return AttentionChain(foci=foci, held=held)


@register_syntax
class PersonaBundleSyntax(PersonaTemplate):
    """A persona bundle declared as a persona syntax: its description blocks the syntax's open list of kinded blocks,
    its attention chains and the chains of reasoning that use them its chain sections — APE's attention-chain and
    chain-of-reasoning types — in the rune chain, its legend carried. Rendered, it is personacc's skill."""
    SYNTAX: ClassVar[str] = "personacc_bundle"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("intro", "blocks_head", "blocks", "acs", "cors", "legend", "modes",
                                           "extra")
    LANGUAGE: ClassVar[str] = "rune"

    intro: Piece = Field(default_factory=lambda: Text(text=BUNDLE_INTRO))
    blocks_head: Optional[Piece] = None
    blocks: List[TitledBlock] = Field(default_factory=list)
    acs: List[AttentionChain] = Field(default_factory=list)
    cors: List[ChainOfReasoning] = Field(default_factory=list)
    legend: Legend = Field(default_factory=rune_legend)

    @classmethod
    def from_bundle(cls, bundle: PersonaBundle) -> "PersonaBundleSyntax":
        return cls(blocks=[kinded(b) for b in bundle.blocks],
                   blocks_head=Text(text="# Description blocks") if bundle.blocks else None,
                   acs=[attention_chain(ac) for ac in bundle.acs], cors=[c.as_cor() for c in bundle.cors])

    def format_acs(self, acs: List[AttentionChain]) -> str:
        lines = ["# Attention chains (how to think — silent templates)", ""]
        if acs:
            lines += ["```rune", *[ac.notation() for ac in acs], "```"]
        else:
            lines.append("_(none — this persona's chains are carried by its CoR)_")
        return "\n".join(lines)

    def format_cors(self, cors: List[ChainOfReasoning]) -> str:
        # a move recovered without its cues is cued by its name (CORCC)
        return "\n\n".join(["# Chains of reasoning (spoken; you MUST perform these, in order)",
                            *[prime_text(PersonaSpec.from_cor(c)) for c in cors]])


@register_syntax
class RoleBlockSyntax(PersonaTemplate):
    """The role block a seat's `CLAUDE.md` carries, made from a bundle: its name and blurb, then its description
    blocks as kinded blocks, in the rune chain, its legend carried."""
    SYNTAX: ClassVar[str] = "personacc_role"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("header", "blocks", "legend", "modes", "extra")
    LANGUAGE: ClassVar[str] = "rune"

    header: Piece
    blocks: List[TitledBlock] = Field(default_factory=list)
    legend: Legend = Field(default_factory=rune_legend)


# ── render / package ─────────────────────────────────────────────────────────
def render_blocks(bundle: PersonaBundle) -> str:
    """The description blocks rendered as markdown sections (one `##` per block)."""
    return "\n\n".join(kinded(b).render() for b in bundle.blocks)


def role_block(bundle: PersonaBundle) -> str | None:
    """Assemble a CLAUDE.md-ready role block from the description blocks, rendered through `RoleBlockSyntax`.

    Returns None when the bundle carries no blocks (a degenerate persona whose
    identity is its CoR — `make_gba` then derives the role from the persona moves).
    """
    if not bundle.blocks:
        return None
    header = f"# {bundle.name}" + (f"\n\n{bundle.blurb}" if bundle.blurb else "")
    return RoleBlockSyntax(header=Text(text=header), blocks=[kinded(b) for b in bundle.blocks]).render()


def package(bundle: PersonaBundle, out_dir: str, *, db: str | None = None,
            description: str | None = None) -> Path:
    """Compile the persona bundle to a publishable `<name>/SKILL.md` package, its body the bundle rendered through
    `PersonaBundleSyntax`: the description blocks + the AC set + each CoR's re-injectable PRIME (from CORCC).
    Written via `chaincompiler.write_skill`. Each CoR is forged into `db` as it is packaged; if omitted a temp DB
    is used.
    """
    desc = description or (
        f"Persona (blocks + attention chains + chain-of-reasoning): {bundle.blurb}."
        if bundle.blurb else f"Persona bundle {bundle.name}."
    )

    def _build(db_path: str) -> str:
        for cor in bundle.cors:
            forge_persona(cor, db=db_path)
        return PersonaBundleSyntax.from_bundle(bundle).render()

    if db is None:
        with tempfile.TemporaryDirectory() as tmp:
            body = _build(str(Path(tmp) / "personacc.db"))
    else:
        body = _build(db)
    return write_skill(bundle.name, desc, body, out_dir=out_dir, extra={"kind": "persona-bundle"})


# ── seat — the make_gba seam ─────────────────────────────────────────────────
def seat(bundle: PersonaBundle) -> dict:
    """Return exactly the kwargs `chainaios.make_gba(domain, root, **seat(bundle))` accepts.

        {
          "atoms":      list(bundle.acs),   # the attention chains become the GBA's atoms
          "blurb":      bundle.blurb,
          "role_block": role_block(bundle), # rendered from the description blocks (or None)
          "persona":    bundle.cors[0],     # the first CoR is seated as the GBA's CoR
          "seats":      bundle.cors[1:],    # every further CoR, each seated as a branch of its own — only when
        }                                   # the bundle holds more than one

    The first CoR is the agent's own chain of reasoning, its root role. Every further CoR is seated by `make_gba`
    as a branch with its own `CLAUDE.md`, its CoR and an attention chain of its own moves, so an agent made from a
    bundle of several CoRs holds every one of them, each reached by reading into its branch.
    """
    kwargs = {
        "atoms": list(bundle.acs),
        "blurb": bundle.blurb,
        "role_block": role_block(bundle),
        "persona": bundle.cors[0],
    }
    if len(bundle.cors) > 1:
        kwargs["seats"] = list(bundle.cors[1:])
    return kwargs
