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


def test_a_trees_node_is_read_with_the_tree_and_never_checked_as_an_aios_of_its_own(tmp_path: Path):
    """A GBA's tree has a node per chain, each carrying `.claude`; the AIOS holds them as its tree's, so the AIOS
    detector's row and its requirements belong to the GBA's own folder alone, never to a node."""
    g = make_gba("triage", tmp_path / "agents" / "triage", atoms=["scope=[Symptom] ⇒ [Scope] ⇒ |Severity|"])
    nodes = [p for p in g.root.rglob(".claude") if p.parent != g.root]
    assert nodes                                                            # the tree's nodes carry .claude
    a = Aios.load(g.root)
    assert [r["folder"] for r in a.read_kinds().get("aios", [])] == [g.root]
    assert [f for f in a.check()["findings"] if f["at"] != "."] == []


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


# ── an AIOS measured once ────────────────────────────────────────────────────
def test_an_aios_adopted_and_checked_walks_its_folder_once(tmp_path: Path, monkeypatch):
    """A viewer adopts an AIOS with nothing written and checks it: its own skills, its kinds and every name it gives
    are read from one walk of its folder, whatever reads them after."""
    import chainaios.aios as mod
    root = a_project(tmp_path)
    _nested_aios(root)
    listed, second = [], []
    real, real_folders = mod._listing, mod._folders
    monkeypatch.setattr(mod, "_listing", lambda f: listed.append(f) or real(f))
    monkeypatch.setattr(mod, "_folders", lambda r, names=False: second.append(Path(r)) or real_folders(r, names))
    a = Aios.adopt(root, write=False)
    report = a.check()
    a.skills()
    a.find_skill("run-it")
    a.find_skill("no-such-skill")
    assert str(root.resolve()) in listed and len(listed) == len(set(listed))      # each folder listed once, nested ones too
    assert any(f["kind"].startswith("no-") for f in report["findings"])      # the AIOS detector's chain check ran
    assert root.resolve() not in [f.resolve() for f in second]                # and read the walk, never walked again


def _listings(monkeypatch) -> list[str]:
    import chainaios.aios as mod
    listed, real = [], mod._listing
    monkeypatch.setattr(mod, "_listing", lambda f: listed.append(f) or real(f))
    return listed


