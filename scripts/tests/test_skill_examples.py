"""Every Python block of every shipped skill's pages and of the README runs alone (DESIGN.md §16 · §19), but
`glyphsteer-dense`'s, which need an embedding model.

A skill's uv line says to write a block to a file and run the file, so each block is run that way — on its own, in a
folder that holds nothing else, with the `python3` running these tests — and must exit 0: a block that needs what another made has to make it. Run in
an environment whose packages are the ones a plugin install's uv line names (the wheel proof's) and in the editable one
`./install.sh` built. Run from the repository root: `python3 -m pytest scripts/tests`.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
MODEL = "glyphsteer-dense"               # its blocks measure with an embedding model, which no plugin install brings
PAGES = {p.relative_to(REPO / "skills").as_posix(): p.read_text(encoding="utf-8")
         for p in sorted((REPO / "skills").rglob("*.md")) if MODEL not in p.parts}
CASES = [(page.removesuffix("/SKILL.md"), i, b) for page, text in PAGES.items()
         for i, b in enumerate(re.findall(r"^```python\n(.*?)^```", text, re.S | re.M))]


def test_the_pages_that_show_python_are_found():
    sys.path.insert(0, str(REPO / "scripts"))
    from plugin_proof import CAPABILITIES
    assert {*CAPABILITIES, "bandit-chain-system", "glyphsteer", "bigdog/GRADE-LADDER.md"} <= {s for s, _, _ in CASES}


def readme_blocks() -> list[str]:
    """The README's own, its changelog's left out: those show releases that were."""
    text = (REPO / "README.md").read_text(encoding="utf-8").split("\n## Changelog", 1)[0]
    return re.findall(r"^```python\n(.*?)^```", text, re.S | re.M)


def test_the_readme_shows_python():
    assert len(readme_blocks()) >= 3


EVERY = CASES + [("README", i, b) for i, b in enumerate(readme_blocks())]


@pytest.mark.parametrize("skill, i, block", EVERY, ids=[f"{s}-{i}" for s, i, _ in EVERY])
def test_a_block_runs_alone_in_an_empty_folder(skill, i, block, tmp_path):
    (tmp_path / "block.py").write_text(block, encoding="utf-8")
    r = subprocess.run([sys.executable, "block.py"], cwd=tmp_path, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, f"{skill} block {i} exited {r.returncode}:\n{(r.stdout + r.stderr)[-2000:]}"
