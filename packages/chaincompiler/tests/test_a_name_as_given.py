"""A skill's name kept as it is given, where the caller asks for it (DESIGN.md §4)."""
from __future__ import annotations

import pytest

from chaincompiler import write_skill
from skilltree import Skill


def test_a_name_is_kept_as_it_is_given(tmp_path):
    page = write_skill("update_tea_notes", "Bring it up to date.", "# How", out_dir=tmp_path, as_given=True)
    assert page == tmp_path / "update_tea_notes" / "SKILL.md" and Skill.read(page.parent).name == "update_tea_notes"
    assert write_skill("update_tea_notes", "Bring it up to date.", "# How, better", out_dir=tmp_path, as_given=True) == page
    assert "better" in page.read_text(encoding="utf-8")


def test_a_name_is_a_slug_where_nobody_asks(tmp_path):
    """As every version before wrote it: a page made under the slug is found again and written over, and none stands beside it."""
    page = write_skill("tea_notes", "Take notes.", "# How", out_dir=tmp_path)
    assert page == tmp_path / "tea-notes" / "SKILL.md" and Skill.read(page.parent).name == "tea-notes"
    write_skill("tea_notes", "Take notes.", "# How, better", out_dir=tmp_path)
    assert [p.name for p in tmp_path.iterdir()] == ["tea-notes"]


@pytest.mark.parametrize("name", ["", ".", "..", "../out", "a/b", "Tea Notes", "-tea", "tea\nname: x", "a\\b", "tée"])
def test_a_name_no_skill_can_have_is_refused_and_not_changed(tmp_path, name):
    with pytest.raises(ValueError, match="name"):
        write_skill(name, "Take notes.", "# How", out_dir=tmp_path / "in", as_given=True)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("name", ["on", "12", "null", "1_000"])
def test_a_name_yaml_would_read_otherwise_stays_a_text(tmp_path, name):
    page = write_skill(name, "Take notes.", "# How", out_dir=tmp_path, as_given=True)
    import yaml
    assert yaml.safe_load(page.read_text(encoding="utf-8").split("---")[1])["name"] == name
