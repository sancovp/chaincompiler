"""chainaios — the Bandit AIOS application, ABOVE the cognition-chain stack.

This is the AIOS/orchestration tier that sits ON TOP of ACCC/CORCC/SCCC (it mints a domain's AC + CoR + SC
and rolls them up into persistent BanditChain-system AIOS dirs). It imports the *CC + the CC base; the CC
base and the *CC never import it. (DESIGN.md §2 keeps `chaincompiler` the compiler-compiler BASE — the
*CC are made FROM CC; this AIOS app is a separate top layer, extracted out of the CC package so CC no
longer imports the *CC.)

The `chaincompiler` console command lives here (entry `chainaios.cli:main`), so the CLI name is unchanged.
"""
from __future__ import annotations

__version__ = "0.8.21"

from .construct import construct_language, LanguageBundle
from .bandit import (
    domain_bandit, BanditChainSystem, roll_up_algebra, SelfView, hierarchicalize, COMPONENTS,
)
from .gba import (GBA, make_gba, construct_into, give_skill, seat_persona, search, load_gba, check_gba,
                  default_rule_blocks, rebuild_gba, keep_by_hand, role_texts)
from .tree import build_tree
from .hba import HBA, make_hba
from .cog import COG, make_cog, load_cog, PATTERNS, SEATS
from .record import list_aioses, record_aios
from .aios import Aios
from .slot import Refused, call as call_agent, seat as seat_agent
from .done import read_check, run_check, set_check

__all__ = [
    "construct_language", "LanguageBundle",
    "domain_bandit", "BanditChainSystem", "roll_up_algebra", "SelfView", "hierarchicalize", "COMPONENTS",
    "GBA", "make_gba", "construct_into", "give_skill", "seat_persona", "search", "load_gba", "check_gba",
    "default_rule_blocks", "rebuild_gba", "keep_by_hand", "role_texts", "build_tree",
    "HBA", "make_hba",
    "COG", "make_cog", "load_cog", "PATTERNS", "SEATS",
    "Aios", "list_aioses", "record_aios", "seat_agent", "call_agent", "Refused", "set_check", "read_check", "run_check",
    "__version__",
]
