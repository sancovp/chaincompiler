"""Publishing: one registry, an entry upserted by name, public entries notified, the five made kinds taken."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from ccmarket import (MADE_KINDS, load_registry, log_notify, promote, publish, search_marketplace,
                      validate_registry)


def test_publish_writes_the_registry_document_and_search_reads_it(tmp_path: Path):
    reg = tmp_path / "registry.json"
    publish(reg, "debug-attn", tmp_path / "skills" / "debug-attn", kind="skill", tags=["debug"])
    publish(reg, "cc-master", tmp_path / "repo", kind="exchange", public=True)
    data = load_registry(reg)
    assert set(data) == {"name", "parent", "entries"} and validate_registry(data) == []   # the one registry, valid
    assert len(search_marketplace(reg)) == 2
    assert [r["name"] for r in search_marketplace(reg, "debug")] == ["debug-attn"]        # by tag or name
    assert [r["name"] for r in search_marketplace(reg, public_only=True)] == ["cc-master"]
    assert all(e["trust"] == "unverified" and e["provenance"]["by"] for e in data["entries"])


def test_a_republish_updates_by_name_and_keeps_the_trust_a_maintainer_gave(tmp_path: Path):
    reg = tmp_path / "registry.json"
    publish(reg, "x", tmp_path / "a", version="0.1.0")
    promote(reg, "x", to="verified", by="m")
    publish(reg, "x", tmp_path / "a", version="0.2.0")
    rows = search_marketplace(reg)
    assert len(rows) == 1 and rows[0]["version"] == "0.2.0" and rows[0]["trust"] == "verified"


def test_notify_fires_only_when_public(tmp_path: Path):
    reg, log = tmp_path / "registry.json", tmp_path / "notify.log"
    publish(reg, "private-one", tmp_path / "p", public=False, notify=log_notify(log))
    assert not log.exists()
    publish(reg, "public-one", tmp_path / "q", public=True, notify=log_notify(log))
    assert json.loads(log.read_text().splitlines()[0])["name"] == "public-one"


def test_the_registry_takes_the_five_kinds_an_instance_makes_and_refuses_another(tmp_path: Path):
    reg = tmp_path / "registry.json"
    for kind in MADE_KINDS:
        publish(reg, f"a-{kind}", tmp_path / kind, kind=kind)
    assert MADE_KINDS == ("aios", "skillchain", "cor", "ac", "syntax")
    assert validate_registry(load_registry(reg)) == [] and len(search_marketplace(reg)) == 5
    with pytest.raises(ValueError):
        publish(reg, "nope", tmp_path / "n", kind="widget")
