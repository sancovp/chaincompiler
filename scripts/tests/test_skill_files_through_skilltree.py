"""Every reader and writer of a `SKILL.md` across the fifteen goes through SkillTree's skill type (DESIGN.md §10): no
package finds a frontmatter itself or writes a `SKILL.md` from text it built, and what the doors write and the gates
judge is what it was before the type carried it."""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCES = sorted(p for p in (ROOT / "packages").glob("*/src/**/*.py")) + [ROOT / "packages/skillchain-compiler/skillchain.py"]
HAND_PARSE = re.compile(r"""split\(\s*["']---["']|startswith\(\s*["']---|\^---|\^\\s\*(name|description|kind):""")


def _writes_a_skill_file(node: ast.AST) -> bool:
    """A call `<something "SKILL.md">.write_text(...)` / `.write_bytes(...)`: a `SKILL.md` written from built text."""
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr in ("write_text", "write_bytes")):
        return False
    return any(isinstance(n, ast.Constant) and n.value == "SKILL.md" for n in ast.walk(node.func.value))


def test_no_package_parses_or_writes_a_skill_file_itself():
    found = []
    for path in SOURCES:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        for i, line in enumerate(text.splitlines(), 1):
            if HAND_PARSE.search(line):
                found.append(f"{rel}:{i}: finds a frontmatter itself: {line.strip()}")
        for node in ast.walk(ast.parse(text)):
            if _writes_a_skill_file(node):
                found.append(f"{rel}:{node.lineno}: writes a SKILL.md from text it built")
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "safe_load"
                    and not rel.endswith(("ccmarket/metadata.py", "ccmarket/exchange.py", "dietc/load.py"))):
                found.append(f"{rel}:{node.lineno}: reads YAML itself")
    assert found == [], "\n".join(found)


def test_write_skill_writes_the_bytes_ape_renders(tmp_path: Path):
    from prompt_engineering.skillpack import skill_markdown
    from chaincompiler import write_skill
    path = write_skill("Read: Closely", "attend: with care # and more", "body\n", out_dir=tmp_path,
                       extra={"kind": "attention-chain"})
    assert path == tmp_path / "read-closely" / "SKILL.md"
    assert path.read_bytes() == skill_markdown("Read: Closely", "attend: with care # and more", "body\n",
                                               extra={"kind": "attention-chain"}).encode("utf-8")
    assert write_skill("x", "d", "b", out_dir=tmp_path, coordinate=True) == tmp_path / ".claude/skills/x/SKILL.md"


@pytest.mark.parametrize("front,loads", [
    ("name: a\ndescription: plain\n", True),
    ('name: a\ndescription: "quoted: with a colon"\n', True),
    ("name: a\ndescription: >-\n  folded\n  text\n", True),
    ("name: a\ndescription: broken: unquoted colon\n", False),           # what Claude Code's loader refuses
    ("name: a\n", False),
])
def test_the_gates_still_judge_what_the_loader_judges(tmp_path: Path, front: str, loads: bool):
    from skilltree import Skill
    from ccmarket.metadata import loader_frontmatter
    from chainaios.gba import loads as gba_loads
    folder = tmp_path / "a"
    folder.mkdir()
    (folder / "SKILL.md").write_text(f"---\n{front}---\nbody\n", encoding="utf-8")
    skill = Skill.read(folder)
    fm = loader_frontmatter(skill)
    assert (isinstance(fm, dict) and isinstance(fm.get("description"), str)) is loads
    assert gba_loads(skill) is loads


def test_a_crlf_skill_and_one_whose_closing_line_ends_the_file_load(tmp_path: Path):
    from skilltree import Skill
    from ccmarket.metadata import loader_frontmatter
    for name, data in (("crlf", b"---\r\nname: crlf\r\ndescription: d\r\n---\r\nx\r\n"),
                       ("tail", b"---\nname: tail\ndescription: d\n---")):
        (tmp_path / name).mkdir()
        (tmp_path / name / "SKILL.md").write_bytes(data)
        assert loader_frontmatter(Skill.read(tmp_path / name)) == {"name": name, "description": "d"}


def test_skillchain_reads_a_skill_through_the_type(tmp_path: Path):
    import skillchain
    d = tmp_path / "skills" / "fold"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text("---\nname: fold\ndescription: >-\n  over two\n  lines\n---\nbody\n")
    idx = skillchain.index_skills(roots=[tmp_path / "skills"])
    assert idx["fold"]["desc"] == "over two lines"
    pkg, deps = skillchain.compile_package({"name": "c", "description": "chain: of one", "steps": [{"skill": "fold"}]},
                                           idx, tmp_path / "out")
    from skilltree import Skill
    out = Skill.read(pkg)
    assert (out.name, out.description, deps) == ("c", "chain: of one", ["fold"])
