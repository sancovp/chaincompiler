"""The general AIOS (DESIGN.md §8, THE GENERAL AIOS): made, adopted with nothing but its manifest written, loaded — a
GBA as the case that owns its folder — checked with every installed detector, its two places kept apart, and its
choice points recalled by the grades `kb/` holds."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest
from skilltree import Detector, Problem
from skilltree.detect import register, unregister

from chainaios import Aios, list_aioses, make_gba, seat_agent
from chainaios.aios import Refused
from chainaios.record import record_path


def snapshot(root: Path) -> dict[str, str]:
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for d in dirnames:
            out[str(Path(dirpath, d).relative_to(root)) + "/"] = "dir"
        for fn in filenames:
            p = Path(dirpath) / fn
            out[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def a_project(tmp: Path) -> Path:
    """A folder someone else made: a CLAUDE.md naming its two skillchains, a skill, a skillchain with a choice step,
    a node holding two options, a workspace, a placeholder in .claude/skills, and a CRLF skill."""
    root = tmp / "project"
    for d in (".claude/rules", ".claude/agents", "workspace", "skills/run-it", "skills/develop-it",
              "skills/approach/fast", "skills/approach/careful", "skills/crlf"):
        (root / d).mkdir(parents=True, exist_ok=True)
    (root / ".claude" / "skills").mkdir(parents=True)
    (root / ".claude" / "skills" / ".gitkeep").write_text("")
    (root / "CLAUDE.md").write_text("# a project\n\nIts starting skillchain is `run-it`.\n"
                                    "Its development skillchain: `develop-it` (in a worktree).\n")
    (root / "skills" / "run-it" / "SKILL.md").write_text("---\nname: run-it\ndescription: \"run it: whole\"\n---\nbody\n")
    (root / "skills" / "run-it" / "chain.json").write_text(json.dumps(
        {"name": "run-it", "steps": [{"skill": "prepare"}, {"choice": "approach"}]}))
    (root / "skills" / "develop-it" / "SKILL.md").write_text("---\nname: develop-it\ndescription: develop it\n---\n")
    for opt in ("fast", "careful"):
        (root / "skills" / "approach" / opt / "SKILL.md").write_text(f"---\nname: {opt}\ndescription: {opt}\n---\n")
    (root / "skills" / "crlf" / "SKILL.md").write_bytes(b"---\r\nname: crlf\r\ndescription: crlf\r\n---\r\nx\r\n")
    (root / "notes.txt").write_text("not a skill\n")
    return root


@pytest.fixture(autouse=True)
def own_record(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(tmp_path / "record.json"))


# ── make ──────────────────────────────────────────────────────────────────────
def test_make_writes_the_aios_and_its_manifest_and_records_it(tmp_path: Path):
    a = Aios.make(tmp_path / "new", domain="triage", main="triage-run", dev="triage-dev", choices=["approach"])
    names = {p.relative_to(a.root).as_posix() for p in a.root.rglob("*")}
    assert {"CLAUDE.md", ".claude/rules", ".claude/skills", ".claude/agents", "workspace", "workspace/CLAUDE.md",
            "kb", "aios.json"} <= names
    m = json.loads((a.root / "aios.json").read_text())
    assert (m["case"], m["main"], m["dev"], m["choices"], m["workspace"]) == ("made", "triage-run", "triage-dev",
                                                                              ["approach"], "workspace")
    claude = (a.root / "CLAUDE.md").read_text()
    assert "Its starting skillchain: `triage-run`." in claude and "development skillchain: `triage-dev`" in claude
    assert [r["root"] for r in list_aioses()] == [str(a.root)]
    again = Aios.adopt(a.root, write=False)                       # what make names, adopt reads back
    assert (again.main, again.dev) == ("triage-run", "triage-dev")


def test_make_refuses_a_folder_that_already_holds_files(tmp_path: Path):
    root = a_project(tmp_path)
    before = snapshot(root)
    with pytest.raises(Refused, match="adopt it"):
        Aios.make(root)
    assert snapshot(root) == before


# ── adopt ─────────────────────────────────────────────────────────────────────
def test_adopt_writes_only_its_manifest_and_reads_the_folder_as_it_stands(tmp_path: Path):
    root = a_project(tmp_path)
    before = snapshot(root)
    a = Aios.adopt(root)
    after = snapshot(root)
    assert set(after) - set(before) == {"aios.json"}
    assert {k: v for k, v in after.items() if k != "aios.json"} == before        # every other byte the same
    assert (a.main, a.dev, a.choices, a.manifest["workspace"]) == ("run-it", "develop-it", ["approach"], "workspace")
    assert json.loads((root / "aios.json").read_text())["wrote"] == ["aios.json"]
    assert "skillchain" in a.kinds and "aios" in a.kinds                         # its kinds, through the detectors
    assert {s.name for s in a.skills()} >= {"run-it", "develop-it", "fast", "careful", "crlf"}
    assert [r["root"] for r in list_aioses()] == [str(root)]
    assert Aios.load(root).manifest == a.manifest
    Aios.adopt(root)                                                              # a later adopt keeps to the same
    assert {k: v for k, v in snapshot(root).items() if k != "aios.json"} == before


def test_adopt_without_write_writes_nothing_and_records_nothing(tmp_path: Path):
    root = a_project(tmp_path)
    before = snapshot(root)
    a = Aios.adopt(root, write=False)
    assert snapshot(root) == before
    assert not record_path().exists()
    assert a.written is False and (a.main, a.choices) == ("run-it", ["approach"])


def test_adopt_refuses_a_gba_and_a_folder_that_carries_no_devdir(tmp_path: Path):
    g = make_gba("triage", tmp_path / "agents" / "triage", atoms=["[Symptom] ⇒ [Repro] ⇒ |Localize|"])
    with pytest.raises(Refused, match="GBA"):
        Aios.adopt(g.root)
    bare = tmp_path / "bare"
    bare.mkdir()
    (bare / "readme.md").write_text("x")
    with pytest.raises(Refused, match="no devdir"):
        Aios.adopt(bare)
    assert not (bare / "aios.json").exists()


# ── load: a GBA is the case that owns its folder ─────────────────────────────
def test_load_opens_a_gba_as_the_case_whose_two_places_are_its_folder(tmp_path: Path):
    g = make_gba("triage", tmp_path / "agents" / "triage", atoms=["[Symptom] ⇒ [Repro] ⇒ |Localize|"])
    a = Aios.load(g.root)
    assert a.case == "gba" and a.main == "triage-loop" and a.choices == ["triage"]
    assert a.place("exploit") == a.place("explore") == g.root.resolve()
    assert {o["name"] for o in a.options("triage")} >= {"triage-loop"}             # its root's children
    assert a.check()["ok"] is True
    assert not (g.root / "aios.json").exists()                                    # loading writes nothing
    with pytest.raises(FileNotFoundError, match="make it"):
        Aios.load(tmp_path)


# ── the two places ────────────────────────────────────────────────────────────
def test_exploit_runs_in_the_workspace_and_explore_only_in_the_dev_space(tmp_path: Path):
    root = a_project(tmp_path)
    a = Aios.adopt(root, write=False)
    assert a.exploit_path("out/report.md") == (root / "workspace" / "out" / "report.md").resolve()
    with pytest.raises(Refused, match="outside"):
        a.exploit_path("../elsewhere.md")
    with pytest.raises(Refused, match="names no dev space"):
        a.explore_path("skills/new/SKILL.md")
    worktree = tmp_path / "project-dev"
    worktree.mkdir()
    a = Aios.adopt(root, dev_space=str(worktree), write=False)
    assert a.explore_path("skills/new/SKILL.md") == (worktree / "skills" / "new" / "SKILL.md").resolve()
    with pytest.raises(Refused, match="outside"):
        a.explore_path("../project/skills/x/SKILL.md")                            # never back into the folder in use
    a = Aios.adopt(root, dev_space=".", write=False)
    with pytest.raises(Refused, match="never in the folder in use"):
        a.place("explore")


# ── choice points ─────────────────────────────────────────────────────────────
def test_a_choice_point_recalls_its_options_by_their_own_grades(tmp_path: Path):
    root = a_project(tmp_path)
    a = Aios.adopt(root)
    assert [o["name"] for o in a.options("approach")] == ["careful", "fast"]
    assert a.grades("approach") == {"careful": None, "fast": None}
    a.grade("approach", "fast", "✅", "worked on the small case")
    a.grade("approach", "careful", "🏆", "the large case")
    assert [o["name"] for o in a.best("approach")] == ["careful", "fast"]
    a.grade("approach", "careful", "❌", "broke the next run")
    assert [o["name"] for o in a.best("approach")] == ["fast"]                     # a ❌ is demoted out
    assert (root / "kb" / "approach" / "careful.md").read_text().splitlines()[-1] == "❌ broke the next run"
    with pytest.raises(Refused, match="holds no option"):
        a.grade("approach", "reckless", "✅")
    with pytest.raises(Refused, match="is one of"):
        a.grade("approach", "fast", "great")
    gaps = a.gap("approach", "no option handles an empty input")
    assert gaps.read_text() == "- [approach] no option handles an empty input\n"


# ── check: every installed detector, and the manifest's own ──────────────────
class _NeedsDesign(Detector):
    """A particular system's pattern, plugged in: it requires a DESIGN.md of every AIOS."""
    def __init__(self):
        super().__init__(kind="aios", name="a-system")

    def check(self, row, node_dir):
        folder = Path(node_dir)
        return [] if (folder / "DESIGN.md").is_file() else [Problem(kind="no-design", detail="no DESIGN.md")]


