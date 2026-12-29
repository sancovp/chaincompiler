"""The seven sections of the design that a stranger reads (`DESIGN.md` §17): each is there, and what it says is so."""
import re
import shlex
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from chainaios.cli import main

REPO = Path(__file__).resolve().parents[2]
DESIGN = (REPO / "DESIGN.md").read_text(encoding="utf-8")
NAMES = ("WHAT IT IS", "THE PROBLEM IT SOLVES", "FIRST USE", "ITS INTERFACE", "HOW IT WORKS", "WHAT IT NEEDS", "ITS VERSIONS")


def section(name: str) -> str:
    found = re.findall(rf"^## {name}\n(.*?)(?=^## )", DESIGN, re.M | re.S)
    assert len(found) == 1 and found[0].strip(), f"`## {name}` stands once, and says something"
    return found[0]


def blocks(name: str, kind: str) -> list[str]:
    return re.findall(rf"^```{kind}\n(.*?)^```$", section(name), re.M | re.S)


@pytest.mark.parametrize("name", NAMES)
def test_a_section_speaks_to_somebody_who_has_no_design_open(name):
    text = section(name)
    assert "§" not in text, "a stranger can open no section by its number"
    for link in re.findall(r"\]\(([^)\s]+)", text):
        assert link.startswith("https://") or (REPO / link).is_file(), link


def test_the_first_agent_is_made_and_whole_by_the_commands_as_they_stand(tmp_path):
    typed = [line for line in blocks("FIRST USE", "bash")[0].splitlines() if line.startswith("chaincompiler ")]
    assert len(typed) == 2
    for line in typed:
        run = subprocess.run([str(Path(sys.executable).parent / "chaincompiler"), *shlex.split(line)[1:]], cwd=tmp_path, capture_output=True, text=True)
        assert run.returncode == 0, run.stdout + run.stderr
    assert "closed=True" in run.stdout and {"CLAUDE.md", ".claude"} <= {p.name for p in (tmp_path / "plant-agent").iterdir()}


def test_the_python_does_what_its_remarks_say(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    said: dict = {}
    exec(blocks("ITS INTERFACE", "python")[0], said)
    assert said["problems"] == [] and said["notes"] == [] and (tmp_path / "skills" / "triage" / "SKILL.md").is_file()


def test_every_command_and_every_skill_it_names_is_there():
    in_claude, typed = section("ITS INTERFACE").split("In a Terminal")
    skills = re.findall(r"`([a-z-]+)`", in_claude)
    assert len(skills) == 9 and all((REPO / "skills" / s / "SKILL.md").is_file() for s in skills), skills
    commands = re.findall(r"`([a-z]+(?: [a-z]+)?)`", "\n".join(l for l in typed.split("In Python")[0].splitlines() if l.startswith("- ")))
    assert len(commands) == 14
    for command in commands:
        at = main
        for word in command.split():
            assert word in at.commands, command
            at = at.commands[word]


def test_its_versions_are_the_designs_own_in_their_order():
    listed = re.findall(r"^- \*\*([\d.]+)\*\* — (.+)$", section("ITS VERSIONS"), re.M)
    designed = re.findall(r"^- \*\*([\d.]+) — ", DESIGN.split("## §21 ")[1].split("## §22 ")[0], re.M)
    named = dict(re.findall(r"^\| \*\*V([\d.]+)\*\* \| (.+) — \[§21\]", (REPO / "design" / "ids.md").read_text(encoding="utf-8"), re.M))
    assert [v for v, _ in listed] == designed and dict(listed) == named


def test_the_header_image_is_a_picture_with_its_name_on_it():
    picture = ET.parse(REPO / "assets" / "banner.svg").getroot()
    assert picture.tag.endswith("svg") and "ChainCompiler" in "".join(picture.itertext())
