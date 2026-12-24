"""chainaios's persona texts on APE (DESIGN.md §6, where the persona stands; §7 · §8; §21, 0.8.0): the GBA builder's
role blocks for the bandit, a seated persona and a branch lord, the persona AIOS's `CLAUDE.md`, the HBA's role and its
select and construct seats, the COG's role and the glyph persona's body each render through a syntax chainaios
declares — naming its language and carrying its legend in a section of its own — and read back to their sections."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from prompt_engineering.languages import LANGUAGES, gate_body

from chaincompiler.syntax import declared, is_persona_text, rune_legend
from chainaios.bandit import PersonaAiosSyntax, roll_up_algebra
from chainaios.cog import CogRoleSyntax, make_cog
from chainaios.gba import (BanditRoleSyntax, GivenRoleSyntax, LordRoleSyntax, SeatedRoleSyntax, as_role, make_gba,
                           rebuild_gba, role_texts)
from chainaios.hba import HbaRoleSyntax, HbaSeatSyntax, make_hba
from chainaios.persona import GlyphPersonaSyntax, compile_persona
from corcc import Move, PersonaSpec

SEAT = PersonaSpec(name="Auditor", blurb="audit the made thing", moves=(
    Move("Read", ("I read",)), Move("Compare", ("against",)), Move("Rule", ("so the rule",))))
CHAIN = "[Frame] ⇒ [Test] ⇒ |Close|"
LEGEND = rune_legend().render()


def body(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return text.split("---\n", 2)[2].lstrip("\n") if text.startswith("---\n") else text


def test_every_syntax_chainaios_declares_names_its_language_and_carries_its_legend():
    names = {s.SYNTAX for s in declared("chainaios")}
    assert names == {"gba_bandit_role", "gba_seated_role", "gba_lord", "gba_given_role", "bandit_persona_aios",
                     "hba_role", "hba_seat", "cog_role", "glyph_persona"}
    for syntax in declared("chainaios"):
        assert syntax.LANGUAGE in LANGUAGES and "legend" in syntax.SECTIONS


def test_the_gba_role_blocks_read_back_to_their_sections(tmp_path):
    bandit = make_gba("triage", tmp_path / "bandit", atoms=[CHAIN])
    back = BanditRoleSyntax.read(bandit.claude_md.read_text(encoding="utf-8"))
    assert back["identity"].startswith("# TriageBandit") and back["legend"] == LEGEND
    seated = make_gba("audit", tmp_path / "seated", atoms=[CHAIN], persona=SEAT, seats=[
        PersonaSpec(name="Reviewer", blurb="review it", moves=(Move("Look", ()), Move("Say", ())))])
    back = SeatedRoleSyntax.read(seated.claude_md.read_text(encoding="utf-8"))
    assert back["identity"].startswith("# Auditor") and "Read → Compare → Rule" in back["gauge"]
    assert json.loads(seated.manifest.read_text())["_profile"]["persona"]["moves"] == ["Read", "Compare", "Rule"]
    lord = next(p for p in seated.root.rglob("CLAUDE.md") if p.parent != seated.root)
    back = LordRoleSyntax.read(lord.read_text(encoding="utf-8"))
    assert back["identity"].startswith("# Reviewer") and back["up"].startswith("## Up")
    assert back["legend"] == LEGEND
    before = seated.claude_md.read_bytes()
    rebuild_gba(seated.root)
    assert seated.claude_md.read_bytes() == before


def test_role_texts_are_what_every_rebuild_writes_even_with_the_sources_gone(tmp_path, monkeypatch):
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(tmp_path / "made-agents.json"))
    seated = make_gba("audit", tmp_path / "seated", atoms=[CHAIN], persona=SEAT, seats=[
        PersonaSpec(name="Reviewer", blurb="review it", moves=(Move("Look", ()), Move("Say", ())))])
    texts = role_texts(seated.root)
    assert len(texts) == 2 and "CLAUDE.md" in texts                       # the role block and the one lord
    assert all((seated.root / path).read_text(encoding="utf-8") == text for path, text in texts.items())
    rebuild_gba(seated.root)
    assert role_texts(seated.root) == texts
    shutil.rmtree(seated.root.parent / f".{seated.root.name}.src")      # read from the manifest and the tree alone
    assert role_texts(seated.root) == texts


def test_role_texts_read_the_manifest_alone_so_a_pruned_tree_gives_the_same(tmp_path, monkeypatch):
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(tmp_path / "made-agents.json"))
    agent = make_gba("audit", tmp_path / "agent", atoms=[CHAIN], seats=[
        PersonaSpec(name=name, blurb="hold a branch", moves=(Move("Look", ()), Move("Say", ())))
        for name in ("Reviewer", "Second Reviewer")]).root
    texts = role_texts(agent)
    lords = [path for path in texts if path != "CLAUDE.md"]
    assert len(lords) == 2 and all("--scope 0." in texts[path] for path in lords)
    for path in lords:                                                     # each lord's scope is its own node's address
        coord = texts[path].split("--scope ")[1].split("`")[0]
        assert list((agent / path).parent.glob(f".claude/skills/{coord}-*")), path
        shutil.rmtree((agent / path).parent / ".claude" / "skills")
    assert role_texts(agent) == texts


def test_a_role_given_as_plain_text_renders_through_the_given_role_syntax(tmp_path):
    given = make_gba("given", tmp_path / "given", atoms=[CHAIN], role_block="# Given\n\nYou are given.")
    back = GivenRoleSyntax.read(given.claude_md.read_text(encoding="utf-8"))
    assert back["role"] == "# Given\n\nYou are given." and back["legend"] == LEGEND
    rendered = as_role("# Given\n\nYou are given.")
    assert is_persona_text(rendered) and as_role(rendered) == rendered


def test_the_persona_aios_claude_md_reads_back_to_its_sections(tmp_path):
    system = roll_up_algebra("notes", [CHAIN], db=str(tmp_path / "c.db"), skills_dir=str(tmp_path / "skills"),
                             out_dir=str(tmp_path / "dist"), persona_root=str(tmp_path / "personas"))
    back = PersonaAiosSyntax.read((system.persona_dir / "CLAUDE.md").read_text(encoding="utf-8"))
    assert back["identity"].startswith("# NotesBandit — a bandit chain system for `notes`")
    assert back["loop"].startswith("## The loop") and back["legend"] == LEGEND


def test_the_hba_and_cog_texts_read_back_to_their_sections(tmp_path):
    hba = make_hba("ops", tmp_path / "hba", atoms=[CHAIN])
    assert HbaRoleSyntax.read(hba.claude_md.read_text(encoding="utf-8"))["identity"].startswith("# OpsHBA")
    for seat, opening in (("select-agent.md", "You are the **Select seat**"),
                          ("construct-agent.md", "You are the **Construct seat**")):
        text = (hba.agents_dir / seat).read_text(encoding="utf-8")
        assert text.startswith("---\nname: ")
        back = HbaSeatSyntax.read(body(hba.agents_dir / seat))
        assert back["identity"].startswith(opening) and back["legend"] == LEGEND
    cog = make_cog("essay", tmp_path / "cog", atoms=[CHAIN])
    back = CogRoleSyntax.read(cog.claude_md.read_text(encoding="utf-8"))
    assert back["identity"].startswith("# EssayCOG") and back["workflow"].startswith("Each seat is its own AIOS")


GLYPH_PERSONA = """[ROLE]: NectarKeeper
[CogID]: nectar-keeper
[Mission]: keep the nectar flowing
[VarDefs]: { [🌸]=Bloom, 🍯=Honey, 🍹=Nectar }
⚙️1) gather 🌸 → 🍯
⚙️2) refine 🍯 → 🍹
"""


def test_the_glyph_persona_body_reads_back_and_is_written_in_the_glyph_language(tmp_path):
    made = compile_persona(GLYPH_PERSONA, tmp_path)
    back = GlyphPersonaSyntax.read(body(Path(made["skill"])))
    assert back["identity"].startswith("# NectarKeeper — compiled persona")
    assert back["legend"].startswith("## Legend (the glyph vocabulary)")
    assert back["workflow"].startswith("## Workflow (⚙️ steps)")
    assert GlyphPersonaSyntax.LANGUAGE == "glyph"
    assert gate_body("🌸 → 🍯 → 🍹", "glyph") == []
    assert gate_body("🌸 → then 🍯", "glyph") != []
