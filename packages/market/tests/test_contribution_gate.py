"""The registry's contribution gate and its promotion are the market package's (DESIGN.md §15): `ccmarket
validate-registry` reads the pull request's registry as data against the base ref's, and `ccmarket promote` is the
maintainer's door."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from click.testing import CliRunner

from ccmarket.cli import main

BASE = {"name": "cc", "parent": None, "entries": [
    {"name": "old", "kind": "skill", "repo": "x/old", "trust": "verified", "provenance": {"by": "a"}}]}


def repo(tmp: Path) -> Path:
    r = tmp / "market"
    r.mkdir()
    for cmd in (["init", "-q", "-b", "main"], ["config", "user.email", "t@t"], ["config", "user.name", "t"]):
        subprocess.run(["git", *cmd], cwd=r, check=True)
    (r / "registry.json").write_text(json.dumps(BASE))
    subprocess.run(["git", "add", "registry.json"], cwd=r, check=True)
    subprocess.run(["git", "commit", "-qm", "base"], cwd=r, check=True)
    return r


def gate(r: Path, head: dict):
    (r / "registry.json").write_text(json.dumps(head))
    return CliRunner().invoke(main, ["validate-registry", str(r / "registry.json"), "--base", "main"])


def test_an_added_unverified_entry_with_provenance_is_queued(tmp_path: Path):
    r = repo(tmp_path)
    head = dict(BASE, entries=BASE["entries"] + [{"name": "new", "kind": "aios", "repo": "y/new",
                                                  "provenance": {"by": "b"}}])
    out = gate(r, head)
    assert out.exit_code == 0 and "1 new entry(ies)" in out.output


def test_a_contribution_that_promotes_removes_or_renames_is_refused_naming_each(tmp_path: Path):
    r = repo(tmp_path)
    out = gate(r, {"name": "other", "parent": None, "entries": [
        {"name": "new", "kind": "skill", "repo": "y/new", "trust": "verified"}]})
    assert out.exit_code == 1
    for why in ("may not rename the registry", "must be `unverified`", "must carry provenance.by",
                "removes existing entry 'old'"):
        assert why in out.output, out.output
    trusted = dict(BASE, entries=[dict(BASE["entries"][0], trust="featured")])
    assert "changes trust of 'old'" in gate(r, trusted).output


def test_promote_is_the_maintainers_door(tmp_path: Path):
    r = repo(tmp_path)
    (r / "registry.json").write_text(json.dumps(dict(BASE, entries=BASE["entries"] + [
        {"name": "new", "kind": "skill", "repo": "y/new", "trust": "unverified", "provenance": {"by": "b"}}])))
    out = CliRunner().invoke(main, ["promote", str(r / "registry.json"), "new", "--by", "maint"])
    assert out.exit_code == 0 and "new → verified" in out.output
    data = json.loads((r / "registry.json").read_text())
    assert {e["name"]: e["trust"] for e in data["entries"]}["new"] == "verified"


def test_the_gate_runs_as_the_registry_module_alone_on_the_standard_library(tmp_path: Path):
    """`contribute.yml` runs the base branch's `registry.py` by its path, with no install and nothing but the standard
    library (`-I -S`: no site-packages, so neither SkillTree nor click is reachable) — a PyPI outage never fails it."""
    import sys
    import ccmarket
    script = Path(ccmarket.__file__).parent / "registry.py"
    r = repo(tmp_path)
    ok = dict(BASE, entries=BASE["entries"] + [{"name": "new", "kind": "aios", "repo": "y/new", "provenance": {"by": "b"}}])
    (r / "registry.json").write_text(json.dumps(ok))
    run = lambda: subprocess.run([sys.executable, "-I", "-S", str(script), "validate-registry", str(r / "registry.json"),
                                  "--base", "main"], capture_output=True, text=True)
    out = run()
    assert out.returncode == 0 and "1 new entry(ies)" in out.stdout, out.stderr
    (r / "registry.json").write_text(json.dumps({"name": "other", "parent": None, "entries": []}))
    out = run()
    assert out.returncode == 1 and "contribution rejected" in out.stdout
