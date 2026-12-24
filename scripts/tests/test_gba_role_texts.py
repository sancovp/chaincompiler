"""Every committed GBA holds the persona texts its writer writes today, byte for byte (DESIGN.md §8).

Every rebuild of a GBA (`_apply_tree`) writes its role block, `CLAUDE.md`, and each branch lord's `CLAUDE.md`, and an
agent whose sources are gone is never rebuilt; so a change to the writer reaches a committed agent only when it is
written again, and until then Claude Code loads the old text into any session that reads into its folder. Every GBA
the git tree holding this repository tracks is read — every `gba.json`, the source home's whole tree where
ChainCompiler is one of its folders, the repository alone in a clone of it — and each of its persona texts is compared
with what `chainaios.gba.role_texts` gives from its own manifest and its materialized tree. A text that differs is
named with what to do. An agent under a folder whose `CLAUDE.md` says it is an archive, read and never edited, is what a
build made on its day: evidence, which is left as it stood."""
from __future__ import annotations

import subprocess
from pathlib import Path

from chainaios.gba import make_gba, role_texts
from corcc import Move, PersonaSpec

ROOT = Path(__file__).resolve().parents[2]
HOME = Path(subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                           check=True).stdout.strip())


ARCHIVE = "An archive, read and never edited"      # how a folder's `CLAUDE.md` says so


def archived(agent: Path, root: Path) -> bool:
    """Whether a folder above the agent, within `root`, is an archive: its `CLAUDE.md` holds a line that begins so, said of
    the folder itself. An index that says it of one child, and the agent's own `CLAUDE.md`, exempt nothing."""
    above = [p for p in agent.parents if p == root or root in p.parents]
    return any((p / "CLAUDE.md").is_file() and any(line.startswith(ARCHIVE) for line in
               (p / "CLAUDE.md").read_text(encoding="utf-8").splitlines()) for p in above)


def agents(root: Path) -> list[Path]:
    """Every GBA the git tree at `root` tracks, an archive's left out: the folder of each tracked `gba.json`."""
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", "gba.json", "*/gba.json"],
                            capture_output=True, text=True, check=True).stdout
    found = sorted((root / rel).parent for rel in filter(None, listed.split("\0")))
    return [a for a in found if not archived(a, root)]


def stale(root: Path) -> list[str]:
    """Each persona text of each GBA under `root` that is not, byte for byte, what its writer writes today."""
    out = []
    for agent in agents(root):
        for path, text in role_texts(agent).items():
            held = agent / path
            if not held.is_file() or held.read_text(encoding="utf-8") != text:
                out.append(f"{(held.relative_to(root)).as_posix()} is not what its writer writes today: write it "
                           "again — `chainaios.rebuild_gba` on the agent, or, its sources gone, the text "
                           "`chainaios.role_texts` gives for it")
    return out


def test_a_written_agent_passes_and_every_stale_text_is_named(tmp_path, monkeypatch):
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(tmp_path / "made-agents.json"))
    root = tmp_path / "tree"
    seat = PersonaSpec(name="Reviewer", blurb="review it", moves=(Move("Look", ()), Move("Say", ())))
    agent = make_gba("audit", root / "agent", atoms=["[Frame] ⇒ [Test] ⇒ |Close|"], seats=[seat]).root
    subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
    assert stale(root) == []
    lord = next(p for p in role_texts(agent) if p != "CLAUDE.md")
    fresh = {p: (agent / p).read_text(encoding="utf-8") for p in ("CLAUDE.md", lord)}
    plants = {
        "CLAUDE.md": "# AuditBandit\n\nYou are the **AuditBandit**, the base agent of this directory.\n",   # a role written as plain text, through no syntax
        lord: fresh[lord].replace("## Up", "## Back", 1),                    # every marker kept, a section edited
    }
    for path, text in plants.items():
        (agent / path).write_text(text, encoding="utf-8")
        found = stale(root)
        assert len(found) == 1 and found[0].startswith(f"agent/{path} "), path
        (agent / path).write_text(fresh[path], encoding="utf-8")
    assert stale(root) == []


def test_an_archives_agents_are_left_as_they_stood_and_no_other(tmp_path, monkeypatch):
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(tmp_path / "made-agents.json"))
    root = tmp_path / "tree"
    old, live = (make_gba("audit", root / where / "agent", atoms=["[Frame] ⇒ [Test] ⇒ |Close|"]).root
                 for where in ("kept/proof", "used"))
    for agent in (old, live):
        (agent / "CLAUDE.md").write_text(f"# An old role\n\n{ARCHIVE}: words of its own exempt no agent.\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
    (root / "CLAUDE.md").write_text(f"# the tree\n\n- `kept/` — {ARCHIVE}\n- `used/` — what runs\n", encoding="utf-8")
    assert len(stale(root)) == 2                                        # said of a child, by an index above both
    (root / "kept" / "CLAUDE.md").write_text(f"# kept\n\n{ARCHIVE}: what a build made.\n", encoding="utf-8")
    assert len(stale(root)) == 1 and stale(root)[0].startswith("used/agent/CLAUDE.md ")


def test_every_committed_agent_holds_what_its_writer_writes():
    found = agents(HOME)
    assert any(a.is_relative_to(ROOT / "personas") for a in found), "no GBA found under personas/"
    assert stale(HOME) == []