def test_check_runs_every_installed_detector_and_names_what_the_manifest_lacks(tmp_path: Path):
    root = a_project(tmp_path)
    a = Aios.adopt(root, main="no-such-chain", choices=["approach", "nowhere"])
    plugged = _NeedsDesign()
    register(plugged)
    try:
        r = a.check()
    finally:
        unregister(plugged)
    kinds = {(f["kind"], f["level"]) for f in r["findings"]}
    assert ("no-design", "error") in kinds and any(f["detector"] == "a-system" for f in r["findings"])
    assert ("missing-starting-skillchain", "error") in kinds
    assert ("missing-choice-point", "error") in kinds
    assert ("no-dev-space", "warning") in kinds
    assert ("no-skillchain", "warning") not in kinds                             # .gitkeep is no skill folder
    assert r["ok"] is False
    (root / "DESIGN.md").write_text("# design\n")
    good = Aios.adopt(root, main="run-it", choices=["approach"], dev_space=str(tmp_path))
    register(plugged)
    try:
        assert good.check()["ok"] is True
    finally:
        unregister(plugged)


def test_check_names_a_skill_skilltrees_gate_refuses(tmp_path: Path):
    root = a_project(tmp_path)
    (root / "skills" / "nameless").mkdir()
    (root / "skills" / "nameless" / "SKILL.md").write_text("---\ndescription: d\n---\n")
    r = Aios.adopt(root, write=False).check()
    assert any(f["kind"] == "skill-frontmatter" and f["at"] == "skills/nameless" for f in r["findings"])


