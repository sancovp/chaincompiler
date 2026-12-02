"""chaincompiler.skillpack — the skill-packager of the base.

The text of a skill is rendered by APE (`prompt_engineering.skillpack`: `slugify`, `skill_markdown`, which writes every
frontmatter value so YAML reads it back unchanged); the file is written through SkillTree's skill type, the one type
every package here reads and writes a `SKILL.md` through (DESIGN.md §10). `from chaincompiler import write_skill,
slugify, skill_markdown` is the door every chain compiler, the agent tier and the self-interpreter use.
"""
from __future__ import annotations

from pathlib import Path

from prompt_engineering.skillpack import slugify, skill_markdown
from skilltree import Skill


def write_skill(name: str, description: str, body: str, *, out_dir: str | Path, extra: dict[str, str] | None = None,
                coordinate: bool = False) -> Path:
    """Write `<out_dir>/<slug>/SKILL.md` — or `<out_dir>/.claude/skills/<slug>/SKILL.md` with `coordinate`, the layout
    SkillTree addresses — from the text APE renders, through SkillTree's skill type; return its path."""
    parent = Path(out_dir) / ".claude" / "skills" if coordinate else Path(out_dir)
    return Skill.parse(skill_markdown(name, description, body, extra=extra)).write(parent / slugify(name))


__all__ = ["slugify", "skill_markdown", "write_skill"]
