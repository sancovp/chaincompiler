"""The site's data and the example that stands outside the packages (DESIGN.md §17 · §19): the workbench's pantheon is the
archetype compiler's, the blog's file is what its script writes, each post with a day of its own, and the wisdom world
runs to the end of its own check; and the home page says what is this project's and what was measured."""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _run(*argv, cwd=REPO):
    return subprocess.run([sys.executable, *map(str, argv)], cwd=cwd, capture_output=True, text=True, timeout=120)


def test_the_workbench_shows_the_archetype_compilers_own_pantheon(tmp_path):
    r = _run("scripts/build_pantheon.py", "--check")
    assert r.returncode == 0, r.stdout + r.stderr
    page = (REPO / "site" / "index.html").read_text(encoding="utf-8")
    assert page.index("pantheon.js") < page.index("workbench.js")             # defined before the script that reads it
    assert "const PANTHEON" not in (REPO / "site" / "workbench.js").read_text(encoding="utf-8")
    (tmp_path / "scripts").mkdir()                                              # an edit by hand is refused
    (tmp_path / "site").mkdir()
    shutil.copy2(REPO / "scripts" / "build_pantheon.py", tmp_path / "scripts")
    made = (REPO / "site" / "pantheon.js").read_text(encoding="utf-8")
    (tmp_path / "site" / "pantheon.js").write_text(made.replace("King", "Queen"), encoding="utf-8")
    assert _run(tmp_path / "scripts" / "build_pantheon.py", "--check").returncode == 1


def test_the_blogs_file_is_what_its_script_writes_and_each_post_has_its_day(tmp_path):
    (tmp_path / "scripts").mkdir()
    (tmp_path / "site").mkdir()
    shutil.copy2(REPO / "scripts" / "build_blog.py", tmp_path / "scripts")
    assert _run(tmp_path / "scripts" / "build_blog.py").returncode == 0
    made = json.loads((tmp_path / "site" / "blog.json").read_text(encoding="utf-8"))
    assert made == json.loads((REPO / "site" / "blog.json").read_text(encoding="utf-8"))
    source = (REPO / "scripts" / "build_blog.py").read_text(encoding="utf-8")
    assert made and source.count('"date": ') == len(made)                       # stated by the post, not by the script


def test_the_wisdom_world_runs_to_the_end_of_its_own_check():
    r = _run("examples/wisdom_world.py")
    assert r.returncode == 0 and "self-test OK" in r.stdout, r.stdout[-800:] + r.stderr[-800:]


def _home_page() -> tuple[str, str]:
    """The home page's text, tags left out and whitespace flattened, and the reference, which the README is made from."""
    page = re.sub(r"<!--.*?-->", " ", (REPO / "site" / "index.html").read_text(encoding="utf-8"), flags=re.S)
    page = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    return page, (REPO / "REFERENCE.md").read_text(encoding="utf-8")


def test_the_home_page_states_the_readmes_count_of_tests():
    page, readme = _home_page()
    stated = re.findall(r"(\d+) tests passing", page)
    assert len(stated) == 2 and set(stated) == set(re.findall(r"badge/tests-(\d+)%20passing", readme))


def test_the_home_page_states_a_measurement_only_as_the_package_that_made_it_does():
    page, _ = _home_page()
    own = (REPO / "packages" / "glyphsteer" / "README.md").read_text(encoding="utf-8")
    stated = re.findall(r"\b[01]\.\d{2,}\b|\b\d+,\d{3}\b", page)
    assert len(stated) == 6 and [n for n in stated if not re.search(rf"(?<![\d.]){re.escape(n)}(?!\.?\d)", own)] == []


def test_the_home_page_shows_only_this_project_and_the_real_way_down_a_tree():
    page, _ = _home_page()
    assert "loop-runner" not in page and "warrant" not in page           # Steward's, a project of its own
    assert not re.search(r"\bcat\b", page) and "Read tool" in page


def _shown() -> list[str]:
    """Every command line the home page shows, in its order, comments left out."""
    page = (REPO / "site" / "index.html").read_text(encoding="utf-8")
    blocks = re.findall(r"<pre[^>]*><code>(.*?)</code></pre>", page, re.S)
    lines = [html.unescape(re.sub(r"<span.*?</span>", "", b, flags=re.S)).splitlines() for b in blocks]
    return [line.strip() for block in lines for line in block if line.strip()]


def test_every_command_the_home_page_shows_does_as_shown(tmp_path):
    """Each is typed in the page's order, in one folder that holds the files it names; the gate passes a text of the
    examples' shape and fails one that breaks it. The lines that install are read, not run."""
    install = ["git clone https://github.com/sancovp/chaincompiler", "cd chaincompiler", "./install.sh && chaincompiler demo"]
    shown = _shown()
    assert shown[-3:] == install and len(shown) == 12
    (tmp_path / "examples").mkdir()
    shutil.copy2(REPO / "packages" / "honeyc" / "examples" / "mbr.rune", tmp_path / "examples")
    for name in ("root", "leaf"):                       # a tree of skills somebody has, and each way in it said: SkillTree 2 asks for both
        (tmp_path / "mine" / name).mkdir(parents=True)
        (tmp_path / "mine" / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: the {name}\n---\n\nWhat is done at the {name}.\n")
    leaf = {"name": "leaf", "kind": "ac", "description": "the leaf", "skill_src": "mine/leaf", "relation": "contains", "when": "the leaf is needed"}
    tree = {"name": "root", "kind": "sc", "description": "the root", "skill_src": "mine/root", "children": [leaf]}
    (tmp_path / "tree.manifest.json").write_text(json.dumps({"skilltree": tree, "purpose": "one tree with one leaf"}))
    (tmp_path / "examples.txt").write_text("".join(f"[{a}] => [{b}] => |{c}|\n" for a, b, c in ("ABC", "DEF", "GHI", "JKL")))
    (tmp_path / "newtext.txt").write_text("total garbage |||| => =>\n")
    env = dict(os.environ, HOME=str(tmp_path), CHAINCOMPILER_AIOS_RECORD=str(tmp_path / "record.json"),
               PATH=os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]]))

    def typed(line: str) -> subprocess.CompletedProcess:
        return subprocess.run(line, shell=True, cwd=tmp_path, env=env, capture_output=True, text=True, timeout=300)

    ids = ""
    for line in shown[:-3]:
        r = typed(line.replace("<id> <id>", ids))
        said = f"{line}: {r.stdout[-600:]}{r.stderr[-600:]}"
        if line.startswith("rulecatcher review"):
            ids = " ".join(re.findall(r"^\[(\d+)\]", r.stdout, re.M))
            assert ids, said
        if line.startswith("rulecatcher lint"):
            assert r.returncode == 1 and "expected=" in r.stdout, said
            (tmp_path / "newtext.txt").write_text("[X] => [Y] => |Z|\n")
            assert typed(line).returncode == 0
        else:
            assert r.returncode == 0, said
