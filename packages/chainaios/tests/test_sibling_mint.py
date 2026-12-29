"""The sibling mint and its grant: a minted agent is an agent of its own beside its minter, and minting is granted
by an accepted request, never taken (DESIGN.md §8 · §9)."""
from __future__ import annotations

import json

import pytest
from click.testing import CliRunner

import goldenreq
from chainaios.cli import main
from chainaios.gba import check_gba, construct_into, grant_file, load_gba, make_gba, may_mint, search, spawn_sibling

ATOMS = ["sev=[Symptom] ⇒ [Scope] ⇒ |Severity|"]
CHILD = ["undo=[Change] ⇒ [Blast] ⇒ |Revert|"]


def _granted(tmp_path, by="human:owner"):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    q = tmp_path / "q.jsonl"
    rid = goldenreq.file_request("mint-grant", str(g.root), [], "mint", "triage", queue_path=q)
    goldenreq.accept(rid, by, queue_path=q)
    return g


def _listing(folder):
    return sorted(p.name for p in folder.iterdir())


def test_an_agent_cannot_mint_until_it_is_granted(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    before = _listing(tmp_path)
    assert may_mint(g) is False
    with pytest.raises(PermissionError, match="mint-grant"):
        spawn_sibling(g, "rollback", CHILD)
    assert _listing(tmp_path) == before, "a refused mint writes nothing beside the agent"


def test_the_one_who_asked_cannot_accept_its_own_grant(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    q = tmp_path / "q.jsonl"
    rid = goldenreq.file_request("mint-grant", str(g.root), [], "mint", "triage", queue_path=q)
    with pytest.raises(ValueError, match="asked for it"):
        goldenreq.accept(rid, "triage", queue_path=q)
    assert may_mint(g) is False
    assert [r["request_id"] for r in goldenreq.list_pending(q)] == [rid], "the request stays pending"
    goldenreq.accept(rid, "human:owner", queue_path=q)
    assert may_mint(g) is True
    assert json.loads(grant_file(g.root).read_text()) == {"agent": "triage", "by": "human:owner", "request": rid}
    assert grant_file(g.root).parent == g.root.parent and g.root not in grant_file(g.root).parents


@pytest.mark.parametrize("asker, itself", [("agent:maker", "agent:maker"), ("agent:maker", "maker"),
                                           ("maker", "human:agent:maker"), ("agent:Maker", " maker ")])
def test_who_asks_is_known_under_every_prefix_its_name_is_written_with(tmp_path, asker, itself):
    g = make_gba("maker", tmp_path / "maker", atoms=ATOMS)
    q = tmp_path / "q.jsonl"
    rid = goldenreq.file_request("mint-grant", str(g.root), [], "mint", asker, queue_path=q)
    with pytest.raises(ValueError, match="asked for it"):
        goldenreq.accept(rid, itself, queue_path=q)
    assert may_mint(g) is False and goldenreq.list_pending(q)
    goldenreq.accept(rid, "human:somebody", queue_path=q)
    assert may_mint(g) is True


@pytest.mark.parametrize("itself", ["agent:maker", "maker", "human:agent:Maker"])
def test_the_agent_a_grant_is_for_cannot_accept_it_whoever_asked(tmp_path, itself):
    g = make_gba("workshop", tmp_path / "maker", atoms=ATOMS)
    q = tmp_path / "q.jsonl"
    rid = goldenreq.file_request("mint-grant", str(g.root), [], "mint", "somebody", queue_path=q)
    with pytest.raises(ValueError, match="agent it is for"):
        goldenreq.accept(rid, itself, queue_path=q)
    assert may_mint(g) is False and goldenreq.list_pending(q)


def test_a_grant_survives_every_rebuild_of_the_agent(tmp_path):
    g = _granted(tmp_path)
    construct_into(g, "paging", ["page=[Alert] ⇒ |Owner|"])
    assert may_mint(load_gba(g.root)) is True and check_gba(g.root)["closed"] is True


def test_a_minted_agent_is_an_agent_of_its_own_and_its_minter_holds_only_a_route(tmp_path):
    g = _granted(tmp_path)
    skills_before = check_gba(g.root)["skills"]
    made = spawn_sibling(g, "rollback", CHILD)
    assert made.root == tmp_path / "rollback" and (tmp_path / ".rollback.src").is_dir()
    for part in ("gba.json", "CLAUDE.md", "kb", ".index.db", "skilltree.json"):
        assert (made.root / part).exists(), part
    assert check_gba(made.root)["closed"] is True
    mine = check_gba(g.root)
    assert mine["closed"] is True and mine["skills"] == skills_before + 1, "one route, none of the sibling's chains"
    route = json.loads(g.manifest.read_text())["children"][-1]
    assert (route["name"], route["kind"]) == ("to-rollback", "skill") and made.report["route"] == "to-rollback"
    bodies = [p.read_text() for p in g.root.rglob("SKILL.md") if "to-rollback" in p.parent.name]
    assert len(bodies) == 1 and "Read `../rollback/CLAUDE.md`" in bodies[0]
    assert (g.root / ".." / "rollback" / "CLAUDE.md").resolve().is_file(), "the route's path leads to the sibling"
    assert not list(made.root.rglob("*triage*")), "nothing of the minter is inside the sibling"
    assert [h["name"] for h in search(g, "Revert Blast")] == [], "the sibling's chains are not in the minter's index"
    assert any("to-rollback" in h["name"] for h in search(g, "sibling rollback"))
    assert may_mint(made) is False, "the grant is not inherited: a sibling asks for its own"
    with pytest.raises(PermissionError):
        spawn_sibling(made, "deeper", CHILD)


def test_a_mint_refuses_a_name_that_already_stands_beside_the_agent(tmp_path):
    g = _granted(tmp_path)
    spawn_sibling(g, "rollback", CHILD)
    manifest = g.manifest.read_text()
    with pytest.raises(FileExistsError, match="rollback"):
        spawn_sibling(g, "rollback", CHILD)
    (tmp_path / "paging").mkdir()
    with pytest.raises(FileExistsError, match="paging"):
        spawn_sibling(g, "paging", CHILD)
    assert g.manifest.read_text() == manifest and _listing(tmp_path / "paging") == []


def test_a_mint_that_fails_while_making_leaves_nothing_beside_the_agent(tmp_path):
    g = _granted(tmp_path)
    before = _listing(tmp_path)
    with pytest.raises(Exception) as failed:
        spawn_sibling(g, "broken", ["bad=[Symptom: with a colon] ⇒ |X|"])
    assert not isinstance(failed.value, (PermissionError, FileExistsError)), "it failed while making, not at a refusal"
    assert _listing(tmp_path) == before


def test_the_mint_command_says_why_it_refuses_and_what_it_made(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    refused = CliRunner().invoke(main, ["gba", "mint", str(g.root), "rollback", *CHILD])
    assert refused.exit_code != 0 and "mint-grant" in refused.output
    q = tmp_path / "q.jsonl"
    rid = goldenreq.file_request("mint-grant", str(g.root), [], "mint", "triage", queue_path=q)
    goldenreq.accept(rid, "human:owner", queue_path=q)
    ok = CliRunner().invoke(main, ["gba", "mint", str(g.root), "rollback", *CHILD])
    assert ok.exit_code == 0, ok.output
    assert "to-rollback" in ok.output and (tmp_path / "rollback" / "gba.json").is_file()


def test_search_prints_the_file_the_read_tool_opens(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    out = CliRunner().invoke(main, ["gba", "search", str(g.root), "loop"]).output
    shown = [line.split("Read ", 1)[1].strip() for line in out.splitlines() if line.strip().startswith("Read ")]
    assert shown, out
    for path in shown:
        assert not path.startswith("/") and path.endswith("SKILL.md") and (g.root / path).is_file(), path


def test_check_names_a_body_edited_by_hand(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    node = g.skills_root / "0-triage" / "SKILL.md"
    node.write_text(node.read_text() + "\nA line nobody's source holds.\n")
    done = CliRunner().invoke(main, ["gba", "check", str(g.root)])
    assert done.exit_code == 1
    assert "1 edited bodies" in done.output and "edited_bodies: .claude/skills/0-triage/SKILL.md" in done.output


def test_the_default_rules_send_a_new_agent_through_the_mint_and_a_skill_through_the_read_tool(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    loop = (g.rules_dir / "01-bandit-loop.md").read_text()
    grow = (g.rules_dir / "04-self-expansion.md").read_text()
    assert "Read tool" in loop and "never with `cat`" in loop
    assert "gba mint" in grow and "never give it to yourself" in grow and "gba new" not in grow
    assert "goldenreq" not in grow, "a seated agent cannot run the gate, so its rules do not tell it to"


def test_nothing_an_agent_can_write_in_its_own_folder_is_a_grant(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    manifest = json.loads(g.manifest.read_text())
    manifest["_mint"] = {"by": "human:owner", "request": "gr-forged"}
    g.manifest.write_text(json.dumps(manifest, indent=2))
    (g.root / ".triage.mint-grant.json").write_text(json.dumps({"agent": "triage", "by": "x", "request": "y"}))
    (g.root / "kb" / ".triage.mint-grant.json").write_text(json.dumps({"agent": "triage", "by": "x", "request": "y"}))
    assert may_mint(g) is False
    with pytest.raises(PermissionError):
        spawn_sibling(g, "rollback", CHILD)


def test_a_grant_names_its_agent_and_who_gave_it(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    for bad in ('[1, 2]', '{"agent": "other", "by": "o", "request": "r"}', '{"agent": "triage", "by": "", "request": "r"}',
                '{"agent": "triage", "by": "o"}', 'not json'):
        grant_file(g.root).write_text(bad)
        assert may_mint(g) is False, bad
    grant_file(g.root).write_text('{"agent": "triage", "by": "human:o", "request": "gr-1"}')
    assert may_mint(g) is True


def test_a_request_names_who_asked_and_no_spelling_of_the_asker_accepts(tmp_path):
    g = make_gba("triage", tmp_path / "triage", atoms=ATOMS)
    q = tmp_path / "q.jsonl"
    for asker in ("", "  ", "human:", ":"):
        rid = goldenreq.file_request("mint-grant", str(g.root), [], "mint", asker, queue_path=q)
        with pytest.raises(ValueError, match="names who asked"):
            goldenreq.accept(rid, "owner", queue_path=q)
    rid = goldenreq.file_request("mint-grant", str(g.root), [], "mint", "Triage", queue_path=q)
    for same in ("triage", "human:TRIAGE", " model:triage "):
        with pytest.raises(ValueError, match="asked for it"):
            goldenreq.accept(rid, same, queue_path=q)
    assert may_mint(g) is False
    rel = goldenreq.file_request("mint-grant", "triage", [], "mint", "triage", queue_path=q)
    with pytest.raises(ValueError, match="absolute"):
        goldenreq.accept(rel, "owner", queue_path=q)
    assert may_mint(g) is False


def test_a_mint_refuses_a_name_with_no_letter_a_route_already_held_and_a_stale_grant(tmp_path):
    g = _granted(tmp_path)
    before = _listing(tmp_path)
    for blank in ("", "  ", "ÅÄ", "--"):
        with pytest.raises(ValueError, match="letter or a digit"):
            spawn_sibling(g, blank, CHILD)
    construct_into(g, "paging", ["to-rollback=[A] ⇒ |B|"])          # a chain already named as the route would be
    held = _listing(tmp_path)
    with pytest.raises(ValueError, match="already holds a skill named 'to-rollback'"):
        spawn_sibling(g, "rollback", CHILD)
    assert _listing(tmp_path) == held
    grant_file(tmp_path / "paging").write_text('{"agent": "paging", "by": "o", "request": "r"}')
    with pytest.raises(FileExistsError, match="mint-grant"):
        spawn_sibling(g, "paging", CHILD)                            # a sibling never inherits a grant left behind
    assert not (tmp_path / "paging").exists() and before


def test_a_mint_that_fails_after_the_sibling_is_made_removes_it_and_leaves_the_minter_as_it_was(tmp_path, monkeypatch):
    import chainaios.gba as gba_mod
    g = _granted(tmp_path)
    manifest, before = g.manifest.read_text(), _listing(tmp_path)
    real, calls = gba_mod._apply_tree, []

    def failing(agent, tree):
        calls.append(agent.root.name)
        if agent.root.name == "triage" and len([c for c in calls if c == "triage"]) == 1:
            real(agent, tree)                          # the route is written, then the rebuild is said to fail
            raise RuntimeError("the rebuild failed")
        return real(agent, tree)

    monkeypatch.setattr(gba_mod, "_apply_tree", failing)
    with pytest.raises(RuntimeError, match="the rebuild failed"):
        spawn_sibling(g, "rollback", CHILD)
    assert _listing(tmp_path) == before, "the sibling, its sources and the route's source are gone"
    assert json.loads(g.manifest.read_text()) == json.loads(manifest) and check_gba(g.root)["closed"] is True
    assert not (tmp_path / ".triage.src" / "routes" / "to-rollback").exists()


def test_the_mint_command_refuses_a_file_that_is_no_persona(tmp_path):
    g = _granted(tmp_path)
    bad = tmp_path / "p.json"
    bad.write_text('{"blurb": "no name, no moves"}')
    out = CliRunner().invoke(main, ["gba", "mint", str(g.root), "rollback", *CHILD, "--persona-json", str(bad)])
    assert out.exit_code == 2 and "is no persona" in out.output and not (tmp_path / "rollback").exists()
