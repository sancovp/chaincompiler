"""The release check (`scripts/release_check.py`, the release flow's THE PROOF), held to the findings it must make.

Each part runs on a clean stand-in and finds nothing, and on a stand-in planting ONE defect of its kind and names it —
each plant the input the check the part stands in for would fail: the generated files on a committed copy of this
folder (a stale file, a missing one), the frontmatter on a skills folder, the sentences on a small git repository (a
reading in the README past its changelog, one on a line naming `git grep`, one wrapped across two lines), the proofs on
a small git repository (code changed after a proof ran, a commit the tip does not hold), the publish
dry run against a local bare repository standing in for the public one (only where the source home's publisher is
beside this folder), the tee probe through stand-in logs (an opening probe held, a call written before the real server
answered, an answer the server never gave), and the refusal to run on a dirty tree or another tree's packages. Run from
the repository root: `python3 -m pytest scripts/tests`.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import release_check as rc  # noqa: E402

TOOLS = json.loads((REPO / "server" / "tools.json").read_text(encoding="utf-8"))


LACKS = [m for m in ("honeyc", "prompt_engineering") if importlib.util.find_spec(m) is None]
needs_the_packages = pytest.mark.skipif(bool(LACKS), reason=f"the generators need this repository's environment "
                                        f"(`./install.sh`): this python3 has no {', '.join(LACKS)}")


def git(d: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(d), *args], capture_output=True, text=True, check=True).stdout


def commit_all(d: Path, msg: str = "tip") -> None:
    git(d, "add", "-A")
    git(d, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", msg)


@pytest.fixture()
def home(tmp_path: Path) -> Path:
    """A git repository holding a committed copy of this folder at `base/chaincompiler`."""
    top = tmp_path / "home"
    folder = top / "base" / "chaincompiler"
    folder.mkdir(parents=True)
    git(top, "init", "-q")
    rc.extract(*rc.toplevel(REPO), folder)
    commit_all(top)
    return folder


# ── the tip being proven ────────────────────────────────────────────────────────────────────────────────────────────
def test_a_dirty_folder_is_refused(home):
    (home / "DESIGN.md").write_text("an edit not committed\n", encoding="utf-8")
    found = rc.preflight(home, sys.executable)
    assert any(f.startswith("the folder has uncommitted changes") and "DESIGN.md" in f for f in found)


def test_packages_imported_from_another_tree_are_refused(home):
    # this environment imports the packages of the tree it was installed from, never the stand-in's copy
    found = rc.preflight(home, sys.executable)
    assert any("not from this tree's packages/" in f for f in found)


# ── generated ───────────────────────────────────────────────────────────────────────────────────────────────────────
@needs_the_packages
def test_generated_files_as_committed_find_nothing(home):
    assert rc.part_generated(home, sys.executable, steps=("site", "legend")) == []


def test_a_stale_generated_file_is_named(home):
    data = home / "site" / "data.json"
    data.write_text(data.read_text(encoding="utf-8").replace('"P10"', '"P10-stale"', 1), encoding="utf-8")
    commit_all(home.parents[1], "a stale site")
    found = rc.part_generated(home, sys.executable, steps=("site",))
    assert found == ["site/data.json is stale — `update_site.py` writes it otherwise"]


def test_a_generated_file_the_commit_lacks_is_named(home):
    (home / "assets" / "roadmap.svg").unlink()
    commit_all(home.parents[1], "the roadmap image left out")
    found = rc.part_generated(home, sys.executable, steps=("site",))
    assert found == ["assets/roadmap.svg is not committed — `update_site.py` writes it, and the public deploy.yml fails "
                     "a generated file left untracked"]


@needs_the_packages
def test_a_capability_skill_edited_by_hand_is_named(home):
    p = home / "skills" / "forge-cor" / "SKILL.md"
    p.write_text(p.read_text(encoding="utf-8") + "\nan edit the generator does not make\n", encoding="utf-8")
    commit_all(home.parents[1], "a hand edit")
    found = rc.part_generated(home, sys.executable, steps=("skills",))
    assert "skills/forge-cor/SKILL.md is stale — `build_meta_ape_skills.py` writes it otherwise" in found


# ── frontmatter ─────────────────────────────────────────────────────────────────────────────────────────────────────
def skill(d: Path, name: str, front: str) -> None:
    (d / name).mkdir(parents=True)
    (d / name / "SKILL.md").write_text(f"---\n{front}\n---\n\nbody\n", encoding="utf-8")


def test_frontmatter_that_parses_finds_nothing(tmp_path):
    skill(tmp_path / "skills", "good", "name: good\ndescription: a plain description")
    skill(tmp_path / ".claude" / "skills" / ".hidden", "deep", "name: deep\ndescription: found inside a dot-folder")
    assert rc.part_frontmatter(tmp_path) == []


def test_frontmatter_that_does_not_parse_is_named_inside_a_dot_folder_too(tmp_path):
    skill(tmp_path / "skills", "good", "name: good\ndescription: fine")
    skill(tmp_path / "packages" / "x" / ".claude" / "skills", "bad", "name: bad\ndescription: Use when: it breaks")
    found = rc.part_frontmatter(tmp_path)
    assert len(found) == 1 and found[0].startswith("packages/x/.claude/skills/bad/SKILL.md")


# ── sentences ───────────────────────────────────────────────────────────────────────────────────────────────────────
OLD = "the server starts straight through uvx"
# a machine path and a home name the configurable greps refuse, planted from their parts so this file holds neither
# as text and passes the base package's release check (its MACHINE_PATH) as part of the published plugin
HOME_PATH = "/" + "Users" + "/someone/x"
TILDE_NAME = "~" + "/somewhere"


@pytest.fixture()
def docs(tmp_path: Path) -> Path:
    top = tmp_path / "docs"
    folder = top / "base" / "chaincompiler"
    folder.mkdir(parents=True)
    git(top, "init", "-q")
    (folder / "DESIGN.md").write_text("# design\n\nThe launcher answers at once.\n", encoding="utf-8")
    (folder / "README.md").write_text(f"# readme\n\n## Changelog\n\n### v0.1.0 — d\n- Promote a chain to golden.\n"
                                      f"- the old reading: {OLD}\n\n## Status\n\nThe launcher answers at once.\n",
                                      encoding="utf-8")
    (folder / "CHANGELOG.md").write_text(f"{OLD}\n", encoding="utf-8")
    (folder / "site").mkdir()
    (folder / "site" / "data.json").write_text(f'{{"changelog": ["{OLD}"]}}\n', encoding="utf-8")
    goals = top / ".claude" / "goals"
    (goals / "a-goal" / "proofs").mkdir(parents=True)
    (goals / "a-goal.md").write_text(f"- C1 · a condition, never reworded: {OLD}\n", encoding="utf-8")
    (goals / "a-goal" / "proofs" / "C1.md").write_text(f"measured then: {OLD}\n", encoding="utf-8")
    commit_all(top)
    return folder


def plant(docs: Path, rel: str, text: str) -> None:
    (docs / rel).write_text(text, encoding="utf-8")
    commit_all(docs.parents[1])


def test_sentences_in_the_histories_alone_find_nothing(docs):
    assert rc.part_sentences(docs, [OLD]) == []


def test_a_dated_record_keeps_the_readings_it_recorded_and_names_no_machine_path(docs):
    folder = docs / "workspace" / "records" / "2026-01-01-a-record"
    folder.mkdir(parents=True)
    plant(docs, "workspace/records/2026-01-01-a-record/kept.md", f"{OLD}\nPromote a chain to golden\n")
    assert rc.part_sentences(docs, [OLD]) == []
    plant(docs, "workspace/records/2026-01-01-a-record/kept.md", "kept at /" + "Users/someone/x\n")
    assert any("names a machine path" in f for f in rc.part_sentences(docs, []))


def test_a_replaced_sentence_still_read_is_named(docs):
    plant(docs, "DESIGN.md", f"# design\n\n{OLD}\n")
    assert rc.part_sentences(docs, [OLD]) == [f"base/chaincompiler/DESIGN.md:3: still reads the replaced {OLD!r}"]


def test_a_replaced_sentence_wrapped_across_two_lines_is_named(docs):
    plant(docs, "DESIGN.md", "# design\n\nThe plugin says the server starts\nstraight through uvx, as it did.\n")
    assert rc.part_sentences(docs, [OLD]) == [f"base/chaincompiler/DESIGN.md:3: still reads the replaced {OLD!r}"]


def test_a_replaced_sentence_in_the_readme_past_its_changelog_is_named(docs):
    text = (docs / "README.md").read_text(encoding="utf-8").replace("The launcher answers at once.", OLD)
    plant(docs, "README.md", text)
    found = rc.part_sentences(docs, [OLD])
    assert len(found) == 1 and found[0].startswith("base/chaincompiler/README.md:11: still reads the replaced")


def test_a_replaced_sentence_on_a_line_naming_git_grep_is_named(docs):
    plant(docs, "DESIGN.md", f"# design\n\nrun `git grep` and you find {OLD}\nsee " + HOME_PATH + " in git grep\n")
    found = rc.part_sentences(docs, [OLD])
    assert f"base/chaincompiler/DESIGN.md:3: still reads the replaced {OLD!r}" in found
    assert "base/chaincompiler/DESIGN.md:4: names a machine path" in found


def test_no_replaced_file_is_named(docs):
    assert rc.part_sentences(docs, None) == [
        "no --replaced file was given, so no reading the release replaced was searched for — give the lines its diff "
        "removes, or an empty file when it replaced none"]


def test_the_flows_own_readings_are_named(docs):
    (docs / "notes.md").write_text("Promote a chain to golden\nsee " + HOME_PATH + "\nand " + TILDE_NAME + "\n", encoding="utf-8")
    (docs / ".claude").mkdir()
    (docs / ".claude" / "rule.md").write_text("descend with `cat SKILL.md`\n", encoding="utf-8")
    src = docs / "packages" / "p" / "src" / "p"
    src.mkdir(parents=True)
    (src / "cli.py").write_text('print(f"  flow : cat {flow}")\nprint("see .claude/skills/x/SKILL.md")\n', encoding="utf-8")
    commit_all(docs.parents[1])
    found = rc.part_sentences(docs, [])
    assert any("notes.md:1: `Promote a chain to golden`" in f for f in found)
    assert any("notes.md:2: names a machine path" in f for f in found)
    assert any("notes.md:3: names a `~/<name>`" in f for f in found)
    assert any(".claude/rule.md:1: descends with `cat `" in f for f in found)
    assert any("packages/p/src/p/cli.py:1: tells the reader to descend with `cat `" in f for f in found)
    assert not any("packages/p/src/p/cli.py:2" in f for f in found)


def test_a_backticked_cat_in_a_packages_source_is_named(docs):
    src = docs / "packages" / "q" / "src" / "q"
    src.mkdir(parents=True)
    (src / "rules.py").write_text('TEXT = "descend with `cat SKILL.md`"\n', encoding="utf-8")
    commit_all(docs.parents[1])
    assert any("packages/q/src/q/rules.py:1: descends with `cat `" in f for f in rc.part_sentences(docs, []))


def test_a_cat_in_a_module_at_a_packages_own_folder_is_named(docs):
    """A package whose build file names its module by `py-modules`, at its own folder and in no `src/` (as
    `skillchain-compiler`'s `skillchain.py`), is searched as every other import root is."""
    pkg = docs / "packages" / "flat"
    pkg.mkdir(parents=True)
    (pkg / "pyproject.toml").write_text('[project]\nname = "flat"\n\n[tool.setuptools]\npy-modules = ["flatmod"]\n',
                                        encoding="utf-8")
    (pkg / "flatmod.py").write_text('TEXT = "descend with `cat SKILL.md`"\nprint(f"  flow : cat {flow}")\n',
                                    encoding="utf-8")
    (pkg / "notes.py").write_text('TEXT = "`cat ` outside every import root"\n', encoding="utf-8")
    commit_all(docs.parents[1])
    found = rc.part_sentences(docs, [])
    assert any("packages/flat/flatmod.py:1: descends with `cat `" in f for f in found)
    assert any("packages/flat/flatmod.py:2: tells the reader to descend with `cat `" in f for f in found)
    assert not any("packages/flat/notes.py" in f for f in found)


def test_import_roots_are_what_each_build_file_declares(tmp_path):
    for name, toml in (("a", '[tool.setuptools.packages.find]\nwhere = ["src"]\n'),
                       ("b", '[tool.setuptools]\npy-modules = ["bmod"]\n'),
                       ("c", '[tool.setuptools]\npackage-dir = {"" = "lib"}\n'), ("d", None)):
        pkg = tmp_path / "packages" / name
        pkg.mkdir(parents=True)
        if toml is not None:
            (pkg / "pyproject.toml").write_text(f'[project]\nname = "{name}"\n\n{toml}', encoding="utf-8")
    for p in ("a/src", "c/lib", "d/src"):
        (tmp_path / "packages" / p).mkdir()
    (tmp_path / "packages" / "b" / "bmod.py").write_text("x = 1\n", encoding="utf-8")
    assert rc.import_roots(tmp_path) == ["packages/a/src", "packages/b/bmod.py", "packages/c/lib", "packages/d/src"]


@pytest.mark.parametrize("toml, roots", [
    ('[tool.setuptools.packages.find]\nwhere = "src"\n', ["packages/e/src"]),          # one string, read as one item
    ('[tool.setuptools]\npy-modules = "emod"\n', ["packages/e/emod.py"]),
    ('[tool.setuptools]\npackage-dir = "src"\n', ["packages/e/src"]),                 # no table: the src/ fallback
    ('[tool.setuptools.packages]\nfind = "src"\n', ["packages/e/src"]),
    ('[tool.setuptools]\npackages = "src"\n', ["packages/e/src"]),
])
def test_a_build_file_field_of_an_unexpected_shape_neither_crashes_nor_hides_the_source(tmp_path, toml, roots):
    pkg = tmp_path / "packages" / "e"
    (pkg / "src").mkdir(parents=True)
    (pkg / "emod.py").write_text("x = 1\n", encoding="utf-8")
    (pkg / "pyproject.toml").write_text(f'[project]\nname = "e"\n\n{toml}', encoding="utf-8")
    assert rc.import_roots(tmp_path) == roots


def test_a_replaced_reading_in_a_file_that_is_not_utf8_is_named_and_stops_nothing(docs):
    # a tracked text file anywhere in the source home holding a byte that is not UTF-8 is read with that byte replaced,
    # so the search names the reading it holds and goes on, where it crashed the whole check
    other = docs.parents[1] / "notes" / "latin1.md"
    other.parent.mkdir()
    other.write_bytes("caf\xe9 \xc2 then the very old reading here\n".encode("latin-1"))
    commit_all(docs.parents[1])
    found = rc.part_sentences(docs, ["the very old reading"])
    assert any("notes/latin1.md:1: still reads the replaced 'the very old reading'" in f for f in found)


def test_a_flat_layout_names_each_package_folder_as_a_root(tmp_path):
    # `packages = [...]` given as a list of package folders, the flat layout: each folder is a root, a dotted name
    # inside its parent's, and a folder beside them that the list does not name is no root
    pkg = tmp_path / "packages" / "flat"
    for d in ("flatpkg/sub", "other", "tests"):
        (pkg / d).mkdir(parents=True)
    (pkg / "pyproject.toml").write_text('[project]\nname = "flat"\n\n[tool.setuptools]\n'
                                        'packages = ["flatpkg", "flatpkg.sub", "other"]\n', encoding="utf-8")
    lib = tmp_path / "packages" / "flatlib"
    (lib / "lib" / "lpkg").mkdir(parents=True)
    (lib / "pyproject.toml").write_text('[project]\nname = "flatlib"\n\n[tool.setuptools]\npackages = ["lpkg"]\n'
                                        'package-dir = {"" = "lib"}\n', encoding="utf-8")
    assert rc.import_roots(tmp_path) == ["packages/flat/flatpkg", "packages/flat/other", "packages/flatlib/lib"]


def test_a_list_whose_folders_are_not_there_falls_back_to_src(tmp_path):
    # a build file naming its packages flat while the sources sit under `src/`, or giving `package-dir` as a plain
    # string setuptools does not take: what it names is not there, so its `src/` is searched — never no root at all
    for name, extra in (("listed", ""), ("strdir", 'package-dir = "src"\n')):
        pkg = tmp_path / "packages" / name
        (pkg / "src" / "mypkg").mkdir(parents=True)
        (pkg / "pyproject.toml").write_text(f'[project]\nname = "{name}"\n\n[tool.setuptools]\npackages = ["mypkg"]\n'
                                            + extra, encoding="utf-8")
    assert rc.import_roots(tmp_path) == ["packages/listed/src", "packages/strdir/src"]


def test_a_cat_in_a_flat_layout_package_is_named(docs):
    pkg = docs / "packages" / "flatlist"
    (pkg / "fpkg").mkdir(parents=True)
    (pkg / "pyproject.toml").write_text('[project]\nname = "flatlist"\n\n[tool.setuptools]\npackages = ["fpkg"]\n',
                                        encoding="utf-8")
    (pkg / "fpkg" / "m.py").write_text('TEXT = "descend with `cat SKILL.md`"\n', encoding="utf-8")
    commit_all(docs.parents[1])
    assert any("packages/flatlist/fpkg/m.py:1: descends with `cat `" in f for f in rc.part_sentences(docs, []))


def test_a_cat_under_a_where_given_as_one_string_is_named(docs):
    pkg = docs / "packages" / "strwhere"
    (pkg / "src").mkdir(parents=True)
    (pkg / "pyproject.toml").write_text('[project]\nname = "strwhere"\n\n[tool.setuptools.packages.find]\nwhere = "src"\n',
                                        encoding="utf-8")
    (pkg / "src" / "m.py").write_text('TEXT = "descend with `cat SKILL.md`"\n', encoding="utf-8")
    commit_all(docs.parents[1])
    assert any("packages/strwhere/src/m.py:1: descends with `cat `" in f for f in rc.part_sentences(docs, []))


# ── proofs ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture()
def proven(tmp_path: Path) -> tuple[Path, str]:
    """A repository whose one proof ran on its first commit, and that commit."""
    for path in ("packages/a.py", "docs/a.md", "base/one/src/b.py"):
        (tmp_path / path).parent.mkdir(parents=True)
        (tmp_path / path).write_text("one\n", encoding="utf-8")
    git(tmp_path, "init", "-q")
    commit_all(tmp_path)
    return tmp_path, git(tmp_path, "rev-parse", "--short", "HEAD").strip()


def test_a_proof_whose_code_is_the_tips_stands_whatever_else_changed(proven):
    top, ran = proven
    (top / "docs" / "a.md").write_text("two\n", encoding="utf-8")
    commit_all(top, "a document")
    assert rc.part_proofs(top, [f"the forge\t{ran}\tpackages", ""]) == []
    assert rc.part_proofs(top, [f"the forge\t{ran}\t. :!*.md"]) == []
    assert rc.part_proofs(top, [f"the forge\t{ran}\tbase/one/src :!*.md"]) == []        # a nested folder and an exclusion


def test_a_proof_older_than_a_change_to_the_code_it_reads_is_refused_naming_the_file(proven):
    top, ran = proven
    (top / "packages" / "a.py").write_text("two\n", encoding="utf-8")
    commit_all(top, "a fix")
    found = rc.part_proofs(top, [f"the forge\t{ran}\tpackages"])
    assert len(found) == 1 and found[0].startswith(f"the forge: ran on {ran}, and 1 file(s)") and "packages/a.py" in found[0]


def test_a_proof_that_cannot_be_held_against_the_tip_is_named(proven):
    top, ran = proven
    assert "no commit the tip holds" in rc.part_proofs(top, ["the forge\t0123456789\tpackages"])[0]
    assert "no tracked file" in rc.part_proofs(top, [f"the forge\t{ran}\tpackagez"])[0]
    assert "separated by tabs" in rc.part_proofs(top, [f"the forge {ran} packages"])[0]
    assert "no --proofs file was given" in rc.part_proofs(top, None)[0]


def test_the_folder_itself_states_no_replaced_flow_reading():
    # this folder at its tip: the flow's own readings are absent, the lines stating these checks excepted
    assert rc.part_sentences(REPO, []) == []


def test_the_boards_order_to_print_a_page_goes_by_and_no_other_cat_does(docs):
    order = 'open the page with this command, as it stands: `cat "$(git rev-parse --show-toplevel)/.claude/skills/x/SKILL.md"` (an error: stop)\n'
    board, rule = docs / ".claude" / "rules" / "p_states.md", docs / ".claude" / "rules" / "p.md"
    board.parent.mkdir(parents=True, exist_ok=True)
    board.write_text(order + order.replace("(an error", "then `cat .claude/skills/x/SKILL.md` (an error"), encoding="utf-8")
    rule.write_text(order, encoding="utf-8")
    commit_all(docs.parents[1])
    found = [f for f in rc.part_sentences(docs, []) if "/p_states.md" in f or "/p.md" in f]
    assert found and not [f for f in found if "p_states.md:1:" in f] and [f for f in found if "p_states.md:2:" in f] and [f for f in found if "/p.md:1:" in f], found


# ── publish ─────────────────────────────────────────────────────────────────────────────────────────────────────────
PUBLISHER = REPO.parents[1] / "scalable-publishing"
needs_home = pytest.mark.skipif(not (PUBLISHER / "bin" / "publish_unit.sh").is_file(),
                                reason="the publish dry run runs from the source home, beside scalable-publishing")


def source_home(tmp_path: Path, drop: str | None = None) -> Path:
    """A stand-in source home: this folder committed at base/chaincompiler, scalable-publishing's publisher beside it."""
    top = tmp_path / "home"
    folder = top / "base" / "chaincompiler"
    folder.mkdir(parents=True)
    git(top, "init", "-q")
    rc.extract(*rc.toplevel(REPO), folder)
    if drop:
        (folder / drop).unlink()
    for part in ("bin", "templates"):
        shutil.copytree(PUBLISHER / part, top / "scalable-publishing" / part)
    listed = json.loads((PUBLISHER / "publish-manifest.json").read_text(encoding="utf-8"))
    listed.pop("read_first", None)                       # the reader of the whole list is Publishing's, tried there; its words lie in another project
    (top / "scalable-publishing" / "publish-manifest.json").write_text(json.dumps(listed, indent=2), encoding="utf-8")
    commit_all(top)
    return folder


def public(tmp_path: Path, readme: str) -> Path:
    pub = tmp_path / "public"
    pub.mkdir()
    git(pub, "init", "-q")
    (pub / "README.md").write_text(readme, encoding="utf-8")
    commit_all(pub, "Publish base/chaincompiler (0123456789)")      # the publisher refuses a repository it never published
    return pub


BEFORE = "# chaincompiler\n\n## Changelog\n\n### v0.0.1 — d\n- before\n"


@needs_home
def test_a_publish_carrying_a_new_changelog_entry_finds_nothing(tmp_path):
    folder = source_home(tmp_path)
    assert rc.part_publish(folder, sys.executable, str(public(tmp_path, BEFORE))) == []


@needs_home
def test_a_publish_with_no_new_changelog_entry_is_named(tmp_path):
    folder = source_home(tmp_path)
    pub = public(tmp_path, (REPO / "README.md").read_text(encoding="utf-8"))   # the public side already holds it
    found = rc.part_publish(folder, sys.executable, str(pub))
    assert found and found[0].startswith("check_changelog.py --require-new on the published result")


@needs_home
def test_a_publish_that_leaves_a_generated_file_untracked_is_named(tmp_path):
    folder = source_home(tmp_path, drop="assets/roadmap.svg")
    found = rc.part_publish(folder, sys.executable, str(public(tmp_path, BEFORE)))
    assert found == ["the published result leaves assets/roadmap.svg untracked once `update_site.py` writes it"]


# ── tee ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def tee_log(discover_answered: float = 0.0, init_answered: float = 0.03, server_up: float | None = 46.86,
            call_sent: float = 46.89, server_answer: bool = True, answer_twice: bool = False, tools: dict = TOOLS,
            result: str = "2") -> str:
    def line(t: float, tag: str, msg: dict) -> str:
        return f"[{t:8.3f}] {tag} {json.dumps(msg)}"
    rows = [line(0.00, "C->L", {"jsonrpc": "2.0", "id": "probe", "method": "server/discover", "params": {}}),
            line(discover_answered, "L->C", {"jsonrpc": "2.0", "id": "probe", "error": {"code": -32601, "message": "no"}}),
            line(discover_answered + 0.02, "C->L", {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}}),
            line(init_answered + discover_answered, "L->C", {"jsonrpc": "2.0", "id": 0,
                                                            "result": {"protocolVersion": "2025-11-25"}}),
            line(0.06, "L->S", {"jsonrpc": "2.0", "id": rc.OWN_INIT, "method": "initialize"}),
            line(0.06, "C->L", {"jsonrpc": "2.0", "method": "notifications/initialized"}),
            line(0.06, "C->L", {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}),
            line(0.07, "L->C", {"jsonrpc": "2.0", "id": 1, "result": tools}),
            line(3.40, "C->L", {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "si_read_skill"}})]
    if server_up is not None:
        rows.append(line(server_up, "S->L", {"jsonrpc": "2.0", "id": rc.OWN_INIT, "result": {"protocolVersion": "x"}}))
    rows += [line(46.88, "L->S", {"jsonrpc": "2.0", "method": "notifications/initialized"}),
             line(call_sent, "L->S", {"jsonrpc": "2.0", "id": 2, "method": "tools/call"})]
    answer = {"jsonrpc": "2.0", "id": 2, "result": {"content": [{"type": "text", "text": result}],
                                                   "structuredContent": {"result": result}}}
    if server_answer:
        rows.append(line(48.54, "S->L", answer))
    rows += [line(48.55, "L->C", answer)] * (2 if answer_twice else 1)
    return "\n".join(sorted(rows, key=lambda r: float(r[1:9]))) + "\n"


