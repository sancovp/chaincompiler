"""`chaincompiler build`: one file and one command, and an agent holds what the file tells (DESIGN.md §5 · §8)."""
from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner
import pytest

from chainaios.cli import main
from chainaios.gba import check_gba, give_skill, make_gba

KINDS = Path(__file__).resolve().parents[3] / "examples" / "kinds"


def run(*args):
    return CliRunner().invoke(main, ["build", *map(str, args)])


def agent(tmp_path: Path) -> Path:
    from chaincompiler import write_skill
    g = make_gba("bench", tmp_path / "helper", atoms=["[Listen] ⇒ |Answer|"])
    for name in ("find-the-hole", "clean-the-rim", "patch-the-tube"):
        give_skill(g, write_skill(name, f"Do {name}.", "It.", out_dir=tmp_path / "skills").parent, under="crafts")
    return g.root


def pages(root: Path) -> str:
    return "\n".join(p.read_text() for p in root.rglob("SKILL.md") if "bicycle-workshop" in p.as_posix())


def test_one_command_and_the_agent_holds_the_workshop(tmp_path):
    helper = agent(tmp_path)
    said = run(KINDS / "workshop.toml", "--out", tmp_path, "--give", helper)
    assert said.exit_code == 0 and "helper holds it now" in said.output, said.output
    assert "2. patch the tube" in pages(helper) and check_gba(helper)["closed"]
    other = tmp_path / "workshop.toml"
    other.write_text((KINDS / "workshop.toml").read_text().replace("Squeaking brake: clean the rim\n", "Squeaking brake: find the hole\n", 1))
    said = run(other, "--out", tmp_path, "--give", helper)
    assert said.exit_code == 0 and "## Squeaking brake\n1. find the hole" in pages(helper), "made again, it takes the place of the one before"
    assert "## Squeaking brake\n1. clean the rim" not in pages(helper) and check_gba(helper)["closed"]


def test_a_craft_the_agent_does_not_have_is_named_and_nothing_is_made(tmp_path):
    helper, wrong = agent(tmp_path), tmp_path / "workshop.toml"
    wrong.write_text((KINDS / "workshop.toml").read_text().replace("Squeaking brake: clean the rim\n", "Squeaking brake: dancing\n", 1))
    said = run(wrong, "--out", tmp_path / "out", "--give", helper)
    assert said.exit_code == 2 and "helper has no 'dancing'" in said.output and "clean-the-rim" in said.output
    assert not (tmp_path / "out").exists() and not pages(helper)


@pytest.mark.parametrize("name", ["find the hole", "patch-the-tube", "crafts", "bench", "bench-attention"])
def test_a_thing_named_like_what_the_agent_holds_takes_nothing_away(tmp_path, name):
    helper, clash = agent(tmp_path), tmp_path / "workshop.toml"
    clash.write_text((KINDS / "workshop.toml").read_text().replace('"bicycle-workshop"', f'"{name}"', 1))
    held = {p.relative_to(tmp_path): p.read_bytes() for at in ("helper", ".helper.src") for p in (tmp_path / at).rglob("*") if p.is_file()}
    said = run(clash, "--out", tmp_path / "out", "--give", helper)
    assert said.exit_code == 2 and repr(name.replace(" ", "-")) in said.output, said.output
    assert {p.relative_to(tmp_path): p.read_bytes() for at in ("helper", ".helper.src") for p in (tmp_path / at).rglob("*") if p.is_file()} == held
    assert not (tmp_path / "out").exists()


def test_nor_does_a_thing_of_one_kind_take_the_place_of_another_kind(tmp_path):
    helper, clash = agent(tmp_path), tmp_path / "dinner.toml"
    assert run(KINDS / "workshop.toml", "--out", tmp_path, "--give", helper).exit_code == 0
    clash.write_text((KINDS / "dinner.toml").read_text().replace('"friday-dinner"', '"bicycle-workshop"', 1))
    said = run(clash, "--out", tmp_path / "out", "--give", helper)
    assert said.exit_code == 2 and "a workshop" in said.output and "2. patch the tube" in pages(helper), said.output


def test_an_agent_somebody_changed_is_refused_before_anything_is_written(tmp_path):
    helper = agent(tmp_path)
    (helper / "CLAUDE.md").write_text((helper / "CLAUDE.md").read_text() + "\nMine.\n")
    said = run(KINDS / "workshop.toml", "--out", tmp_path / "out", "--give", helper)
    assert said.exit_code and not (tmp_path / "out").exists() and "Mine." in (helper / "CLAUDE.md").read_text()


@pytest.mark.parametrize("chain", ["[when:The bell rings] ⇒ [do:Say !`id`] ⇒ |Done|", "[when:The bell rings] ⇒ [do:Read @secret.txt] ⇒ |Done|"])
def test_no_compiler_writes_what_claude_code_would_act_on(tmp_path, chain):
    ritual = KINDS.parent / "compilers" / "ritual.toml"
    said = CliRunner().invoke(main, ["compiler", "use", str(ritual), "bell", chain, "--out", str(tmp_path / "out")])
    assert said.exit_code == 2 and not (tmp_path / "out" / "bell").exists(), said.output


def test_another_kind_by_the_same_command(tmp_path):
    said = run(KINDS / "dinner.toml", "--out", tmp_path)
    assert said.exit_code == 0 and (tmp_path / "friday-dinner" / "SKILL.md").is_file(), said.output


def test_whoever_types_make_is_told_its_name_and_nothing_is_done(tmp_path):
    said = CliRunner().invoke(main, ["make", str(KINDS / "dinner.toml"), "--out", str(tmp_path / "out")])
    assert said.exit_code == 2 and f"`make` is `build` now: chaincompiler build {KINDS / 'dinner.toml'} --out {tmp_path / 'out'}" in " ".join(said.output.split())
    assert not (tmp_path / "out").exists() and "\n  make " not in CliRunner().invoke(main, ["--help"]).output
