"""chaincompiler — the ChainCompiler BASE: the generic compiler-compiler (DESIGN.md §2).

This package imports only DOWN (APE + honeyc + rulecatcher). It is the machine the *CC are MADE FROM:
  - forge   : the generic "forge a language" core (Language / forge / gate_language / grammar / package_skill)
  - bridge  : the HoneyC compile seam + the rulecatcher grammar seam (learn / gate, re-exported from APE)
  - prime   : build_prime — the re-injectable prime block
  - skillpack : SKILL.md packaging (the glyph-persona front end, which needs GlyphSteer, is `chainaios.persona`)
  - syntax  : APE's persona template, its syntaxes and its languages, which every persona text renders through

ACCC / CORCC / SCCC build ON this base (they import CC). CC NEVER imports the *CC. The Bandit AIOS
application that orchestrates AC+CoR+SC (construct_language / GBA / HBA / COG) lives ABOVE the *CC in the
`chainaios` package — it was extracted out of here precisely so this base no longer imports the *CC.
"""
from __future__ import annotations

__version__ = "0.8.19"

from .bridge import compile_chain, gate, learn
from .prime import build_prime
from .skillpack import skill_markdown, slugify, write_skill
from .standing import after_writing, before_writing, keep_beside, not_as_left, refuse_others, refuse_taken, stands, take_away, wrote
# the generic compiler-compiler core — the machine the *CC are MADE FROM (DESIGN.md §2). Imports only APE.
from .forge import Language, forge, gate_language, grammar, package_skill, says
# re-export the APE cognition helper the *CC need, so they route through CC (not around it to APE):
from prompt_engineering import cor_skeleton

__all__ = [
    "learn", "gate", "compile_chain", "build_prime",
    "write_skill", "skill_markdown", "slugify", "stands", "refuse_taken", "refuse_others",
    "not_as_left", "before_writing", "take_away", "keep_beside", "after_writing", "wrote",
    # the forge core (ACCC/CORCC/SCCC import these DOWN from here):
    "Language", "forge", "gate_language", "grammar", "package_skill", "says", "cor_skeleton",
    "__version__",
]