def test_a_tee_log_of_a_good_connection_finds_nothing():
    assert rc.read_tee_log(tee_log(), TOOLS, delay=35) == []


def test_an_opening_probe_held_until_the_server_is_up_is_named():
    # the launcher holds server/discover 25 s, then answers the initialize that follows at once
    found = rc.read_tee_log(tee_log(discover_answered=25.0), TOOLS)
    assert "the client's opening server/discover was not refused within one second (answered after 25.00s)" in found
    assert "initialize was not answered within one second of the client's first message (after 25.03s)" in found


def test_an_initialize_answered_late_is_named():
    assert rc.read_tee_log(tee_log(init_answered=2.0), TOOLS) == \
        ["initialize was not answered within one second of the client's first message (after 2.00s)"]


def test_a_tools_list_that_is_not_the_stored_one_is_named():
    assert rc.read_tee_log(tee_log(tools={"tools": []}), TOOLS) == ["tools/list was not answered with server/tools.json"]


def test_a_call_written_before_the_real_server_answered_is_named():
    found = rc.read_tee_log(tee_log(call_sent=3.41), TOOLS, delay=35)
    assert "the tools/call was not written to the real server after the real server's own initialize answer" in found
    assert "the tools/call was written to the server 3.41s in, before the 35s it was held back" in found


