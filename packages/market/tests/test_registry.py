"""Registry tests: registry schema, the contribution gate, gated promotion."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from ccmarket import (
    load_registry,
    promote,
    publish,
    search_registry,
    validate_contribution,
    validate_registry,
)

ROOT = {"name": "m", "parent": None, "entries": [
    {"name": "owned", "kind": "skill", "repo": "github:me/x", "trust": "verified",
     "provenance": {"by": "me"}},
]}


def _add(entry):
    head = json.loads(json.dumps(ROOT))
    head["entries"].append(entry)
    return head


def test_schema_valid_and_invalid():
    assert validate_registry(ROOT) == []
    bad = {"name": "m", "parent": None, "entries": [{"name": "x", "kind": "nope", "repo": "r"}]}
    assert any("kind" in e for e in validate_registry(bad))


def test_valid_contribution_adds_unverified():
    head = _add({"name": "new", "kind": "skill", "repo": "github:a/b", "trust": "unverified",
                 "provenance": {"by": "alice"}})
    assert validate_contribution(ROOT, head) == []


def test_contribution_cannot_self_promote():
    head = _add({"name": "new", "kind": "skill", "repo": "github:a/b", "trust": "verified",
                 "provenance": {"by": "alice"}})
    assert any("unverified" in e for e in validate_contribution(ROOT, head))


def test_contribution_needs_provenance():
    head = _add({"name": "new", "kind": "skill", "repo": "github:a/b", "trust": "unverified"})
    assert any("provenance" in e for e in validate_contribution(ROOT, head))


def test_contribution_cannot_tamper_others():
    # change an existing entry's trust
    head = json.loads(json.dumps(ROOT))
    head["entries"][0]["trust"] = "unverified"
    assert any("trust" in e for e in validate_contribution(ROOT, head))
    # remove an existing entry
    head2 = {"name": "m", "parent": None, "entries": []}
    assert any("removes" in e for e in validate_contribution(ROOT, head2))
    # re-parent / rename
    head3 = json.loads(json.dumps(ROOT)); head3["parent"] = "github:evil/x"
    assert any("parent" in e for e in validate_contribution(ROOT, head3))


def test_promote_is_the_gated_step(tmp_path: Path):
    reg = tmp_path / "registry.json"
    reg.write_text(json.dumps(_add({"name": "new", "kind": "skill", "repo": "github:a/b",
                                    "trust": "unverified", "provenance": {"by": "alice"}})))
    entry = promote(reg, "new", to="verified", by="sancovp", now="2026-06-16T00:00:00")
    assert entry.trust == "verified"
    assert load_registry(reg)["entries"][-1]["provenance"]["promoted_by"] == "sancovp"


def test_search_trust_floor(tmp_path: Path):
    reg = tmp_path / "registry.json"
    reg.write_text(json.dumps(_add({"name": "new", "kind": "skill", "repo": "github:a/b",
                                    "trust": "unverified", "provenance": {"by": "alice"}})))
    assert {e["name"] for e in search_registry(reg, min_trust="verified")} == {"owned"}
    assert {e["name"] for e in search_registry(reg, min_trust="unverified")} == {"owned", "new"}


def test_a_promoted_entry_cannot_be_pointed_elsewhere_and_an_unverified_one_can_be_updated():
    for field, value in (("repo", "github:other/x"), ("manifest", "other.json"), ("version", "9.9.9")):
        head = json.loads(json.dumps(ROOT))
        head["entries"][0][field] = value
        assert any("'owned'" in e and "`verified`" in e for e in validate_contribution(ROOT, head)), field
    base = _add({"name": "new", "kind": "skill", "repo": "github:you/y", "provenance": {"by": "you"}})
    head = json.loads(json.dumps(base))
    head["entries"][1]["version"] = "0.2.0"
    assert validate_contribution(base, head) == []


def test_a_contribution_holding_a_secret_is_refused_without_repeating_it():
    # each shape is put together here, so no file of the repository holds one whole
    planted = {"a GitHub token": "gh" + "p_" + "a1B2" * 9, "an API key": "s" + "k-" + "abcd1234" * 4,
               "an AWS access key": "AK" + "IA" + "ABCD1234EFGH5678", "a Slack token": "xo" + "xb-" + "1234567890-ab",
               "an npm token": "npm" + "_" + "aB3d" * 9, "a Hugging Face token": "hf" + "_" + "aB3d" * 9,
               "a PyPI token": "py" + "pi-" + "AgEIcHlwaS5vcmc" * 3, "a private key": "-----BEGIN RSA " + "PRIVATE KEY-----",
               "a login inside an address": "https://me:" + "pass@host/x"}
    for what, secret in planted.items():
        entry = {"name": "new", "kind": "skill", "repo": "github:you/y", "provenance": {"by": "you", "note": [secret]}}
        errs = validate_contribution(ROOT, _add(entry))
        assert any(what in e and "'new'" in e for e in errs), what
        assert not any(secret in e for e in errs), what
    named = {"name": "new", "kind": "skill", "repo": "github:you/y", "provenance": {"by": "you", "aws_secret_access_key": "x1"}}
    errs = validate_contribution(ROOT, _add(named))
    assert any("aws_secret_access_key" in e for e in errs) and not any("x1" in e for e in errs)
    clean = {"name": "new", "kind": "skill", "repo": "https://github.com/you/risk-tools",
             "provenance": {"by": "you", "sha": "0123456789abcdef0123456789abcdef01234567"}}
    assert validate_contribution(ROOT, _add(clean)) == []


def test_a_contribution_changes_nothing_of_the_registry_but_its_entries():
    secret = "gh" + "p_" + "a1B2" * 9
    entry = {"name": "new", "kind": "skill", "repo": "github:you/y", "provenance": {"by": "you"}}
    errs = validate_contribution(ROOT, {**_add(entry), "note": secret})
    assert any("`note`" in e and "nothing else" in e for e in errs) and any("a GitHub token" in e for e in errs)
    assert not any(secret in e for e in errs)
    described = {**ROOT, "about": "the author's own words"}                    # what the registry already states stays
    assert validate_contribution(described, {**_add(entry), "about": "the author's own words"}) == []
    assert any("`about`" in e for e in validate_contribution(described, _add(entry)))   # and may not be taken out


def test_a_layer_gives_the_kinds_of_its_own_and_is_held_to_them():
    own = ("chapter", "volume")
    held = {"name": "m", "parent": None, "entries": [{"name": "x", "kind": "chapter", "repo": "r"}]}
    assert validate_registry(held, kinds=own) == [] and any("kind" in e for e in validate_registry(held))
    skill = {**held, "entries": [{"name": "x", "kind": "skill", "repo": "r"}]}
    assert any("chapter" in e for e in validate_registry(skill, kinds=own))
    base = {"name": "m", "parent": None, "entries": []}
    asked = {**held, "entries": [{**held["entries"][0], "provenance": {"by": "somebody"}}]}
    assert validate_contribution(base, asked, kinds=own) == [] and validate_contribution(base, asked)


@pytest.mark.parametrize("name", ["", "  ", None])
def test_a_registry_and_an_entry_need_a_name_that_says_something(tmp_path, name):
    assert any("name" in e for e in validate_registry({**ROOT, "name": name}))
    unnamed = {**ROOT, "entries": [{"name": name, "kind": "skill", "repo": "r"}]}
    assert any("`name`" in e for e in validate_registry(unnamed))
    with pytest.raises(ValueError, match="name"):
        publish(tmp_path / "r.json", name, "x")
    assert not (tmp_path / "r.json").exists()


def test_an_entry_of_a_layers_own_kind_is_published_when_the_layer_gives_it(tmp_path):
    with pytest.raises(ValueError, match="kind"):
        publish(tmp_path / "r.json", "one", "x", kind="chapter")
    assert publish(tmp_path / "r.json", "one", "x", kind="chapter", kinds=("chapter",))["kind"] == "chapter"