# ── the record and the seat take any AIOS with a manifest ────────────────────
def test_the_record_and_the_seat_take_an_adopted_aios(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))
    place = tmp_path / "agents"
    place.mkdir()
    root = a_project(place)
    Aios.adopt(root)
    assert [r["root"] for r in list_aioses()] == [str(root)]
    report = seat_agent(root)
    assert report["ok"] and Path(report["launcher"]).is_file()
    (root / "aios.json").unlink()
    assert list_aioses() == []                                                   # no manifest, off the record


def test_an_adopted_aios_takes_its_choice_points_from_the_skillchain_sccc_compiled(tmp_path: Path):
    import sccc
    root = a_project(tmp_path)
    (root / "skills" / "run-it" / "chain.json").unlink()
    (root / "skills" / "run-it" / "SKILL.md").unlink()
    (root / "skills" / "run-it").rmdir()
    (root / "skills" / "prepare").mkdir()
    (root / "skills" / "prepare" / "SKILL.md").write_text("---\nname: prepare\ndescription: prepare\n---\n")
    sccc.package("run-it", "[skill:prepare] ⇒ [choice:approach] ⇒ |Done|", out_dir=str(root / "skills"),
                 skills_dir=str(root / "skills"))
    a = Aios.adopt(root, write=False)
    assert a.main == "run-it" and a.choices == ["approach"]
    assert [o["name"] for o in a.options("approach")] == ["careful", "fast"]


