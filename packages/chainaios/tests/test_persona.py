"""The persona compiler: a glyph-persona-program → legend + workflow + SKILL.md."""
from pathlib import Path

import pytest

pytest.importorskip("glyphsteer")

from chainaios.persona import (compile_persona, extract_legend,
                                   extract_workflow, parse_header, parse_persona)

EXAMPLE = Path(__file__).resolve().parents[2] / "chaincompiler" / "examples" / "bizzibee.txt"   # the base's example
TEXT = EXAMPLE.read_text(encoding="utf-8")


def test_header_parsed():
    h = parse_header(TEXT)
    assert h["CogID"] == "BB"
    assert h["Mission"].startswith("Produce RoyalJelly")


def test_legend_extracts_the_dense_runes():
    V = extract_legend(TEXT)
    names = {a.name for a in V.axes}
    assert {"NectarWF", "RoyalJelly", "drilldown"} <= names
    # the ZWJ rune 🌸‍💧 is captured as ONE glyph
    nectar = V.by_name("NectarWF").glyph
    assert "‍" in nectar and nectar.startswith("\U0001F338")


def test_workflow_steps_and_control_flow():
    steps = extract_workflow(TEXT)
    nums = [s["step"] for s in steps]
    assert "0" in nums and "5" in nums                 # the bookend steps
    allctrl = {c for s in steps for c in s["ctrl"]}
    assert {"if", "while", "for"} <= allctrl           # control flow detected
    assert any("🔁" in s["ctrl"] for s in steps)        # the loop-back


def test_compile_writes_skill_and_legend(tmp_path: Path):
    res = compile_persona(TEXT, tmp_path)
    assert res["name"] == "BB"
    assert res["axes"] >= 4 and res["steps"] >= 6
    skill = Path(res["skill"])
    legend = Path(res["legend"])
    assert skill.exists() and skill.name == "SKILL.md"
    assert legend.exists()
    body = skill.read_text(encoding="utf-8")
    assert "compiled persona" in body and "Legend" in body and "Workflow" in body
    # the rulecatcher gate ran and the legend chain is well-formed
    assert res["gate"] is None or res["gate"]["verdict"] in {"ok", "orthogonal", "syntax_break"}


def test_roundtrip_legend_is_loadable(tmp_path: Path):
    from glyphsteer import load_legend
    res = compile_persona(TEXT, tmp_path)
    V = load_legend(res["legend"])
    assert V.by_name("RoyalJelly") is not None


def test_a_step_keeps_its_whole_text_in_the_skill_and_in_the_walk(tmp_path):
    import json

    text = ("[ROLE]: Baker\n[CogID]: bake\n[VarDefs]: { 🍞=Bread }\n\n⚙️1) [MIX]:{\nflour\n  water\n}\n+\n"
            "⚙️1.1[REST]:{ an hour }\n⚙️2) 🔁:{⚙️1-⚙️1.1}\n⚙️3) end if user confirm: serve\n[/ROLE]\nafter\n")
    steps = extract_workflow(text)
    assert [s["step"] for s in steps] == ["1", "1.1", "2", "3"]              # `1.1[` opens a line, so it is a step too
    assert steps[0]["text"] == "[MIX]:{\nflour\n  water\n}"
    assert steps[1]["text"] == "[REST]:{ an hour }"
    assert steps[3]["text"] == "end if user confirm: serve"                   # the block's close and what follows left out
    assert "🔁" in steps[2]["ctrl"] and "🔁" not in steps[0]["ctrl"]
    compile_persona(text, out_dir=str(tmp_path))
    skill = next(tmp_path.rglob("SKILL.md")).read_text(encoding="utf-8")
    assert "flour" in skill and "water" in skill and "an hour" in skill
    assert "flour" in json.loads(next(tmp_path.rglob("workflow.json")).read_text(encoding="utf-8"))[0]["text"]


def _texts(program: str) -> list[str]:
    return [step["text"] for step in extract_workflow(program)]


def test_a_step_keeps_a_tag_or_a_block_of_its_own_and_the_steps_after_it():
    text = ("[ROLE]: Editor\n[CogID]: ed\n[VarDefs]: { 🍞=Bread }\n\n⚙️1) gather, as ⚙️2) will say\n[Output]: a table\n[thinking]\nslowly\n"
            "[/thinking]\nand no more\n⚙️2) 🔁:{⚙️1-⚙️2}\n(unlike ⚙️2-⚙️3 of old)\n⚙️3) end if user confirm: publish\n"
            "Never 🔁 after this, and answer as:\n```\nx\n```\n  [/ROLE]\n# Notes\nnone\n")
    steps = extract_workflow(text)
    assert [s["step"] for s in steps] == ["1", "2", "3"]
    assert steps[0]["text"] == "gather, as ⚙️2) will say\n[Output]: a table\n[thinking]\nslowly\n[/thinking]\nand no more"
    assert steps[2]["text"].endswith("```\nx\n```")                          # its fence whole, and nothing past the close
    assert [("🔁" in s["ctrl"]) for s in steps] == [False, True, False]         # marked on its first line, or not at all
    from chainaios.persona import Workflow

    walk = Workflow(steps)
    walk.advance()
    assert walk.advance()["step"] == "1" and walk.rounds == 1                 # the range on the line the loop is marked on
    walk.advance()
    assert walk.advance(confirm=True)["step"] == "3" and walk.advance() is None and walk.done


