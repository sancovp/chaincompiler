"""Whoever writes a chain by a page of ours reads there how one is written, and copies an example that moves an agent
(DESIGN.md §5, HOW A TERM IS WRITTEN): each term an act, beginning with its verb, never the name of a topic."""
from __future__ import annotations

import re
from pathlib import Path

import pytest
from accc import HOW_TO_WRITE
from accc.acts import WRONG, reads_as

REPO = Path(__file__).resolve().parents[2]
WHERE_ONE_IS_WRITTEN = ("forge-attention-chain", "forge-cor", "forge-skillchain", "construct-language", "make-persona", "big-generator",
                        "persona-generator", "bandit-chain-system", "make-agent")
COPIED = [*(f"skills/{s}/SKILL.md" for s in WHERE_ONE_IS_WRITTEN), "REFERENCE.md", "DESIGN.md",
          *(f"packages/{p}/README.md" for p in ("accc", "chaincompiler", "chainaios", "sccc", "corcc", "personacc")),
          "packages/accc/src/accc/notation.py", "packages/accc/examples/debug.ac", "packages/accc/examples/generic.ac",
          "examples/compilers/accc.toml", "examples/compilers/review.toml", "examples/keeper/make.sh", "examples/keeper/README.md",
          "examples/keeper/parts.json", "examples/nutrition/build.py", "packages/chainaios/src/chainaios/cli.py",
          "packages/chainaios/src/chainaios/cog.py"]
SYNTAX = {"Focus", "Held", "Label", "Converge", "A", "B", "C", "D", "P", "Q", "R", "X", "Y"}       # letters and names that stand for a term
CHAIN = re.compile(r"(?:\[\w+\]\s*⇒\s*)+\\?\|\w+\\?\|")


@pytest.mark.parametrize("skill", WHERE_ONE_IS_WRITTEN)
def test_the_page_says_how_a_chain_is_written(skill):
    assert HOW_TO_WRITE in (REPO / f"skills/{skill}/SKILL.md").read_text(encoding="utf-8")


def topics(text: str) -> list[str]:
    """Each chain of a text one of whose foci is a bare name, and each focus of a call written as a list of them or as a move."""
    text = text.split("\n## Changelog", 1)[0].replace(WRONG, "")
    chains = [c for c in CHAIN.findall(text)
              if any(reads_as(f) in ("topic", "either") for f in re.findall(r"\[(\w+)\]", c) if f not in SYNTAX)]
    listed = [f for call in re.findall(r"'foci': \[([^\]]*)\]", text) for f in re.findall(r"'(\w+)'", call)]
    return chains + [f for f in [*listed, *re.findall(r"Move\('(\w+)'", text)] if reads_as(f) in ("topic", "either")]


@pytest.mark.parametrize("page", COPIED)
def test_no_example_that_is_copied_names_a_topic(page):
    assert topics((REPO / page).read_text(encoding="utf-8")) == []


def test_the_look_sees_the_examples_that_were():
    for was in ("lang = accc.forge('debug', ['[Symptom] ⇒ [Repro] ⇒ |Localize|'], db='cc.db')", "{'foci': ['Symptom','Repro'], 'held': 'x'}",
                "moves=(Move('Symptom', ()), Move('Repro', ()))", r"-a \"listen=[Said] ⇒ [Begun] ⇒ \|Ritual\|\""):
        assert topics(was), was
