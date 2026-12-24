"""The design names every file of the code (DESIGN.md, READ ORDER): what a reader opens in place of the code is
`DESIGN.md` and the pages of `design/`, so a file named only in a rule, a test or a backlog is not named."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
CODE = re.compile(r"\.(py|sh|js|css|html|toml|yml|lark)$|(^|/)Dockerfile$")
NOT_THE_PROGRAM = ("workspace/", "personas/", ".claude/")     # outputs, made agents, the rules


def unnamed(files: list[str], text: str) -> list[str]:
    """The files `text` does not name by a path, or an end of one, that no other of `files` shares."""
    out = []
    for f in files:
        parts = f.split("/")
        ends = ["/".join(parts[i:]) for i in range(len(parts))]
        own = [e for e in ends if sum(o == e or o.endswith("/" + e) for o in files) == 1]
        if not any(re.search(r"(?<![\w/.-])" + re.escape(e) + r"(?![\w-])", text) for e in own):
            out.append(f)
    return out


def test_every_code_file_is_named_in_the_design_or_one_of_its_pages():
    got = subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True)
    if got.returncode != 0 or not got.stdout.strip():
        pytest.skip("not a git checkout")
    files = [f for f in got.stdout.splitlines() if CODE.search(f) and not f.startswith(NOT_THE_PROGRAM)]
    pages = [REPO / "DESIGN.md", *sorted((REPO / "design").glob("*.md"))]
    text = "\n".join(p.read_text(encoding="utf-8") for p in pages)
    assert len(files) > 200 and unnamed(files, text) == []


def test_a_file_named_only_by_a_name_another_shares_is_unnamed():
    files = ["a/forge.py", "b/forge.py", "c/own.py"]
    assert unnamed(files, "`a/forge.py` and `own.py`, and a forge.py") == ["b/forge.py"]