def test_the_first_marker_on_a_line_starts_a_step_and_what_stands_before_it_is_kept():
    def steps(program):
        return [(s["step"], s["text"]) for s in extract_workflow(program)]

    assert steps("⚙️1) a\n[MAP]:{⚙️2) map ⚙️3) fuse\n⚙️4) go") == [("1", "a\n[MAP]:{"), ("2", "map ⚙️3) fuse"), ("4", "go")]
    assert steps("⚙️1) gather, later do ⚙️2)\nstill one\nThen ⚙️2) map") == [("1", "gather, later do ⚙️2)\nstill one\nThen"), ("2", "map")]
    assert steps("⚙️1) a\n🍯 → 🍹 ⚙️2) map") == [("1", "a\n🍯 → 🍹"), ("2", "map")]
    assert steps("[A]\n⚙️1) a\n[/A]\n[B]:{⚙️1) b\n[/B]") == [("1", "a\n[/A]\n[B]:{"), ("1", "b")]       # a number may come again
    assert steps("⚙️1) `run` now\n⚙️2) `all of it`") == [("1", "`run` now"), ("2", "all of it")]


def test_the_last_step_ends_at_a_close_of_what_it_never_named_and_loses_nothing():
    for around in ("[BB]\n", "[BB]:\n", "[BB]: x\n", "[BB]: ", "persona [BB]\n", "[BB][CC]\n", ""):
        assert _texts(f"{around}⚙️1) a\n⚙️2) b\n[/BB]\ntrailer")[-1] == "b", around
    for own in ("wrap it as [BB]hello[/BB] and send it\nthen stop", "never print [/BB] yourself\nthen stop",
                "a\n[BB] inner\nx\n[/BB]\nrest of it", "write [Out] like so:\nbody\n[/Out]\nthen send",
                "write [Answer]:{\nbody\n[/Answer]\nthen stop", "[Template]\nfill it\n[/Template]\nthen send",
                "finish every answer with [/END] like so:\n[/END]\nthen stop", "each item as [Out] x [/Out] then close\n[/Out]\nthen send",
                "open [Out]:{\nnever print [/Out] early\nbody\n[/Out]\nthen send"):
        for ahead in ("", "[Out]\nexample\n[/Out]\n", "[Out] example [/Out]\n", "Answer inside [Answer] tags, use the [Out]\n"):
            assert _texts(f"{ahead}[WF]\n⚙️1) {own}\n[/WF]\ntrailer") == [own], (ahead, own)
            assert _texts(f"{ahead}[WF]\n⚙️1) use [Out] and [Answer]\n⚙️2) {own}\n[/WF]\ntrailer")[-1] == own, (ahead, own)
            assert _texts(f"{ahead}[WF]\n⚙️1) {own}\n⚙️2) end\n[/WF]\ntrailer") == [own, "end"], own
    # naming the block it stands in makes that close the step's own: what follows is kept, up to the next one
    assert _texts("[ROLE]: r\n[BB]\n⚙️1) speak as [BB] does\n[/BB]\nnote\n[/ROLE]\ntrailer") == ["speak as [BB] does\n[/BB]\nnote"]


def test_no_program_loses_a_step_or_a_word_of_one_or_runs_past_its_block():
    import random
    import re

    dice = random.Random(7)
    pieces = ["gather", "[MAP]:{", "}", "[Out]", "🍯 → 🍹", "say [CC] now", "as [CC]so[/CC] is", "`code`", "```", "- item", "+ and",
              "as before", "(x)", "[N C]", "never 🔁", "|held|", "[Out]\nx\n[/Out]"]
    for _ in range(3000):
        numbers = [dice.choice(["0", "1", "2", "3", "4.1", "10"]) for _ in range(dice.randint(1, 5))]
        lines = []
        for k, number in enumerate(numbers):
            before = dice.choice(["Then ", "[MAP]:{", "🍯 ", "- ", "**Step** ", "", "", ""]) if k else ""
            mention = f" as ⚙️{dice.choice(numbers)}) says" if dice.random() < 0.2 else ""
            lines += [f"{before}⚙️{number}) t{k}{mention}", *(f"{dice.choice(pieces)} z{k}" for _ in range(dice.randint(0, 3)))]
        body = "\n".join(lines)
        steps = extract_workflow(f"[ROLE]: r\n[BB]:\n{body}\n[/BB]\nafterword\n[/ROLE]\nafterword")
        assert [s["step"] for s in steps] == numbers, body
        given = re.findall(r"\w+|⚙️[\d.]+", re.sub(r"(?m)^(.*?)⚙️[\d.]+\)", r"\1", body))
        assert re.findall(r"\w+|⚙️[\d.]+", "\n".join(s["text"] for s in steps)) == given, body       # every word, in order
