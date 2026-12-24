"""personapack tests: the library loads, bundles are valid, uses-them passes on
BODHISATTVA, entries seat + build a real GBA."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import re
import tomllib

import pytest

import personacc as pc
import personapack as pp


def test_pack_loads_ten_entries():
    assert len(pp.PACK) == 10


def test_grade_distribution():
    counts = Counter(e.activation_grade for e in pp.PACK.values())
    assert counts == {"seed": 3, "proven-in-forge": 5, "tested-with-receipt": 2}


def test_every_entry_grade_is_valid():
    for e in pp.PACK.values():
        assert e.activation_grade in pp.GRADES


@pytest.mark.parametrize("name", sorted(pp.PACK))
def test_every_bundle_is_valid(name):
    e = pp.PACK[name]
    b = e.bundle
    assert len(b.cors) >= 1                       # a persona needs ≥1 CoR
    assert pc.lint(b) == []                        # notation is well-formed
    # uses-them PASSES (no violations) in default mode for every shipped bundle.
    violations, _ = pc.uses_them(b)
    assert violations == []


def test_uses_them_passes_on_bodhisattva():
    # the headline requirement: BODHISATTVA passes the uses-them lint.
    violations, warnings = pc.uses_them(pp.bundle("bodhisattva"))
    assert violations == []                        # passes
    # (it carries warnings — its 5 atoms don't re-list all 14 CoR moves — which is honest.)


def test_seed_bundles_are_degenerate():
    for name in ("banditchain", "thinklikeeinstein", "thinklikefeynman"):
        b = pp.bundle(name)
        assert b.blocks == ()                      # empty description blocks
        v, w = pc.uses_them(b)
        assert v == [] and w == []                 # acs = own chain -> fully wired


def test_get_and_lookups():
    assert pp.get("Bodhisattva").name == "Bodhisattva"
    assert pp.by_grade("tested-with-receipt")
    assert pp.by_domain("code")                    # samaya + paramita
    with pytest.raises(KeyError):
        pp.get("nobody")


def test_entries_carry_metadata():
    for e in pp.PACK.values():
        assert e.invocation_terms                  # every entry has handles
        assert e.provenance
        # a receipt is required exactly for the tested-with-receipt grade
        if e.activation_grade == "tested-with-receipt":
            assert e.receipt


def test_seat_returns_make_gba_kwargs():
    kw = pp.seat("samayareviewer")
    assert set(kw) == {"atoms", "blurb", "role_block", "persona"}
    assert kw["persona"].name == "SamayaReviewer"


@pytest.mark.parametrize("name", sorted(pp.PACK))
def test_every_entry_is_proven_seated_as_a_closed_agent(name):
    # every entry seats into make_gba as its docstring shows — the recovered personas whose moves carry no cue
    # phrases (SamayaReviewer, ParamitaReader) among them
    assert pp.prove(name)["closed"] is True


def test_a_proof_leaves_no_row_on_the_record(tmp_path, monkeypatch):
    record = tmp_path / "record.json"
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(record))
    pp.prove("aegis")
    assert not record.exists()


def test_package_every_bundle(tmp_path: Path):
    # each bundle compiles to a SKILL.md (including the empty-cue recovered personas).
    for name in pp.PACK:
        path = pc.package(pp.bundle(name), out_dir=str(tmp_path / name))
        assert path.name == "SKILL.md" and path.exists()


def test_every_receipt_names_what_an_install_holds():
    # a receipt is followed from the installed package: a folder of its evidence, or a check it runs
    for e in pp.PACK.values():
        if e.activation_grade == "tested-with-receipt":
            assert e.evidence.is_dir() and any(e.evidence.iterdir()), f"{e.name}: {e.receipt!r}"
            for named in re.findall(r"[\w-]+\.(?:py|md)", e.receipt):
                assert (e.evidence / named).is_file(), f"{e.name}: {named} is not in {e.evidence}"
        elif e.activation_grade == "proven-in-forge":
            assert e.evidence is None and e.receipt.startswith("personapack.prove(") and callable(pp.prove)


def test_the_wheel_carries_the_evidence():
    # the build file states it as package data; what setuptools would put in the wheel is asked of setuptools
    root = Path(__file__).resolve().parent.parent
    if not (root / "pyproject.toml").is_file():
        pytest.skip("the build file is the repository's")
    held = Path(pp.__file__).parent / "evidence"
    data = tomllib.loads((root / "pyproject.toml").read_text())["tool"]["setuptools"]["package-data"]["personapack"]
    carried = {p for pattern in data for p in held.parent.glob(pattern) if p.is_file()}
    assert carried == {p for p in held.rglob("*") if p.is_file()} and len(carried) >= 8


def test_the_receipt_of_the_bodhisattva_is_a_script_that_runs(tmp_path):
    import os
    import subprocess
    import sys
    env = dict(os.environ, CHAINCOMPILER_AIOS_RECORD=str(tmp_path / "record.json"))
    r = subprocess.run([sys.executable, str(pp.get("Bodhisattva").evidence / "build_siddhi.py")], cwd=tmp_path, env=env,
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    from chainaios import check_gba
    assert check_gba(tmp_path / "siddhi-aios")["closed"] and "You are the **Bodhisattva**" in r.stdout