def test_a_choice_point_in_a_nested_tree_is_the_one_the_compiler_compiled(tmp_path: Path):
    """The compiler and the AIOS resolve a choice point by one rule: a node of any tree under the folder, its options
    named as the tree names them — never a materialized folder's coordinate-prefixed name."""
    import sccc
    from chainaios import build_tree
    root = tmp_path / "proj"
    (root / ".claude" / "rules").mkdir(parents=True)
    (root / "CLAUDE.md").write_text("# proj\n\nIts starting skillchain is `run-it`.\n")
    src = tmp_path / "src"
    for opt in ("fast", "careful"):
        (src / opt).mkdir(parents=True)
        (src / opt / "SKILL.md").write_text(f"---\nname: {opt}\ndescription: {opt}\n---\nbody\n")
    build_tree("approach", "the ways to run it", [("fast", src / "fast"), ("careful", src / "careful")],
               root / "skills" / "approach")
    (root / "skills" / "prepare").mkdir()
    (root / "skills" / "prepare" / "SKILL.md").write_text("---\nname: prepare\ndescription: prepare\n---\nbody\n")
    sccc.package("run-it", "[skill:prepare] ⇒ [choice:approach] ⇒ |Done|", out_dir=str(root / "skills"),
                 skills_dir=str(root / "skills"))
    compiled = json.loads((root / "skills" / "run-it" / "chain.json").read_text())["steps"][1]["options"]
    a = Aios.adopt(root, write=False)
    assert a.choices == ["approach"]
    assert [o["name"] for o in a.options("approach")] == compiled == ["fast", "careful"]
    assert not [f for f in a.check()["findings"] if f["kind"] == "missing-choice-point"]
    a.grade("approach", "fast", "✅", "the small case")
    assert (root / "kb" / "approach" / "fast.md").is_file()


def test_a_skill_step_found_only_in_a_tree_resolves(tmp_path: Path):
    """A step whose skill no package holds outside a tree resolves to the tree's node: the package wins only where
    there is one."""
    import sccc
    from chainaios import build_tree
    src = tmp_path / "src" / "prepare"
    src.mkdir(parents=True)
    (src / "SKILL.md").write_text("---\nname: prepare\ndescription: prepare\n---\nbody\n")
    build_tree("steps", "the steps", [("prepare", src)], tmp_path / "skills" / "steps")
    rows, missing = sccc.resolve_steps("[skill:prepare] ⇒ |Done|", skills_dir=str(tmp_path / "skills"))
    assert missing == []


def test_a_skillchain_whose_step_lives_only_in_a_tree_compiles(tmp_path: Path):
    """The compiler's own door resolves a step as `resolve_steps` does: a node of a tree, when no package holds it."""
    import sccc
    from chainaios import build_tree
    src = tmp_path / "src" / "prepare"
    src.mkdir(parents=True)
    (src / "SKILL.md").write_text("---\nname: prepare\ndescription: prepare\n---\nbody\n")
    build_tree("steps", "the steps", [("prepare", src)], tmp_path / "skills" / "steps")
    md = sccc.package("flow", "[skill:prepare] ⇒ |Done|", out_dir=str(tmp_path / "out"), skills_dir=str(tmp_path / "skills"))
    assert md.is_file()


