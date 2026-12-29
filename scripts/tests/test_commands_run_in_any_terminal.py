"""A command shown on a page that goes out runs when it is pasted into a Mac's own Terminal, an interactive zsh, where a `#` begins no
comment: what stands behind it is part of the command, and a quote in it waits for its end for ever (DESIGN.md §16)."""
from __future__ import annotations

from pathlib import Path
import re

import pytest

REPO = Path(__file__).resolve().parents[2]
PAGES = [REPO / "REFERENCE.md", REPO / "DESIGN.md", *sorted(REPO.glob("packages/*/README.md")), *sorted(REPO.glob("skills/**/*.md")), *sorted(REPO.glob("examples/*/README.md")),
         *sorted(REPO.glob("commands/*.md")), *sorted(REPO.glob("agents/*.md"))]
FENCE = re.compile(r"^ *```(\w*)\n(.*?)^ *```$", re.M | re.S)


def words_behind(text: str) -> list[str]:
    """Each line of a page's command blocks that holds words after a `#`, a heredoc's own text left out."""
    found = []
    for language, block in FENCE.findall(text.split("\n## Changelog", 1)[0]):
        if language in ("bash", "sh"):
            block = re.sub(r"<<\s*'?(\w+)'?\n.*?^\1$", "", block, flags=re.S | re.M)
            found += [line for line in block.splitlines() if re.search(r"(^|\s)#\s", line)]
    return found


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.relative_to(REPO).as_posix())
def test_no_command_has_words_behind_it(page):
    assert words_behind(page.read_text(encoding="utf-8")) == []


def test_the_look_sees_them_and_leaves_a_heredoc_and_another_language_alone():
    assert words_behind("```bash\npip install x     # the task's own\n# a line\nls\n```\n") == ["pip install x     # the task's own", "# a line"]
    assert words_behind("```bash\ncat > r.md <<'END'\n# Role\nEND\n```\n```python\nx = 1  # one\n```\n") == []


@pytest.mark.parametrize("page", sorted(p for p in REPO.glob("packages/*/README.md")), ids=lambda p: p.parent.name)
def test_a_package_is_installed_into_an_environment_made_first(page):
    block = next(b for _, b in FENCE.findall(page.read_text(encoding="utf-8")) if re.search(r"^pip install (?!-e)", b, re.M))
    assert re.match(r"python3 -m venv (\S+)\nsource \1/bin/activate\npip install ", block)
