"""A file made here is ours only as long as it is still what we wrote (DESIGN.md §4 · §8): what a person changes in their agent, in a
page or in a seat is never written over without a word, and what can be kept stays, word for word, through every writing after."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import accc
from chaincompiler.standing import WROTE
from click.testing import CliRunner
import corcc
from corcc.notation import Move, PersonaSpec
import pytest
import sccc

from chainaios import make_gba
from chainaios.bandit import roll_up_algebra
from chainaios.cli import main
from chainaios.gba import EARLIER, check_gba, construct_into, default_rule_blocks, load_gba

CHAIN = "[LookAtIt] ⇒ |SayWhatFails|"
WHO = PersonaSpec(name="Mender", blurb="mend it", moves=(Move("LookAtIt", ()), Move("MendIt", ())))


def sums(at: Path) -> dict:
    return {str(p.relative_to(at)): "link" if p.is_symlink() else hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "folder"
            for p in sorted(at.rglob("*"))}


def run(*args):
    return CliRunner().invoke(main, [*map(str, args)])


@pytest.fixture
def nurse(tmp_path):
    root = tmp_path / "nurse"
    (tmp_path / "role.md").write_text("You look after plants.\n")
    assert run("gba", "new", "plants", root, "-a", f"look={CHAIN}", "--role", tmp_path / "role.md").exit_code == 0
    construct_into(load_gba(root), "mending", [f"mend={CHAIN}"], persona=WHO)
    accc.package("greet", "[LookUp] ⇒ |SayHello|", out_dir=str(tmp_path / "made"))
    return root


def edit(file: Path, words: str = "Never water at noon. — my own words\n") -> bytes:
    text = file.read_text(encoding="utf-8")
    half = text.find("\n", len(text) // 3) + 1
    file.write_text(text[:half] + words + text[half:], encoding="utf-8")
    return file.read_bytes()


def writers(root: Path) -> dict:
    """Every command that writes an agent again."""
    return {"give": ("gba", "give", root, root.parent / "made/greet", "--order", "as-given"), "construct": ("gba", "construct", root, "more", "again=[LookAgain] ⇒ |SayMore|"),
            "rebuild": ("gba", "rebuild", root)}


# ── the one that counts ──────────────────────────────────────────────────────────────────────────────────────────
def test_a_role_edited_by_hand_is_there_word_for_word_after_a_give_a_construct_and_a_rebuild(nurse):
    mine = edit(nurse / "CLAUDE.md")
    before = sums(nurse.parent)
    for name, command in writers(nurse).items():
        said = run(*command)
        assert said.exit_code == 1 and "CLAUDE.md" in said.output and "gba keep" in said.output and sums(nurse.parent) == before, name
    checked = run("gba", "check", nurse)
    assert checked.exit_code == 1 and "closed=False" in checked.output and "changed_by_hand: CLAUDE.md" in checked.output and "gba keep" in checked.output
    kept = run("gba", "keep", nurse)
    assert kept.exit_code == 0 and "kept: CLAUDE.md" in kept.output and (nurse / "CLAUDE.md").read_bytes() == mine
    for name, command in writers(nurse).items():
        assert run(*command).exit_code == 0 and (nurse / "CLAUDE.md").read_bytes() == mine, name
    assert check_gba(nurse)["closed"] and "nothing was changed" in run("gba", "keep", nurse).output
    again = edit(nurse / "CLAUDE.md", "And speak softly.\n")                                      # a second time, on top of the first
    assert run("gba", "rebuild", nurse).exit_code == 1 and run("gba", "keep", nurse).exit_code == 0
    assert run("gba", "rebuild", nurse).exit_code == 0 and (nurse / "CLAUDE.md").read_bytes() == again


@pytest.mark.parametrize("words", ["at the end", "the whole file"])
def test_words_outside_the_role_stay_as_well_and_so_does_a_file_written_wholly_anew(nurse, words):
    file = nurse / "CLAUDE.md"
    file.write_text(file.read_text() + "\n# Mine\nplain words\n" if words == "at the end" else "# Mine alone\n")
    mine = file.read_bytes()
    assert run("gba", "keep", nurse).exit_code == 0 and run("gba", "rebuild", nurse).exit_code == 0 and file.read_bytes() == mine


def test_a_rule_and_a_lords_page_are_kept_the_same_way(nurse):
    lord = next(p for p in nurse.rglob("CLAUDE.md") if p.parent != nurse)
    rule = nurse / ".claude/rules/02-the-law.md"
    mine = {f: edit(f) for f in (lord, rule)}
    said = run("gba", "rebuild", nurse)
    assert said.exit_code == 1 and "02-the-law.md" in said.output and lord.relative_to(nurse).as_posix() in said.output
    assert run("gba", "keep", nurse).exit_code == 0
    for command in writers(nurse).values():
        assert run(*command).exit_code == 0
    assert {f: f.read_bytes() for f in mine} == mine and check_gba(nurse)["closed"]
    assert (nurse / ".claude/rules/01-bandit-loop.md").read_text() == default_rule_blocks("plants")["01-bandit-loop.md"]


def test_a_page_of_the_tree_is_refused_with_where_its_words_belong_and_nothing_is_half_kept(nurse):
    page = next(p for p in nurse.rglob("SKILL.md") if p.parent.name.endswith("-look"))
    edit(page), edit(nurse / "CLAUDE.md")
    before = sums(nurse.parent)
    assert run("gba", "rebuild", nurse).exit_code == 1
    said = run("gba", "keep", nurse)
    assert said.exit_code == 2 and ".nurse.src" in said.output and "gba give" in said.output and sums(nurse.parent) == before


def test_it_is_made_anew_only_with_what_was_changed_kept_beside_and_a_second_time_under_another_name(nurse):
    made, page = (nurse / "CLAUDE.md").read_bytes(), next(p for p in nurse.rglob("SKILL.md") if p.parent.name.endswith("-look"))
    mine, words = edit(nurse / "CLAUDE.md"), edit(page)
    said = run("gba", "rebuild", nurse, "--keep-mine-beside")
    assert said.exit_code == 0 and "CLAUDE.md.mine" in said.output and (nurse / "CLAUDE.md").read_bytes() == made and check_gba(nurse)["closed"]
    assert (nurse / "CLAUDE.md.mine").read_bytes() == mine and (page.parent / "SKILL.md.mine").read_bytes() == words
    again = edit(nurse / "CLAUDE.md", "other words\n")
    assert run("gba", "rebuild", nurse, "--keep-mine-beside").exit_code == 0
    assert (nurse / "CLAUDE.md.mine").read_bytes() == mine and (nurse / "CLAUDE.md.mine-2").read_bytes() == again


def test_a_forge_asks_too_and_takes_no_folder_for_its_own_by_a_manifest_alone(nurse, tmp_path):
    edit(nurse / "CLAUDE.md")
    (tmp_path / "mine").mkdir()
    (tmp_path / "mine/gba.json").write_text('{"name": "mine"}')
    (tmp_path / "mine/CLAUDE.md").write_text("my own\n")
    before = sums(tmp_path)
    for root in (nurse, tmp_path / "mine"):
        with pytest.raises(FileExistsError, match="CLAUDE.md"):
            make_gba("plants", root, atoms=[CHAIN], record=False)
        assert sums(tmp_path) == before


# ── an agent of an earlier version, which left no sums ───────────────────────────────────────────────────────────
def test_an_earlier_versions_agent_nobody_touched_goes_on_and_one_somebody_touched_is_asked_for(nurse, monkeypatch):
    rule = nurse / ".claude/rules/01-bandit-loop.md"
    old = default_rule_blocks("plants")["01-bandit-loop.md"].replace("table of contents", "list")
    rule.write_text(old)
    (nurse / WROTE).unlink()
    assert not check_gba(nurse)["closed"], "a text no version is known to have written is somebody's"
    monkeypatch.setitem(EARLIER, "01-bandit-loop.md", {hashlib.sha256(old.replace("plants-loop", "@-loop").encode()).hexdigest()[:16]})
    assert check_gba(nurse)["closed"] and run(*writers(nurse)["construct"]).exit_code == 0
    assert "table of contents" in rule.read_text(), "and it has this version's rule now"
    (nurse / WROTE).unlink()
    mine = edit(nurse / "CLAUDE.md")
    assert run("gba", "rebuild", nurse).exit_code == 1 and (nurse / "CLAUDE.md").read_bytes() == mine


# ── a page ───────────────────────────────────────────────────────────────────────────────────────────────────────
def packagers(tmp_path: Path) -> dict:
    out, steps = str(tmp_path / "out"), str(tmp_path / "steps")
    accc.package("look", CHAIN, out_dir=steps)
    return {"accc": lambda chain=CHAIN: accc.package("x", chain, out_dir=out),
            "corcc": lambda: corcc.package(corcc.forge_persona(WHO, db=str(tmp_path / "c.db")), out_dir=out),
            "sccc": lambda: sccc.package("x", "[ac:look] ⇒ |Done|", out_dir=out, skills_dir=steps)}


@pytest.mark.parametrize("which", ["accc", "corcc", "sccc"])
@pytest.mark.parametrize("sum_left", [True, False], ids=["", "an earlier version's page"])
def test_a_description_given_by_hand_stays_through_every_making_and_any_other_change_is_refused(tmp_path, which, sum_left):
    package = packagers(tmp_path)[which]
    page = package()
    text = page.read_text(encoding="utf-8")
    line = next(l for l in text.splitlines() if l.startswith("description:"))
    page.write_text(text.replace(line, "description: WHEN a plant wilts, think here first"), encoding="utf-8")
    if not sum_left:
        (page.parent / WROTE).unlink()
    for _ in range(3):
        assert "description: WHEN a plant wilts, think here first\n" in package().read_text(encoding="utf-8")
    if which == "accc":
        assert "WHEN a plant wilts" in (again := package("[TouchIt] ⇒ |SayWhatItIs|").read_text(encoding="utf-8")) and "TouchIt" in again
    if which == "sccc":
        assert json.loads((page.parent / "chain.json").read_text())["description"] == "WHEN a plant wilts, think here first"
    page.write_text(page.read_text(encoding="utf-8") + "\nmy own line\n", encoding="utf-8")
    if not sum_left:
        (page.parent / WROTE).unlink()
    before = sums(tmp_path / "out")
    with pytest.raises(FileExistsError, match="SKILL.md"):
        package()
    assert sums(tmp_path / "out") == before


def test_the_tree_a_roll_up_writes_is_asked_for_the_same_way(tmp_path):
    def roll():
        return roll_up_algebra("d", [CHAIN], db=str(tmp_path / "c.db"), skills_dir=str(tmp_path / "skills"), out_dir=str(tmp_path / "out"))
    page = next(roll().tree_root.rglob("SKILL.md"))
    assert roll().closed
    edit(page)
    before = sums(tmp_path)
    with pytest.raises(FileExistsError):
        roll()
    assert sums(tmp_path) == before


# ── a seat ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_seats_settings_changed_by_hand_are_refused_with_what_differs(nurse, tmp_path):
    (tmp_path / "desk").mkdir()
    seat = ("agent", "seat", nurse, "--scope", "project", "--project", tmp_path / "desk")
    assert run(*seat).exit_code == 0 and run(*seat).exit_code == 0
    file = tmp_path / "nurse.settings.json"
    held = json.loads(file.read_text())
    held["model"], held["permissions"]["defaultMode"] = "opus", "plan"
    file.write_text(json.dumps(held))
    before = sums(tmp_path)
    said = run(*seat)
    assert said.exit_code == 1 and "model" in said.output and "permissions.defaultMode" in said.output and "--keep-mine-beside" in said.output
    assert "permissions.allow" not in said.output and sums(tmp_path) == before
    assert run(*seat, "--keep-mine-beside").exit_code == 0 and "model" not in json.loads(file.read_text())
    assert json.loads((tmp_path / "nurse.settings.json.mine").read_text()) == held


def test_a_seat_is_asked_for_beforehand_with_nothing_written_and_before_its_folder_is_there(nurse, tmp_path):
    (tmp_path / "desk").mkdir()
    seat = lambda folder, *more: run("agent", "seat", folder, "--scope", "project", "--project", tmp_path / "desk", *more)
    before = sums(tmp_path)
    assert json.loads(seat(nurse, "--check").output)["ok"] and json.loads(seat(tmp_path / "later", "--check").output)["ok"]
    assert sums(tmp_path) == before and seat(tmp_path / "later").exit_code == 1
    (tmp_path / "run-later").write_text("mine")
    refused = seat(tmp_path / "later", "--check")
    assert refused.exit_code == 1 and "run-later" in json.loads(refused.output)["why"]
    assert seat(nurse).exit_code == 0
    for file in ("run-nurse", "nurse.settings.json", "nurse.mcp.json"):                  # the last one a person's own, laid there since
        held = (tmp_path / file).read_bytes() if (tmp_path / file).exists() else None
        (tmp_path / file).write_text((held or b"{}").decode() + "\n")
        before = sums(tmp_path)
        for more in (["--check"], []):
            refused = seat(nurse, *more)
            assert refused.exit_code == 1 and file in json.loads(refused.output)["why"] and sums(tmp_path) == before
        (tmp_path / file).write_bytes(held) if held else (tmp_path / file).unlink()
    assert seat(nurse).exit_code == 0


def test_an_earlier_seats_settings_are_kept_beside_and_told(nurse, tmp_path):
    (tmp_path / "desk").mkdir()
    seat = ("agent", "seat", nurse, "--scope", "project", "--project", tmp_path / "desk")
    assert run(*seat).exit_code == 0
    file = tmp_path / "nurse.settings.json"
    (tmp_path / ".nurse.wrote.json").unlink()
    assert json.loads(run(*seat).output)["kept_beside"] == [], "the same as before: nothing to look at"
    (tmp_path / ".nurse.wrote.json").unlink()
    file.write_text(mine := json.dumps({**json.loads(file.read_text()), "model": "opus"}))
    told = json.loads(run(*seat).output)
    assert [Path(p).name for p in told["kept_beside"]] == ["nurse.settings.json.mine"] and "nurse.settings.json.mine" in told["note"]
    assert (tmp_path / "nurse.settings.json.mine").read_text() == mine


# ── what the other packages write ────────────────────────────────────────────────────────────────────────────────
def test_a_stamped_instance_a_launcher_an_exchange_and_a_dashboard_ask_too(tmp_path):
    from ccmarket import load_exchange
    from ccmarket.dashboard import build_dashboard
    from ccmarket.exchange import build
    from si import scaffold_repo
    from si.mcp_tree import tree_to_mcp
    from chainaios.tree import build_tree
    accc.package("look", CHAIN, out_dir=str(tmp_path / "made"))
    build_tree("house", "a house", [("look", tmp_path / "made/look")], tmp_path / "tree")
    (tmp_path / "exchange.json").write_text(json.dumps({"name": "x", "trees": [{"name": "house", "manifest": "tree/skilltree.json"}]}))
    makes = {"tree/%": lambda: build_tree("house", "a house", [("look", tmp_path / "made/look")], tmp_path / "tree"),
             "out/node/%": lambda: scaffold_repo("node", str(tmp_path / "tree/skilltree.json"), str(tmp_path / "out")),
             "out/node/README.md": lambda: scaffold_repo("node", str(tmp_path / "tree/skilltree.json"), str(tmp_path / "out")),
             "serve.py": lambda: tree_to_mcp(tmp_path / "tree", "house", tmp_path / "serve.py"),
             "repo/%": lambda: build(load_exchange(tmp_path / "exchange.json"), tmp_path / "repo")}
    for where, make in makes.items():
        make(), make()                                                                # over its own, unchanged
        file = next((tmp_path / where[:-1]).rglob("SKILL.md")) if where.endswith("%") else tmp_path / where
        made = file.read_bytes()
        edit(file)
        before = sums(tmp_path)
        with pytest.raises(FileExistsError, match="changed since"):
            make()
        assert sums(tmp_path) == before, where
        file.write_bytes(made)
    for where in ("tree", "out/node", "repo/trees/house"):                                # the tree's own list of what it holds
        file = tmp_path / where / "skilltree.json"
        made = file.read_bytes()
        file.write_bytes(made.replace(b"a house", b"my own house"))
        before = sums(tmp_path)
        with pytest.raises(FileExistsError, match="skilltree.json"):
            makes[f"{where.split('/trees')[0]}/%"]()
        assert sums(tmp_path) == before, where
        file.write_bytes(made)
    (tmp_path / "letter.txt").write_text("mine")
    with pytest.raises(FileExistsError, match="letter.txt"):
        build_dashboard(tmp_path / "tree", tmp_path / "letter.txt")
    for _ in range(2):
        build_dashboard(tmp_path / "tree", tmp_path / "board.html")
    assert (tmp_path / "letter.txt").read_text() == "mine"
    mine = edit(tmp_path / "board.html")
    with pytest.raises(FileExistsError, match="board.html"):
        build_dashboard(tmp_path / "tree", tmp_path / "board.html")
    assert (tmp_path / "board.html").read_bytes() == mine


@pytest.mark.parametrize("sum_left", [True, False], ids=["", "an earlier version's tree"])
@pytest.mark.parametrize("which", ["build_tree", "exchange"])
def test_a_page_that_falls_away_from_a_tree_is_asked_for_before_it_goes(tmp_path, which, sum_left):
    from ccmarket import load_exchange
    from ccmarket.exchange import build
    from chainaios.tree import build_tree
    for name in "ab":
        accc.package(name, CHAIN, out_dir=str(tmp_path / "made"))
    exchange = tmp_path / "exchange.json"
    exchange.write_text(json.dumps({"name": "x", "trees": [{"name": "house", "manifest": "tree/skilltree.json"}]}))

    def make(names):
        build_tree("house", "a house", [(n, tmp_path / "made" / n) for n in names], tmp_path / "tree")
        if which == "exchange":
            build(load_exchange(exchange), tmp_path / "repo")
    make("ab"), make("ab")
    at = tmp_path / ("tree" if which == "build_tree" else "repo")
    if not sum_left:
        if which == "build_tree":
            (at / WROTE).unlink()
        else:
            lock = json.loads((at / "exchange.lock.json").read_text())
            (at / "exchange.lock.json").write_text(json.dumps({k: v for k, v in lock.items() if k != "wrote"}))
    page = next(p for p in at.rglob("SKILL.md") if p.parent.name == "b" or p.parent.name.endswith("-b"))
    made, mine = page.read_bytes(), edit(page)
    with pytest.raises(FileExistsError, match="SKILL.md"):
        make("a")
    assert page.read_bytes() == mine
    page.write_bytes(made)
    make("a")
    assert not page.exists(), "one nobody changed goes with the skill it was"


@pytest.mark.parametrize("word", ["a house", "SayWhatFails"], ids=["the root's", "a leaf's"])
def test_a_changed_list_of_an_earlier_versions_tree_is_named_and_an_untouched_one_goes_on(tmp_path, word):
    from chainaios.tree import build_tree
    accc.package("look", CHAIN, out_dir=str(tmp_path / "made"))

    def make():
        build_tree("house", "a house", [("look", tmp_path / "made/look")], tmp_path / "tree")
    make()
    listed = tmp_path / "tree/skilltree.json"
    (tmp_path / "tree" / WROTE).unlink()
    make()
    (tmp_path / "tree" / WROTE).unlink()
    assert word in listed.read_text(encoding="utf-8")
    listed.write_text(listed.read_text(encoding="utf-8").replace(word, word + " and my words", 1), encoding="utf-8")
    before = sums(tmp_path / "tree")
    with pytest.raises(FileExistsError, match="skilltree.json"):
        make()
    assert sums(tmp_path / "tree") == before


def test_a_changed_list_of_an_earlier_versions_agent_is_named_and_an_untouched_one_goes_on(nurse):
    (nurse / WROTE).unlink()
    assert check_gba(nurse)["closed"] and run("gba", "rebuild", nurse).exit_code == 0
    (nurse / WROTE).unlink()
    listed = nurse / "skilltree.json"
    listed.write_text(listed.read_text(encoding="utf-8").replace("default workflow", "default workflow and my words", 1), encoding="utf-8")
    before = sums(nurse)
    said = run("gba", "rebuild", nurse)
    assert said.exit_code == 1 and "skilltree.json" in said.output and sums(nurse) == before


def test_what_is_changed_among_an_agents_sources_stands_beside_when_another_takes_its_place(nurse, tmp_path):
    assert run("gba", "give", nurse, tmp_path / "made/greet", "--order", "as-given").exit_code == 0
    given = nurse.parent / ".nurse.src/given/greet"
    assert run("gba", "give", nurse, tmp_path / "made/greet", "--again").exit_code == 0 and not list(given.glob("*.mine*"))
    mine = edit(given / "SKILL.md")
    (given / "notes.txt").write_text("my notes")
    before = sums(tmp_path)
    (tmp_path / "broken").mkdir()
    (tmp_path / "broken/SKILL.md").write_text("---\nname: greet\ndescription: [\n---\nx\n")
    assert run("gba", "give", nurse, tmp_path / "broken", "--again").exit_code != 0
    import shutil
    shutil.rmtree(tmp_path / "broken")
    assert sums(tmp_path) == before
    said = run("gba", "give", nurse, tmp_path / "made/greet", "--again")
    assert said.exit_code == 0 and "SKILL.md.mine" in said.output and (given / "SKILL.md.mine").read_bytes() == mine
    assert (given / "notes.txt").read_text() == "my notes" and check_gba(nurse)["closed"]


def test_a_give_that_breaks_off_halfway_puts_every_source_back(nurse, tmp_path, monkeypatch):
    import chainaios.gba as gba_module
    assert run("gba", "give", nurse, tmp_path / "made/greet", "--order", "as-given").exit_code == 0
    edit(nurse.parent / ".nurse.src/given/greet/SKILL.md")
    before, apply, calls = sums(tmp_path), gba_module._apply_tree, []

    def breaks(*args):
        calls.append(args)
        if len(calls) == 1:
            raise RuntimeError("halfway")
        return apply(*args)
    run("gba", "rebuild", nurse)                                                          # so that the tree says the edited source
    before = sums(tmp_path)
    monkeypatch.setattr(gba_module, "_apply_tree", breaks)
    with pytest.raises(RuntimeError):
        gba_module.give_skill(load_gba(nurse), tmp_path / "made/greet", again=True)
    now = sums(tmp_path)
    assert {k: v for k, v in now.items() if ".index.db" not in k} == {k: v for k, v in before.items() if ".index.db" not in k}


def test_a_writing_that_breaks_off_leaves_the_agents_manifest_whole_with_the_words_it_keeps(nurse, monkeypatch):
    import os
    mine = edit(nurse / "CLAUDE.md")
    assert run("gba", "keep", nurse).exit_code == 0
    held, replace = (nurse / "gba.json").read_bytes(), os.replace

    def breaks(new, path):
        if str(path).endswith("gba.json"):
            raise OSError("the disk is full")
        return replace(new, path)
    with monkeypatch.context() as broken:
        broken.setattr(os, "replace", breaks)
        assert run("gba", "rebuild", nurse).exit_code != 0
    assert (nurse / "gba.json").read_bytes() == held and (nurse / "CLAUDE.md").read_bytes() == mine
    assert not list(nurse.glob(".gba.json.*")) and run("gba", "rebuild", nurse).exit_code == 0 and (nurse / "CLAUDE.md").read_bytes() == mine


def test_an_agents_list_of_its_tree_and_what_was_entered_in_its_registry(nurse):
    listed = nurse / "skilltree.json"
    made = listed.read_bytes()
    listed.write_bytes(made + b"\n")
    said = run("gba", "rebuild", nurse)
    assert said.exit_code == 1 and "skilltree.json" in said.output and run("gba", "keep", nurse).exit_code == 2
    listed.write_bytes(made)
    from ccmarket import publish
    publish(nurse / "registry.json", "a-friend", "../friend", by="me", now="today")
    publish(nurse / "registry.json", "nurse", ".", kind="aios", public=True, tags=["mine"], by="me", now="today")
    assert run("gba", "rebuild", nurse).exit_code == 0
    held = {e["name"]: e for e in json.loads((nurse / "registry.json").read_text())["entries"]}
    assert held["a-friend"]["manifest"] == "../friend" and held["nurse"]["tags"] == ["mine"] and held["nurse"]["public"] is True


def test_an_exported_scope_and_a_compiled_chain_ask_too(tmp_path):
    import os
    import subprocess
    import sys
    letter, scope = tmp_path / "letter.txt", tmp_path / "scope.json"
    letter.write_text("mine")

    def out(*args):
        return subprocess.run([sys.executable, "-m", *map(str, args)], capture_output=True, text=True, cwd=tmp_path,
                              env={**os.environ, "HOME": str(tmp_path / "home"), "USERPROFILE": str(tmp_path / "home")})

    def export(file):
        return out("rulecatcher", "--db", tmp_path / "r.db", "export-scope", "--scope", "x", "--output", file)
    assert export(scope).returncode == 0 == export(scope).returncode, export(scope).stderr
    held = scope.read_text()
    scope.write_text(held.replace('"scope": "x"', '"scope": "mine"'))
    assert export(scope).returncode == 2 and '"mine"' in scope.read_text()
    scope.write_text(held)
    assert export(scope).returncode == 0
    said = export(letter)
    assert said.returncode == 2 and "letter.txt" in said.stderr and letter.read_text() == "mine"
    accc.package("look", CHAIN, out_dir=str(tmp_path / "home/.claude/skills"))
    (tmp_path / "c.json").write_text(json.dumps({"name": "c", "description": "d", "steps": [{"skill": "look"}]}))
    compile_ = lambda *more: out("skillchain", "compile", tmp_path / "c.json", "--out", tmp_path / "dist", *more)
    assert compile_().returncode == 0 == compile_().returncode, compile_().stderr
    (tmp_path / "c.json").write_text(json.dumps({"name": "c", "description": "another", "steps": [{"skill": "look"}]}))
    assert compile_().returncode == 0, "a chain nobody touched is compiled again from another spec"
    mine = edit(tmp_path / "dist/c/SKILL.md")
    assert compile_().returncode != 0 and (tmp_path / "dist/c/SKILL.md").read_bytes() == mine
    said = compile_("--keep-mine-beside")
    assert said.returncode == 0 and "SKILL.md.mine" in said.stdout and (tmp_path / "dist/c/SKILL.md.mine").read_bytes() == mine