# ── an AIOS reads its own folder ─────────────────────────────────────────────
def _nested_aios(root: Path) -> Path:
    """An AIOS inside another: a folder carrying `.claude`, holding a skill SkillTree's gate refuses."""
    inner = root / "tools" / "helper"
    (inner / ".claude" / "skills" / "nameless").mkdir(parents=True)
    (inner / ".claude" / "skills" / "nameless" / "SKILL.md").write_text("---\ndescription: d\n---\n")
    (inner / "CLAUDE.md").write_text("# a helper\n")
    return inner


def test_an_aios_reads_its_own_folder_and_a_nested_aios_is_read_on_its_own(tmp_path: Path):
    root = a_project(tmp_path)
    inner = _nested_aios(root)
    outer = Aios.adopt(root, write=False)
    r = outer.check()
    assert not [f for f in r["findings"] if f["at"].startswith("tools/helper")]     # the inner AIOS's are its own
    assert [str(x["folder"]) for x in outer.kinds["aios"]] == [str(root)]
    assert not [s for s in outer.skills() if "tools/helper" in str(s.folder)]
    own = Aios.adopt(inner, write=False).check()
    assert any(f["kind"] == "skill-frontmatter" and f["at"].endswith("nameless") for f in own["findings"])


def test_a_tree_the_aios_holds_is_read_with_it(tmp_path: Path):
    from chainaios import build_tree
    root = tmp_path / "proj"
    (root / ".claude" / "rules").mkdir(parents=True)
    src = tmp_path / "src"
    for opt in ("fast", "careful"):
        (src / opt).mkdir(parents=True)
        (src / opt / "SKILL.md").write_text(f"---\nname: {opt}\ndescription: {opt}\n---\nbody\n")
    build_tree("approach", "the ways", [("fast", src / "fast"), ("careful", src / "careful")], root / "skills" / "approach")
    assert any((p / ".claude").is_dir() for p in (root / "skills" / "approach").rglob("*") if p.is_dir())  # nodes carry .claude
    names = {s.name for s in Aios.adopt(root, write=False).skills()}
    assert {"0-approach", "0.1-fast", "0.2-careful"} <= names               # every node of the tree, read with it


def test_every_finding_carries_its_why(tmp_path: Path):
    root = a_project(tmp_path)
    (root / "skills" / "nameless").mkdir()
    (root / "skills" / "nameless" / "SKILL.md").write_text("---\ndescription: d\n---\n")
    findings = Aios.adopt(root, write=False).check()["findings"]
    assert findings and all("why" in f for f in findings)
    assert all(f["why"] for f in findings if f["detector"] == "chainaios.aios")


def test_a_name_the_aios_gives_resolves_under_a_folder_carrying_a_devdir(tmp_path: Path):
    """A starting skillchain in `skills/`, which carries an empty `.claude/` (the scaffold every folder carries), is the
    AIOS's own name: it resolves and the AIOS checks clean, though `skills/` is an AIOS whose skills are its own."""
    root = tmp_path / "plugin"
    for d in (".claude/rules", "skills/.claude/skills", "skills/entry"):
        (root / d).mkdir(parents=True)
    (root / "CLAUDE.md").write_text("# a plugin\n\nIts starting skillchain is `entry`.\n")
    (root / "skills" / "entry" / "SKILL.md").write_text("---\nname: entry\ndescription: the entry\n---\nbody\n")
    a = Aios.adopt(root, write=False)
    assert a.main == "entry" and a.find_skill("entry") == root / "skills" / "entry"
    r = a.check()
    assert "missing-starting-skillchain" not in {f["kind"] for f in r["findings"]}
    assert not a.skills()                                                   # held by the AIOS `skills/` is, not this one


