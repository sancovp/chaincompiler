"""ChainCompiler's detectors: SkillTree finds an AIOS, a skillchain, a chain of reasoning, an attention chain and a
syntax beside a node, shows each in its table, and reports what an AIOS lacks."""
from __future__ import annotations

import json
from pathlib import Path

from skilltree import SkillTree, detectors, walkable
from skilltree.cohere import emit

from chainaios import make_gba
from chainaios.detectors import Aios, Syntax, all_detectors


def _flat(root: Path) -> None:
    for n in ("alpha", "beta"):
        d = root / ".claude" / "skills" / n
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(f"---\nname: {n}\ndescription: {n}\n---\nbody\n")


def test_the_five_are_installed_under_skilltrees_entry_point_group():
    kinds = [d.kind for d in detectors() if getattr(d, "name", "") == "chaincompiler"]
    assert kinds == ["ac", "aios", "cor", "skillchain", "syntax"]            # by entry-point name
    assert [d.kind for d in all_detectors()] == ["aios", "skillchain", "cor", "ac", "syntax"]


def test_a_plain_aios_is_found_and_told_what_it_lacks_and_a_made_agent_lacks_nothing(tmp_path: Path):
    from skilltree import add_row
    root = tmp_path / "home"
    root.mkdir()
    _flat(root)
    (root / "plain").mkdir()
    (root / "plain" / ".cave").mkdir()
    (root / "plain" / "CLAUDE.md").write_text("# a plain project\n")
    assert emit(root, root_forest=True)["ok"]
    node = SkillTree.load(root / "skilltree.json").root
    assert [(r["name"], r["devdirs"], r["what_for"]) for r in node.rows["aios"]] == [("plain", ".cave", "a plain project")]
    assert node.row_meta["aios"]["heading"] == "AIOSes"
    g = make_gba("triage", tmp_path / "agents" / "triage", atoms=["[Symptom] ⇒ [Repro] ⇒ |Localize|"])
    assert g.closed                                    # an agent made here: its own tree, so added by name
    assert add_row(g.root, into=node.name, tree_root=root, kind="aios", name="triage", devdirs=".claude")["ok"]
    found = walkable(root)
    assert not [v for v in found if v.severity == "error"]                   # what an AIOS lacks is a warning
    warns = [v.message for v in found if v.severity == "warning" and "(aios)" in v.message]
    assert len(warns) == 3 and all("'plain'" in w for w in warns)            # the made agent lacks nothing
    assert {w.split("(aios): ")[1].split(":")[0] for w in warns} == {
        "no-chain-of-reasoning", "no-attention-chain", "no-skillchain"}
    assert all("fix: `chaincompiler gba" in w for w in warns)


