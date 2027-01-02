"""Whoever has the plugin's skills alone comes to an agent made whole (DESIGN.md §16): one page makes it, by commands that run as
they stand there, and every page where a chain or a persona is made leads to that one."""
from __future__ import annotations

import os
from pathlib import Path
import re
import subprocess
import sys

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
LEADS = ("forge-attention-chain", "forge-cor", "forge-skillchain", "construct-language", "make-persona", "big-generator",
         "persona-generator", "bandit-chain-system")


def page(skill: str) -> str:
    return (REPO / f"skills/{skill}/SKILL.md").read_text(encoding="utf-8")


def shell(tmp_path: Path, text: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin", "HOME": str(tmp_path / "home"),
           "CHAINCOMPILER_AIOS_RECORD": str(tmp_path / "record.json")}
    return subprocess.run(["bash", "-euc", text], cwd=tmp_path, env=env, capture_output=True, text=True)


def test_the_pages_own_commands_make_an_agent_that_is_whole_and_can_be_given_a_part(tmp_path):
    (block,) = re.findall(r"^```bash\n(.*?)^```", page("make-agent"), re.S | re.M)
    said = shell(tmp_path, block)
    assert said.returncode == 0, said.stdout + said.stderr
    assert said.stdout.splitlines()[-1].startswith("closed=True") and "word of advice" not in said.stdout
    agent = tmp_path / "plant-nurse"
    assert "You take in a house plant" in (agent / "CLAUDE.md").read_text(encoding="utf-8")
    held = {p.parent.name for p in agent.rglob("SKILL.md")}
    assert all(any(name.endswith(chain) for name in held) for chain in ("look-it-over", "choose-a-cure"))
    again = shell(tmp_path, block)
    assert again.returncode == 1 and "stands in plant-nurse already" in again.stderr

    told = page("make-agent")
    for command in ("gba construct <folder> <a new name> '<the chain's own name>=<chain>'", "gba give <folder> <the skill's folder> --under"):
        assert command in told
    more = shell(tmp_path, "chaincompiler gba construct plant-nurse repotting 'repot-it=[LoosenTheRoots] ⇒ |SetItDeeper|'\nchaincompiler gba check plant-nurse")
    assert more.returncode == 0 and "closed=True" in more.stdout, more.stdout + more.stderr


@pytest.mark.parametrize("skill", LEADS)
def test_every_page_where_a_chain_or_a_persona_is_made_leads_to_it(skill):
    assert "`make-agent`" in page(skill)


@pytest.mark.parametrize("skill", ("forge-attention-chain", "forge-cor", "forge-skillchain"))
def test_a_skill_made_as_the_page_shows_says_when_it_is_wanted(skill, tmp_path):
    (block,) = re.findall(r"^```python\n(.*?)^```", page(skill), re.S | re.M)
    (tmp_path / "block.py").write_text(block, encoding="utf-8")
    subprocess.run([sys.executable, "block.py"], cwd=tmp_path, check=True, capture_output=True)
    out = tmp_path / ("dist" if skill == "forge-skillchain" else "skills")
    (made,) = out.glob("*/SKILL.md")
    assert yaml.safe_load(made.read_text(encoding="utf-8").split("---")[1])["description"].startswith("WHEN ")
    assert "**Say when it is wanted.**" in page(skill)


@pytest.mark.parametrize("skill", ("forge-attention-chain", "forge-cor", "forge-skillchain", "construct-language"))
def test_a_makers_page_says_when_it_is_wanted_and_its_own_commands_make_one(skill, tmp_path):
    from chainaios.si import how
    said = yaml.safe_load(page(skill).split("---")[1])["description"]
    assert said.startswith("WHEN ") and len(said) <= 1024
    (block,) = re.findall(r"^```bash\n(.*?)^```", page(skill), re.S | re.M)
    ran = shell(tmp_path, block)
    assert ran.returncode == 0 and "Nothing is written yet" in ran.stdout and "Made and checked:" in ran.stdout and "All right in" in ran.stdout, ran.stdout + ran.stderr
    first = how(re.search(r"^chaincompiler make (\w+) \S+\.txt$", block, re.M)[1])
    assert first.split("\n")[0] in page(skill), "the page and the list say one text"


def test_the_page_is_found_by_what_somebody_wants():
    said = yaml.safe_load(page("make-agent").split("---")[1])["description"]
    assert said.startswith("WHEN somebody wants an agent") and len(said) <= 1024
    for listed in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "REFERENCE.md", "DESIGN.md"):
        assert "make-agent" in (REPO / listed).read_text(encoding="utf-8"), listed
