"""CC — ChainCompiler. The top: construct a whole cognition-language for a domain.

The headline move (the bandit's first chain — "construct-chain-language"): given a
domain, mint its **AC** (how to think), its **CoR** (spoken reasoning → decision),
and an **SC** that chains them — a new domain language pre-powered with AC + CoR
by default. Every piece is a SKILL.md package; nothing here judges content.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import accc
from accc.render import when_it_comes
import corcc
import sccc
from chaincompiler.skillpack import refuse_page, slugify
from corcc.notation import PersonaSpec


@dataclass
class LanguageBundle:
    domain: str
    ac: Path           # <skills>/<domain>-attention/SKILL.md
    cor: Path          # <skills>/<persona>/SKILL.md
    sc: Path           # <out>/<domain>/SKILL.md  (chains ac + cor)
    sequence: str


def construct_language(
    domain: str,
    *,
    ac_chain: str,
    cor_persona: PersonaSpec | None = None,
    db: str,
    skills_dir: str,
    out_dir: str,
    sequence: str | None = None,
    strict: bool = True,
) -> LanguageBundle:
    """Mint a domain's AC + CoR + SC. Returns the three SKILL.md package paths.

    `cor_persona` defaults to `corcc.BANDIT` — the ChainSelector. A flavored
    persona (Einstein/Feynman) is a single constructed chain; the default is the
    selector that decides exploit (reuse a chain) vs explore (construct one)."""
    cor_persona = cor_persona or corcc.BANDIT
    ac_name = f"{domain}-attention"
    from .bandit import _forge_gated, refuse_chain
    refuse_page(Path(skills_dir) / slugify(ac_name), {"kind": "attention-chain"})            # asked before the first write
    refuse_page(Path(skills_dir) / slugify(cor_persona.name), {"kind": "chain-of-reasoning"})
    refuse_chain(Path(out_dir) / slugify(domain))
    _forge_gated(ac_name, ac_chain, db=db, strict=strict)      # vocabulary pinned, and the chain gated against it
    ac = accc.package(ac_name, ac_chain, out_dir=skills_dir, description=when_it_comes(slugify(domain), ac_chain))

    persona = corcc.forge_persona(cor_persona, db=db)
    moves = [m.name for m in cor_persona.moves]
    cor = corcc.package(persona, out_dir=skills_dir, description=f"WHEN {slugify(domain)} comes to this step: say aloud {', '.join(moves[:-1])}, to {moves[-1]}")

    seq = sequence or f"[ac:{ac.parent.name}] ⇒ [cor:{cor.parent.name}] ⇒ |{domain.capitalize()}|"
    sccc.forge(domain, [seq], db=db)
    sc = sccc.package(domain, seq, out_dir=out_dir, skills_dir=skills_dir)
    return LanguageBundle(domain=domain, ac=ac, cor=cor, sc=sc, sequence=seq)
