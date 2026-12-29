"""ccmarket — ChainCompiler's marketplace: the exchange, the reports queue, the registry and its federation.

An exchange holds several skill trees in one repository under one master. The reports queue records a skill that was
needed and missing, or should have been used, for whoever improves a tree to read and close. The registry is the
marketplace's one list: entries pointing at what was made, each with a trust level, a contribution gate and a
maintainer's promotion; a registry can list child registries, so marketplaces federate into a tree.
"""
from __future__ import annotations

__version__ = "0.8.21"

from .exchange import Exchange, Member, load_exchange
from .exchange import build as build_exchange
from .exchange import is_valid as exchange_is_valid
from .exchange import validate as validate_exchange
from .federation import (flatten_federation, local_resolver, register_child, validate_federation,
                         walk_federation)
from .marketplace import log_notify, publish
from .marketplace import search as search_marketplace
from .registry import (KINDS, MADE_KINDS, TRUST, Entry, load_registry, new_registry, promote,
                       validate_contribution, validate_registry)
from .registry import search as search_registry
from .reports import DEFAULT_REPORTS, list_reports, mark_problem, report_missed, resolve
from .reports import summary as reports_summary

__all__ = [
    "Exchange", "Member", "load_exchange", "build_exchange", "exchange_is_valid", "validate_exchange",
    "flatten_federation", "local_resolver", "register_child", "validate_federation", "walk_federation",
    "log_notify", "publish", "search_marketplace",
    "KINDS", "MADE_KINDS", "TRUST", "Entry", "load_registry", "new_registry", "promote", "validate_contribution",
    "validate_registry", "search_registry",
    "DEFAULT_REPORTS", "list_reports", "mark_problem", "report_missed", "resolve", "reports_summary", "__version__",
]