def test_a_chain_of_each_kind_and_a_syntax_are_found_beside_a_node(tmp_path: Path):
    root = tmp_path / "home"
    root.mkdir()
    _flat(root)
    for name, kind in (("my-ac", "attention-chain"), ("my-cor", "chain-of-reasoning")):
        (root / name).mkdir()
        (root / name / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: a {kind}\nkind: {kind}\n---\n```rune\n[A] ⇒ |B|\n```\n")
    sc = root / "my-sc"
    sc.mkdir()
    (sc / "SKILL.md").write_text("---\nname: my-sc\ndescription: a rollup\n---\ncompiled\n")
    (sc / "chain.json").write_text(json.dumps({"steps": [{"skill": "my-ac"}, {"skill": "my-cor"}]}))
    syn = root / "my-syntax"
    syn.mkdir()
    (syn / "debug.ac").write_text("[Symptom] ⇒ [Repro] ⇒ |Localize|\nnot a chain\n")
    assert emit(root, root_forest=True)["ok"]
    node = SkillTree.load(root / "skilltree.json").root
    assert {k: [r["name"] for r in v] for k, v in node.rows.items()} == {
        "ac": ["my-ac"], "cor": ["my-cor"], "skillchain": ["my-sc"], "syntax": ["my-syntax"]}
    assert node.rows["skillchain"][0]["steps"] == "2" and node.rows["syntax"][0]["chains"] == "2"
    errs = [v.message for v in walkable(root) if v.severity == "error"]
    assert len(errs) == 1 and "not-a-chain" in errs[0] and "debug.ac" in errs[0]   # the one line that is no chain


def test_an_aios_is_any_folder_that_carries_a_devdir():
    import tempfile
    t = Path(tempfile.mkdtemp())
    assert Aios().detect(t) is None
    (t / ".cave").mkdir()
    assert Aios().detect(t)["devdirs"] == ".cave"


def test_an_agent_lists_itself_and_its_chains_in_its_own_marketplace_and_keeps_a_given_trust(tmp_path: Path):
    from ccmarket import load_registry, promote, validate_registry
    from chainaios import construct_into
    g = make_gba("triage", tmp_path / "triage", atoms=["[Symptom] ⇒ [Repro] ⇒ |Localize|"])
    reg = g.root / "registry.json"
    data = load_registry(reg)
    assert validate_registry(data) == [] and data["name"] == "triage" and data["parent"] is None
    kinds = sorted(e["kind"] for e in data["entries"])
    assert kinds.count("aios") == 1 and "cor" in kinds and "ac" in kinds and "skillchain" in kinds
    assert all((g.root / e["manifest"]).exists() for e in data["entries"])        # each entry points at what it lists
    promote(reg, "triage", to="verified", by="m")
    construct_into(g, "escalate", ["[Page] ⇒ [Brief] ⇒ |Handed|"])                 # the folder is written anew
    after = load_registry(reg)
    assert next(e for e in after["entries"] if e["name"] == "triage")["trust"] == "verified"
    assert len(after["entries"]) > len(data["entries"]) and validate_registry(after) == []


def test_a_placeholder_file_in_claude_skills_is_no_skill_folder(tmp_path: Path):
    """An AIOS whose `.claude/skills/` holds only a `.gitkeep` is checked at its own folder, so the skillchain it
    holds is found."""
    root = tmp_path / "plain"
    (root / ".claude" / "skills").mkdir(parents=True)
    (root / ".claude" / "skills" / ".gitkeep").write_text("")
    sc = root / "skills" / "flow"
    sc.mkdir(parents=True)
    (sc / "SKILL.md").write_text("---\nname: flow\ndescription: flow\n---\nx\n")
    (sc / "chain.json").write_text('{"steps": [{"skill": "a"}]}')
    det = Aios()
    row = det.detect(root)
    assert "no-skillchain" not in {p.kind for p in det.check(row, root)}


def test_the_detectors_read_a_skill_through_skilltrees_type(tmp_path: Path):
    """What a row shows comes from the skill as SkillTree reads it: a quoted description with a colon, the kind its
    frontmatter states, and the chain its body carries."""
    from chainaios.detectors import AttentionChain
    ac = tmp_path / "attend"
    ac.mkdir()
    (ac / "SKILL.md").write_text('---\nname: attend\ndescription: "attend: closely"\nkind: attention-chain\n---\n'
                                 "```rune\n[A] ⇒ |B|\n```\n")
    det = AttentionChain()
    row = det.detect(ac)
    assert row["what_for"] == "attend: closely" and det.check(row, ac) == []
    (ac / "SKILL.md").write_text("---\nname: attend\ndescription: >-\n  folded over\n  two lines\n"
                                 "kind: attention-chain\n---\nno chain here\n")
    row = det.detect(ac)
    assert row["what_for"] == "folded over two lines"
    assert [p.kind for p in det.check(row, ac)] == ["no-chain"]


def test_an_aios_holds_no_chain_that_only_an_aios_inside_it_holds(tmp_path: Path):
    """The chains an AIOS is found holding are its own: a chain of reasoning in a nested AIOS is that AIOS's."""
    root = tmp_path / "outer"
    (root / ".claude").mkdir(parents=True)
    cor = root / "inner" / ".claude" / "skills" / "my-cor"
    cor.mkdir(parents=True)
    (cor / "SKILL.md").write_text("---\nname: my-cor\ndescription: a cor\nkind: chain-of-reasoning\n---\n```rune\n[A] ⇒ |B|\n```\n")
    det = Aios()
    outer = {p.kind for p in det.check({"skill_path": str(root)}, root)}
    inner = {p.kind for p in det.check({"skill_path": str(root / "inner")}, root / "inner")}
    assert "no-chain-of-reasoning" in outer
    assert "no-chain-of-reasoning" not in inner


def test_a_chain_in_build_output_is_none_the_aios_holds(tmp_path: Path):
    """The detector's walk is the AIOS's: a folder no program's source lives in (`build`, `dist`, a test cache) holds
    no chain the AIOS is found holding."""
    root = tmp_path / "outer"
    (root / ".claude").mkdir(parents=True)
    for skip in ("build", "dist", ".pytest_cache"):
        cor = root / skip / "my-cor"
        cor.mkdir(parents=True)
        (cor / "SKILL.md").write_text("---\nname: my-cor\ndescription: a cor\nkind: chain-of-reasoning\n---\n")
    assert "no-chain-of-reasoning" in {p.kind for p in Aios().check({"skill_path": str(root)}, root)}


def test_an_aios_row_is_checked_on_the_aios_folder_whatever_its_first_skill_folder_holds(tmp_path: Path):
    """`Aios.check` hands each row the folder it was found in: an AIOS row's `skill_path: "."` names that folder, never
    the first folder under its `.claude/skills/`, so an empty first skill folder hides no chain the AIOS holds."""
    from chainaios import Aios as GeneralAios
    root = tmp_path / "proj"
    (root / ".claude" / "skills" / "aaa-empty").mkdir(parents=True)
    cor = root / "skills" / "think"
    cor.mkdir(parents=True)
    (cor / "SKILL.md").write_text("---\nname: think\ndescription: a cor\nkind: chain-of-reasoning\n---\n```rune\n[A] ⇒ |B|\n```\n")
    det = Aios()
    assert "no-chain-of-reasoning" not in {p.kind for p in det.check(det.detect(root), root)}
    kinds = {f["kind"] for f in GeneralAios.adopt(root, write=False).check()["findings"]}
    assert "no-chain-of-reasoning" not in kinds


def test_a_syntax_row_is_checked_on_the_folder_it_was_found_in(tmp_path: Path):
    root = tmp_path / "lang"
    (root / ".claude" / "skills" / "aaa-empty").mkdir(parents=True)
    (root / "examples.ac").write_text("not a chain\n")
    det = Syntax()
    assert [p.kind for p in det.check(det.detect(root), root)] == ["not-a-chain"]
