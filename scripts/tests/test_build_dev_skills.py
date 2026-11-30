"""The dev skills' tree is what its sources make: the check passes on the repository, and names a file edited by hand."""
import importlib.util
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
spec = importlib.util.spec_from_file_location("build_dev_skills", REPO / "scripts" / "build_dev_skills.py")
bds = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bds)


def copy(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    shutil.copytree(REPO / "cc-skills", root / "cc-skills")
    shutil.copytree(REPO / ".claude" / "skills", root / ".claude" / "skills")
    for name in bds.SHIPPED:
        shutil.copytree(REPO / "skills" / name, root / "skills" / name)
    return root


def test_the_committed_tree_is_what_its_sources_make(tmp_path):
    assert bds.check(copy(tmp_path)) == []


def test_a_node_edited_by_hand_is_named(tmp_path):
    root = copy(tmp_path)
    node = next((root / "cc-skills" / "tree").rglob("0.6-glyphsteer/SKILL.md"))
    node.write_text(node.read_text(encoding="utf-8") + "\nan edit made in the tree\n", encoding="utf-8")
    found = bds.check(root)
    assert len(found) == 1 and found[0].endswith("0.6-glyphsteer/SKILL.md differs from what its source makes")


def test_a_source_changed_without_a_rebuild_is_named(tmp_path):
    root = copy(tmp_path)
    src = root / "cc-skills" / "src" / "chaincompiler" / "SKILL.md"
    src.write_text(src.read_text(encoding="utf-8") + "\na line the tree does not carry yet\n", encoding="utf-8")
    assert any("0.1-chaincompiler/SKILL.md differs" in f for f in bds.check(root))


def test_the_entry_names_the_trees_root(tmp_path):
    root = copy(tmp_path)
    entry = (root / bds.ENTRY).read_text(encoding="utf-8")
    assert bds.ROOT_SKILL in entry and (root / bds.ROOT_SKILL).is_file()


def test_a_node_missing_from_the_tree_is_named(tmp_path):
    root = copy(tmp_path)
    next((root / "cc-skills" / "tree").rglob("0.3-metaformal-self-test/SKILL.md")).unlink()
    assert any("SKILL.md is missing from the committed tree" in f for f in bds.check(root))


def test_a_file_no_source_makes_is_named(tmp_path):
    root = copy(tmp_path)
    (root / "cc-skills" / "tree" / "stray.md").write_text("written by hand\n", encoding="utf-8")
    assert bds.check(root) == ["cc-skills/tree/stray.md is in the committed tree and no source makes it"]


def test_another_skill_beside_the_entry_is_left_alone(tmp_path):
    # a developer's own skill in `.claude/skills/` is no part of what the generator writes or checks
    root = copy(tmp_path)
    mine = root / ".claude" / "skills" / "my-own" / "SKILL.md"
    mine.parent.mkdir()
    mine.write_text("---\nname: my-own\ndescription: mine\n---\n", encoding="utf-8")
    assert bds.check(root) == []