def test_a_log_where_the_real_server_never_answered_is_named():
    found = rc.read_tee_log(tee_log(server_up=None, server_answer=False), TOOLS)
    assert "the log shows no answer of the real server's own to the launcher's initialize" in found
    assert "the log shows no answer of the real server's own to the tools/call" in found


def test_a_request_answered_twice_is_named():
    assert rc.read_tee_log(tee_log(answer_twice=True), TOOLS) == \
        ["the client's tools/call (id 2) was answered 2 times, not once"]


def test_a_call_not_answered_2_is_named():
    assert rc.read_tee_log(tee_log(result="3"), TOOLS) == ["the tools/call was not answered 2"]


def test_an_empty_log_is_named():
    assert rc.read_tee_log("", TOOLS) == ["the log holds no client message"]


def test_the_command_exits_1_naming_each_finding_0_with_none_and_1_when_it_refuses(tmp_path, monkeypatch, capsys):
    # the command over one part, through its own `--tee-log` path; the tip check is stood in for (its refusals are
    # planted above), since these tests run in environments whose packages resolve elsewhere
    monkeypatch.setattr(rc, "preflight", lambda root, py: [])
    bad, good = tmp_path / "bad.log", tmp_path / "good.log"
    bad.write_text(tee_log(result="3"), encoding="utf-8")
    good.write_text(tee_log(), encoding="utf-8")
    assert rc.main(["--only", "tee", "--tee-log", str(bad), "--replaced", os.devnull]) == 1
    out = capsys.readouterr().out
    assert "✗ the tools/call was not answered 2" in out and "✗ the release check found 1 thing(s) to fix" in out
    assert rc.main(["--only", "tee", "--tee-log", str(good), "--replaced", os.devnull]) == 0
    assert "✓ the release check found nothing (tee)" in capsys.readouterr().out
    monkeypatch.setattr(rc, "preflight", lambda root, py: ["the folder has uncommitted changes, so the tip is not what is checked"])
    assert rc.main(["--only", "tee", "--tee-log", str(good), "--replaced", os.devnull]) == 1
    assert "✗ the release check refuses" in capsys.readouterr().out


def test_the_session_result_is_the_tools_answer_2_in_either_form():
    assert rc.result_is_two("2") and rc.result_is_two(" `2`\n")
    assert rc.result_is_two('{"result":"2"}') and rc.result_is_two('{"result": 2}')
    assert rc.result_is_two('```json\n{"result":"2"}\n```') and rc.result_is_two('`{"result":"2"}`')
    assert not rc.result_is_two("12") and not rc.result_is_two("error -32602") and not rc.result_is_two("")
    assert not rc.result_is_two('{"result":"3"}') and not rc.result_is_two('{"result":"2","isError":true}')
    assert not rc.result_is_two('{"value":"2"}') and not rc.result_is_two("[2]") and not rc.result_is_two('{"result":"2"} done')
