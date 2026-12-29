"""The keeper, a trial piece, made whole by its own script, then used as a person and an agent would, short of asking a model."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

HERE = Path(__file__).resolve().parent
BIN = Path(sys.executable).parent


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    at = tmp_path_factory.mktemp("keeper")
    env = {"PATH": f"{BIN}:/usr/bin:/bin", "HOME": str(at / "home"), "CHAINCOMPILER_AIOS_RECORD": str(at / "record.json"),
           "CHAINCOMPILER_AGENTS_UNDER": str(at), "LANG": "en_US.UTF-8", "CLAUDE_CONFIG_DIR": str(at / "claude"),
           "PYTHONPATH": os.environ.get("PYTHONPATH", "")}

    def run(*args, cwd="house"):
        return subprocess.run([*map(str, args)], cwd=at / cwd, env=env, capture_output=True, text=True)
    said = run("bash", HERE / "make.sh", at / "house", cwd=".")
    assert said.returncode == 0, said.stdout + said.stderr
    return at / "house", run


def test_every_floor_stands_and_both_agents_are_closed(made):
    house, run = made
    for part in ("compilers/ritualcc/SKILL.md", "compilers/handingovercc/SKILL.md", "family/led.toml", "skills/first-cup/SKILL.md",
                 "skills/hold-one-meeting/SKILL.md", "keeper/gba.json", "maker/gba.json", "self/bandit-self-tree/skilltree.json",
                 "given-away/ritual-house/skilltree.json", "run-keeper", "keeper.settings.json"):
        assert (house / part).is_file(), part
    for agent in ("keeper", "maker"):
        assert run("chaincompiler", "gba", "check", agent).returncode == 0
    assert run("bash", HERE / "make.sh", house).returncode == 1, "a folder that holds something is left as it is"


def test_the_coffee_finds_its_ritual_and_a_missing_one_is_written_down(made):
    house, run = made
    found = run("chaincompiler", "gba", "search", ".", "I've poured my coffee", cwd="house/keeper").stdout.splitlines()
    assert "first-cup" in found[0] and "is poured" in found[0], "one command says which ritual it is, and what begins it"
    assert "Sit down" in (house / "keeper" / found[1].strip().removeprefix("Read ")).read_text(), "and the page to open"
    assert run("chaincompiler", "aios", "gap", ".", "rituals", "I've just come home", cwd="house/keeper").returncode == 0
    assert "I've just come home" in (house / "keeper/kb/gaps.md").read_text()


def test_the_maker_makes_what_was_missing_with_the_compiler_in_its_hands_and_the_keeper_has_it(made):
    house, run = made
    page = next(p for p in (house / "maker").rglob("SKILL.md") if p.parent.name.endswith("-ritualcc"))
    said = run("chaincompiler", "compiler", "use", page.relative_to(house / "maker"), "coming-home",
               "[when:The door closes behind you] ⇒ [do:Put the phone down] ⇒ [do:Name one thing that stays outside] ⇒ |You are home|",
               "--out", "workspace", cwd="house/maker")
    assert said.returncode == 0, said.stderr
    assert run("chaincompiler", "gba", "give", "keeper", "maker/workspace/coming-home", "--under", "rituals").returncode == 0
    assert "coming-home" in run("chaincompiler", "aios", "choose", "keeper", "rituals").stdout
    assert run("chaincompiler", "gba", "check", "keeper").returncode == 0


def test_one_more_agent_is_minted_once_a_person_accepts_and_holds_what_it_is_given(made):
    house, run = made
    mint = ("chaincompiler", "gba", "mint", "maker", "ritual-reader", "read=[ReadEachStep] ⇒ [LookForOneNobodyCanDo] ⇒ |SayWhatToMend|",
            "--persona-json", HERE / "maker.persona.json")
    assert run(*mint).returncode == 1, "minting is granted, never taken"
    asked = run("goldenreq", "--queue", "q.jsonl", "file", "mint-grant", house / "maker", "--requester", "agent:maker").stdout.strip()
    for own in ("maker", "agent:maker", "human:agent:maker"):
        assert run("goldenreq", "--queue", "q.jsonl", "accept", asked, "--by", own).returncode == 1, own
    assert run("goldenreq", "--queue", "q.jsonl", "accept", asked, "--by", "somebody").returncode == 0
    assert run(*mint).returncode == 0
    assert run("chaincompiler", "gba", "give", "ritual-reader", "compilers/ritualcc", "--under", "compilers").returncode == 0
    assert run("chaincompiler", "gba", "check", "ritual-reader").returncode == 0


def test_the_start_command_starts_the_keeper_in_its_own_folder_with_what_the_person_says(made):
    house, run = made
    stand_in = house.parent / "bin"; stand_in.mkdir()
    (stand_in / "claude").write_text('#!/bin/sh\npwd -P > "$OUT"; printf "%s\\n" "$@" >> "$OUT"\n'); (stand_in / "claude").chmod(0o755)
    for stands in ("house/desk", "house", "."):                      # wherever a person stands, it works at its desk
        said = run("env", f"OUT={house}/started", f"PATH={stand_in}:{BIN}:/usr/bin:/bin", house / "run-keeper",
                   "I've poured my coffee", cwd=stands)
        started = (house / "started").read_text().splitlines()
        assert said.returncode == 0 and Path(started[0]) == (house / "keeper").resolve() and "I've poured my coffee" in started
        assert Path(started[-1]).samefile(house / "desk"), started


def test_nothing_of_the_piece_names_a_person_or_a_machine():
    for file in HERE.rglob("*"):
        if file.is_file() and file.suffix != ".pyc" and file != Path(__file__):
            assert "/Users/" not in file.read_text(encoding="utf-8"), file