def test_a_choice_point_the_aios_names_resolves_in_an_aios_inside_it(tmp_path: Path):
    root = tmp_path / "outer"
    (root / ".claude").mkdir(parents=True)
    for opt in ("fast", "slow"):
        (root / "inner" / "pick" / opt).mkdir(parents=True)
        (root / "inner" / "pick" / opt / "SKILL.md").write_text(f"---\nname: {opt}\ndescription: {opt}\n---\n")
    (root / "inner" / ".claude").mkdir()
    a = Aios.adopt(root, choices=["pick"], write=False)
    assert sorted(o["name"] for o in a.options("pick")) == ["fast", "slow"]
    assert "missing-choice-point" not in {f["kind"] for f in a.check()["findings"]}
    assert not a.skills()


def test_an_aios_whose_own_root_is_a_tree_reads_every_node_of_it(tmp_path: Path):
    root = tmp_path / "tree-root"
    (root / ".claude").mkdir(parents=True)
    (root / "skilltree.json").write_text("{}")
    (root / "node" / ".claude" / "skills" / "leaf").mkdir(parents=True)
    (root / "node" / ".claude" / "skills" / "leaf" / "SKILL.md").write_text("---\nname: leaf\ndescription: d\n---\n")
    assert [s.name for s in Aios.adopt(root, write=False).skills()] == ["leaf"]


def test_aios_check_prints_each_findings_why(tmp_path: Path):
    from click.testing import CliRunner
    from chainaios.cli import main as cli
    root = a_project(tmp_path)
    (root / "skills" / "nameless").mkdir()
    (root / "skills" / "nameless" / "SKILL.md").write_text("---\ndescription: d\n---\n")
    Aios.adopt(root)
    out = CliRunner().invoke(cli, ["aios", "check", str(root)]).output
    assert "skill-frontmatter" in out and " — why: " in out


def test_a_starting_skillchain_held_only_by_an_aios_made_inside_is_reported_missing(tmp_path: Path):
    """A skillchain name resolves through every folder carrying a devdir but stops at an AIOS made inside the folder
    (its own `aios.json`), which is checked on its own — so `check` names it missing; a choice point, found by the
    compiler's rule, stops at none."""
    root = tmp_path / "outer"
    (root / ".claude").mkdir(parents=True)
    (root / "CLAUDE.md").write_text("# outer\n\nIts starting skillchain is `entry`.\n")
    inner = root / "inner"
    Aios.make(inner, domain="inner", record=False)
    (inner / "entry").mkdir()
    (inner / "entry" / "SKILL.md").write_text("---\nname: entry\ndescription: d\n---\n")
    a = Aios.adopt(root, write=False)
    assert a.find_skill("entry") is None
    assert "missing-starting-skillchain" in {f["kind"] for f in a.check()["findings"]}


def test_the_walk_keeps_a_trees_nodes_from_a_relative_root(tmp_path: Path, monkeypatch):
    from chainaios.aios import _folders
    root = tmp_path / "tree-root"
    (root / "node" / "child" / ".claude" / "skills" / "leaf").mkdir(parents=True)
    (root / "node" / ".claude").mkdir()
    (root / "skilltree.json").write_text("{}")
    monkeypatch.chdir(root)
    assert Path("node/child/.claude/skills/leaf") in {Path(f) for f in _folders(Path("."))}


def test_a_choice_point_in_build_output_is_no_option(tmp_path: Path):
    """No walk of an AIOS reads a folder no program's source lives in: a stale `build/pick/` holds no option of the
    choice point `pick`, and `check` names it missing."""
    root = tmp_path / "outer"
    (root / ".claude").mkdir(parents=True)
    for skip in ("build", "dist", "node_modules"):
        for opt in ("fast", "slow"):
            (root / skip / "pick" / opt).mkdir(parents=True)
            (root / skip / "pick" / opt / "SKILL.md").write_text(f"---\nname: {opt}\ndescription: {opt}\n---\n")
    a = Aios.adopt(root, choices=["pick"], write=False)
    assert a.options("pick") == []
    assert "missing-choice-point" in {f["kind"] for f in a.check()["findings"]}