def test_a_nested_aios_is_walked_only_when_a_name_is_looked_for_past_it(tmp_path: Path, monkeypatch):
    """What lies below a folder carrying a devdir is entered at its place in the walk's order, and only when no folder
    before it carries the name: a name found in the AIOS's own first folders costs no walk of the AIOSes inside it."""
    root = tmp_path / "outer"
    for d in (".claude/skills/entry", "inner/.claude/skills/deep", "zlast/late"):
        (root / d).mkdir(parents=True)
    for d, name in ((".claude/skills/entry", "entry"), ("inner/.claude/skills/deep", "deep"), ("zlast/late", "late")):
        (root / d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: d\n---\n")
    (root / "CLAUDE.md").write_text("# outer\n\nIts starting skillchain is `entry`.\n")
    top, below = root.resolve(), str(root.resolve() / "inner" / ".claude")
    listed = _listings(monkeypatch)
    a = Aios.adopt(root, write=False, record=False)
    a.check()
    assert below not in listed
    assert a.find_skill("late") == top / "zlast" / "late" and listed.count(below) == 1       # it lies past the nested one
    assert a.find_skill("deep") == top / "inner" / ".claude" / "skills" / "deep" and listed.count(below) == 1


def test_a_change_inside_a_nested_aios_a_name_was_found_in_is_seen_by_the_next_check(tmp_path: Path):
    root = tmp_path / "outer"
    (root / ".claude").mkdir(parents=True)
    deep = root / "inner" / ".claude" / "skills" / "entry"
    deep.mkdir(parents=True)
    (deep / "SKILL.md").write_text("---\nname: entry\ndescription: d\n---\n")
    (root / "CLAUDE.md").write_text("# outer\n\nIts starting skillchain is `entry`.\n")
    a = Aios.adopt(root, write=False, record=False)
    assert "missing-starting-skillchain" not in {f["kind"] for f in a.check()["findings"]}
    (deep / "SKILL.md").unlink()
    assert "missing-starting-skillchain" in {f["kind"] for f in a.check()["findings"]}


def test_a_skill_removed_after_the_walk_is_no_skill_and_stops_no_reader(tmp_path: Path):
    """Other programs work in the folder a viewer measures: a `SKILL.md` gone between the walk and the read is skipped."""
    root = tmp_path / "outer"
    for d in (".claude/skills/a", "inner/.claude/skills/b", "z/wanted"):
        (root / d).mkdir(parents=True)
        (root / d / "SKILL.md").write_text(f"---\nname: {'entry' if d[0] == 'z' else 'other'}\ndescription: d\n---\n")
    a = Aios.adopt(root, write=False, record=False)
    a._measure()                                                 # the walk is taken; nothing in it was read
    (root / ".claude" / "skills" / "a" / "SKILL.md").unlink()
    assert a.find_skill("entry") == root.resolve() / "z" / "wanted"
    assert [s.name for s in a.skills()] == ["entry"]


def test_a_folder_the_caller_leaves_out_is_never_entered(tmp_path: Path, monkeypatch):
    root = a_project(tmp_path)
    (root / "devspace" / "copy" / "run-too").mkdir(parents=True)
    (root / "devspace" / "copy" / "run-too" / "SKILL.md").write_text("---\nname: run-too\ndescription: d\n---\n")
    (root / "devspace" / "copy" / "pick" / "one").mkdir(parents=True)
    (root / "devspace" / "copy" / "pick" / "one" / "SKILL.md").write_text("---\nname: one\ndescription: d\n---\n")
    whole = Aios.adopt(root, write=False, record=False)
    assert whole.find_skill("run-too") and whole.options("pick")
    listed = _listings(monkeypatch)
    a = Aios.adopt(root, write=False, record=False, leave_out=["devspace"])
    a.check()
    assert a.find_skill("run-too") is None and not a.options("pick")
    left = str(root.resolve() / "devspace")
    assert str(root.resolve()) in listed and not [f for f in listed if f == left or f.startswith(left + os.sep)]
    assert "leave_out" not in a.manifest
    assert {s.name for s in a.skills()} == {s.name for s in whole.skills()} - {"run-too", "one"}
    for outside in ("..", "../x", str(root), "."):
        with pytest.raises(Refused):
            Aios.adopt(root, write=False, record=False, leave_out=[outside])


def test_a_measure_keeps_of_a_folder_only_what_its_readers_ask(tmp_path: Path):
    """Five hundred folders of forty files each cost the measure their paths and times, and none of their file names."""
    import tracemalloc
    root = tmp_path / "big"
    (root / ".claude").mkdir(parents=True)
    for i in range(500):
        d = root / "src" / f"folder-{i}"
        d.mkdir(parents=True)
        for j in range(40):
            (d / f"a-file-with-a-name-of-some-length-{j}.txt").touch()
    a = Aios.load(Aios.adopt(root, record=False).root)
    tracemalloc.start()
    try:
        a._measure()
        kept = tracemalloc.get_traced_memory()[0]
    finally:
        tracemalloc.stop()
    assert kept < 400 * 500, f"{kept} bytes for 500 folders"


def test_each_skill_file_is_read_at_most_once_for_every_name_an_aios_resolves(tmp_path: Path, monkeypatch):
    import chainaios.aios as mod
    root = a_project(tmp_path)
    a = Aios.adopt(root, write=False)
    reads: list[str] = []
    real = mod.Skill.read
    monkeypatch.setattr(mod.Skill, "read", classmethod(lambda cls, folder, **kw: reads.append(str(folder))
                                                       or real.__func__(cls, folder, **kw)))
    for name in ("no-such-skill", "run-it", "develop-it", "another-missing-one"):
        a.find_skill(name)
    assert len(reads) == len(set(reads))


def test_a_name_resolves_to_the_first_folder_in_the_walk_whatever_name_matches(tmp_path: Path):
    """The order a name resolves in is the walk's: a folder whose frontmatter names it, reached first, is found before a
    later folder named after it — the folder's names are only read before its file, never preferred to it."""
    root = tmp_path / "proj"
    for d in (".claude/rules", "a/alias", "b/entry"):
        (root / d).mkdir(parents=True)
    (root / "a" / "alias" / "SKILL.md").write_text("---\nname: entry\ndescription: the alias\n---\nbody\n")
    (root / "b" / "entry" / "SKILL.md").write_text("---\nname: other\ndescription: named by its folder\n---\nbody\n")
    assert Aios.adopt(root, write=False).find_skill("entry") == root.resolve() / "a" / "alias"


# ── another checkout below an AIOS: never read; an AIOS rooted in one reads normally (DESIGN §8) ──
def _with_checkout(root: Path, kind: str) -> Path:
    """`root/.worktrees/copy`, another checkout of a repository — `.git` a file (a worktree) or a folder (a nested
    repository) — holding a copy of the project's own skills, a skill named as the project's skillchain and a node of
    its choice point."""
    copy = root / ".worktrees" / "copy"
    for d in ("skills/only-in-copy", "skills/develop-it", "skills/approach/slow", ".claude/skills"):
        (copy / d).mkdir(parents=True, exist_ok=True)
    if kind == "worktree":
        (copy / ".git").write_text("gitdir: /elsewhere/.git/worktrees/copy\n")
    else:
        (copy / ".git").mkdir()
    (copy / "skills" / "only-in-copy" / "SKILL.md").write_text("---\nname: only-in-copy\ndescription: x\n---\n")
    (copy / "skills" / "develop-it" / "SKILL.md").write_text("---\nname: develop-it\ndescription: x\n---\n")
    (copy / "skills" / "approach" / "slow" / "SKILL.md").write_text("---\nname: slow\ndescription: x\n---\n")
    return copy


@pytest.mark.parametrize("kind", ["worktree", "repository"])
def test_another_checkout_below_an_aios_is_none_of_its_reading(tmp_path: Path, kind: str):
    root = a_project(tmp_path)
    _with_checkout(root, kind)
    a = Aios.adopt(root, write=False)
    assert "only-in-copy" not in [s.name for s in a.skills()]
    assert a.find_skill("only-in-copy") is None
    assert a.find_skill("develop-it") == root.resolve() / "skills" / "develop-it"
    assert [o["name"] for o in a.options("approach")] == ["careful", "fast"]


def test_a_skillchain_named_only_inside_another_checkout_is_reported_missing(tmp_path: Path):
    root = a_project(tmp_path)
    (root / "skills" / "develop-it" / "SKILL.md").unlink()
    (root / "skills" / "develop-it").rmdir()
    _with_checkout(root, "worktree")
    kinds = [f["kind"] for f in Aios.adopt(root, write=False).check()["findings"]]
    assert "missing-development-skillchain" in kinds


def test_a_choice_point_held_only_inside_another_checkout_is_not_found(tmp_path: Path):
    from sccc.forge import choice_node
    root = a_project(tmp_path)
    copy = _with_checkout(root, "worktree")
    (copy / "skills" / "elsewhere" / "one").mkdir(parents=True)
    (copy / "skills" / "elsewhere" / "one" / "SKILL.md").write_text("---\nname: one\ndescription: x\n---\n")
    assert choice_node("elsewhere", root) is None
    assert choice_node("elsewhere", copy)["options"] == [{"name": "one", "coord": None}]


@pytest.mark.parametrize("kind", ["worktree", "repository"])
def test_an_aios_rooted_in_a_checkout_reads_its_own_folder(tmp_path: Path, kind: str):
    root = a_project(tmp_path)
    copy = _with_checkout(root, kind)
    (copy / "CLAUDE.md").write_text("# the copy\n\nIts starting skillchain is `only-in-copy`.\n")
    a = Aios.adopt(copy, write=False)
    assert "only-in-copy" in [s.name for s in a.skills()]
    assert a.find_skill("only-in-copy") == copy.resolve() / "skills" / "only-in-copy"
    assert [o["name"] for o in a.options("approach")] == ["slow"]
    assert "missing-starting-skillchain" not in [f["kind"] for f in a.check()["findings"]]


def test_a_check_after_the_folder_changed_checks_it_as_it_is_now(tmp_path: Path):
    """An AIOS held while its folder changes is checked as the folder is when the check runs: a skillchain removed
    after the walk is reported missing, and a skill added is read."""
    root = a_project(tmp_path)
    a = Aios.adopt(root, write=False)
    assert "missing-development-skillchain" not in [f["kind"] for f in a.check()["findings"]]
    (root / "skills" / "develop-it" / "SKILL.md").unlink()
    (root / "skills" / "develop-it").rmdir()
    (root / "skills" / "late").mkdir()
    (root / "skills" / "late" / "SKILL.md").write_text("---\nname: late\ndescription: late\n---\n")
    assert "missing-development-skillchain" in [f["kind"] for f in a.check()["findings"]]
    assert "late" in [s.name for s in a.skills()] and a.find_skill("develop-it") is None


def test_a_check_after_a_manifest_changed_in_place_checks_it_as_it_is_now(tmp_path: Path):
    """An edit made in place to a manifest the walk reads changes no folder's time and no `SKILL.md`: a held AIOS whose
    starting skillchain's `chain.json` gains a choice step reports the new step's missing node at its next check, and
    one whose `chain.json` drops the step no longer reports it."""
    root = a_project(tmp_path)
    chain = root / "skills" / "run-it" / "chain.json"
    a = Aios.adopt(root, write=False)
    assert a.choices == ["approach"] and a.check()["ok"]
    before = os.stat(chain.parent).st_mtime_ns
    with chain.open("w") as f:                          # in place: the same file, so its folder's time stays
        f.write(json.dumps({"name": "run-it", "steps": [{"skill": "prepare"}, {"choice": "approach"},
                                                        {"choice": "rhythm"}]}))
    os.utime(chain.parent, ns=(before, before))
    got = a.check()
    assert "rhythm" in a.choices
    assert [f["detail"] for f in got["findings"] if f["kind"] == "missing-choice-point"] == [
        "its choice point `rhythm` is no node holding options"]
    with chain.open("w") as f:
        f.write(json.dumps({"name": "run-it", "steps": [{"skill": "prepare"}, {"choice": "approach"}]}))
    os.utime(chain.parent, ns=(before, before))
    assert "missing-choice-point" not in [f["kind"] for f in a.check()["findings"]]


def test_a_skill_folder_that_is_a_link_is_read_through_the_link(tmp_path: Path):
    """A skill folder that is a link to a folder outside the AIOS — as a project links a shared skill into its
    `.claude/skills/` — is one of the AIOS's skills, read through the link, and its skill is found by name; an edit to
    its `SKILL.md` is seen by the next check."""
    shared = tmp_path / "shared" / "linked-skill"
    shared.mkdir(parents=True)
    (shared / "SKILL.md").write_text("---\nname: linked-skill\ndescription: shared\n---\n")
    root = a_project(tmp_path)
    (root / "skills" / "linked-skill").symlink_to(shared, target_is_directory=True)
    a = Aios.adopt(root, write=False)
    assert "linked-skill" in [s.name for s in a.skills()]
    assert a.find_skill("linked-skill") is not None
    (shared / "SKILL.md").write_text("---\nname: linked-skill\n---\n")     # its description dropped, in place
    assert "skill-frontmatter" in [f["kind"] for f in a.check()["findings"]]


def test_choice_points_read_from_chain_json_still_follow_it_once_written_into_the_manifest(tmp_path: Path):
    """`adopt` writes the choice points it read from `chain.json` into `aios.json` marked `choices_from`, so a second
    adopt and a load of that manifest follow the file too: a step added after the manifest was written is reported."""
    root = a_project(tmp_path)
    Aios.adopt(root)
    assert json.loads((root / "aios.json").read_text())["choices_from"] == "chain.json"
    (root / "skills" / "run-it" / "chain.json").write_text(json.dumps(
        {"name": "run-it", "steps": [{"choice": "approach"}, {"choice": "rhythm"}]}))
    for again in (Aios.adopt(root, write=False), Aios.load(root)):
        assert again.choices == ["approach", "rhythm"]
        assert again.manifest["choices"] == ["approach", "rhythm"]     # the manifest it hands out says the same
        assert "missing-choice-point" in [f["kind"] for f in again.check()["findings"]]
    from click.testing import CliRunner
    from chainaios.cli import main
    shown = CliRunner().invoke(main, ["aios", "show", str(root)])
    assert shown.exit_code == 0, shown.output
    assert json.loads(shown.output)["choices"] == ["approach", "rhythm"]


def test_a_skill_folder_the_walk_cannot_list_is_still_found_by_its_skill(tmp_path: Path):
    """A folder `os.walk` cannot list (readable by path, not by listing: mode 0o111) holds no names in the walk's own
    listing, so its `SKILL.md` is asked of the filesystem, as 0.7.2 asked it."""
    root = a_project(tmp_path)
    hidden = root / "skills" / "unlisted"
    hidden.mkdir()
    (hidden / "SKILL.md").write_text("---\nname: unlisted\ndescription: listed by path only\n---\n")
    hidden.chmod(0o111)
    try:
        if os.access(hidden, os.R_OK):
            pytest.skip("this user can list any folder")
        assert "unlisted" in [s.name for s in Aios.adopt(root, write=False).skills()]
    finally:
        hidden.chmod(0o755)


def test_choice_points_given_or_kept_in_the_manifest_do_not_follow_chain_json(tmp_path: Path):
    """Choice points given to `adopt`, or kept in `aios.json`, are the AIOS's own and stay as given when `chain.json`
    changes; only the ones read from `chain.json` follow it."""
    root = a_project(tmp_path)
    a = Aios.adopt(root, write=False, choices=["approach"])
    (root / "skills" / "run-it" / "chain.json").write_text(json.dumps(
        {"name": "run-it", "steps": [{"choice": "approach"}, {"choice": "rhythm"}]}))
    assert a.choices == ["approach"] and "missing-choice-point" not in [f["kind"] for f in a.check()["findings"]]


def test_refresh_measures_a_changed_folder_again(tmp_path: Path):
    """Between checks an AIOS answers from the walk it took, until `refresh`."""
    root = a_project(tmp_path)
    a = Aios.adopt(root, write=False)
    assert a.find_skill("late") is None
    (root / "skills" / "late").mkdir()
    (root / "skills" / "late" / "SKILL.md").write_text("---\nname: late\ndescription: late\n---\n")
    a.refresh()
    assert a.find_skill("late") == root.resolve() / "skills" / "late"


@pytest.mark.parametrize("kind", ["worktree", "repository"])
def test_a_gba_check_reads_no_skill_in_another_checkout_or_a_folder_no_source_lives_in(tmp_path: Path, kind: str):
    """A GBA is checked as an AIOS's walk reads it: a skill inside another checkout below it, or under a folder no
    program's source lives in, is no skill of the GBA, so it is never called unlisted."""
    g = make_gba("triage", tmp_path / "agents" / "triage", atoms=["scope=[Symptom] ⇒ [Scope] ⇒ |Severity|"])
    assert Aios.load(g.root).check()["ok"]
    _with_checkout(g.root, kind)
    (g.root / "node_modules" / "pkg").mkdir(parents=True)
    (g.root / "node_modules" / "pkg" / "SKILL.md").write_text("---\nname: pkg\ndescription: x\n---\n")
    got = Aios.load(g.root).check()
    assert got["ok"] and "gba-unlisted-skills" not in [f["kind"] for f in got["findings"]]


def test_a_skill_step_held_only_inside_another_checkout_is_missing(tmp_path: Path):
    """A skill step resolves against the skills folder as an AIOS's walk reads it: a skill that lives only inside
    another checkout below the folder is missing, as a choice point there is not found."""
    import sccc
    skills = tmp_path / "skills"
    (skills / "real").mkdir(parents=True)
    (skills / "real" / "SKILL.md").write_text("---\nname: real\ndescription: real\n---\n")
    copy = skills / ".worktrees" / "copy"
    (copy / "only-in-checkout").mkdir(parents=True)
    (copy / ".git").write_text("gitdir: /elsewhere/.git/worktrees/copy\n")
    (copy / "only-in-checkout" / "SKILL.md").write_text("---\nname: only-in-checkout\ndescription: x\n---\n")
    rows, missing = sccc.resolve_steps("[skill:only-in-checkout] ⇒ [skill:real] ⇒ |Held|", skills_dir=str(skills))
    assert missing == ["skill:only-in-checkout"]
