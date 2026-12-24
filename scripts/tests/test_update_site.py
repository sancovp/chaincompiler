"""The site's generator (`scripts/update_site.py`), held to the board it writes (`DESIGN.md` §17): a row per phase and
per version, each step's cell empty or what shows it, and a phase whose status and evidence disagree refused by its id.
Run from the repository root: `python3 -m pytest scripts/tests`."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import update_site as us  # noqa: E402

ROADMAP = json.loads((REPO / "roadmap.json").read_text(encoding="utf-8"))
MADE = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def test_a_phase_is_a_row_of_what_shows_each_step_it_has_reached():
    planned = {"id": "P1", "status": "planned"}
    started = {"id": "P2", "status": "in_progress", "shown": {"in_progress": "git:abc"}}
    done = {"id": "P3", "status": "done", "version": "1.2.0", "shown": {"in_progress": "git:abc", "done": "a.py#test_a"}}
    assert us.phase_row(planned) == "| P1 | `../../roadmap.json` |  |  | RELEASE |"
    assert us.phase_row(started) == "| P2 | `../../roadmap.json` | `git:abc` |  | RELEASE |"
    assert us.phase_row(done) == "| P3 | `../../roadmap.json` | `git:abc` | `a.py#test_a` | RELEASE · V1.2.0 |"


@pytest.mark.parametrize("phase", [
    {"id": "P7", "status": "done", "shown": {"in_progress": "git:abc"}},                 # done with nothing to show it
    {"id": "P7", "status": "done", "shown": {"in_progress": "git:abc", "done": ""}},
    {"id": "P7", "status": "in_progress"},
    {"id": "P7", "status": "planned", "shown": {"in_progress": "git:abc"}},              # shown further than it stands
])
def test_a_phase_whose_status_and_evidence_disagree_is_refused_by_its_id(phase):
    with pytest.raises(SystemExit, match="P7 is"):
        us.phase_row(phase)


def test_a_version_is_made_once_the_plugins_version_reaches_it_compared_as_numbers():
    assert us.version_row({"version": "0.9.0", "released": "r.md#0.9.0"}, "0.10.0") == (
        "| V0.9.0 | `../../.claude-plugin/plugin.json` | `r.md#0.9.0` |")
    assert us.version_row({"version": "0.10.0"}, "0.9.0") == "| V0.10.0 |  |  |"


def test_every_id_on_the_board_is_in_the_design_s_registry_and_the_board_is_what_the_roadmap_gives():
    board = us.render_board(ROADMAP, MADE)
    assert (REPO / ".claude" / "rules" / "chaincompiler_states.md").read_text(encoding="utf-8") == board
    registry = (REPO / "design" / "ids.md").read_text(encoding="utf-8")
    ids = [p["id"] for p in ROADMAP["phases"]] + [f"V{v['version']}" for v in ROADMAP["versions"]]
    assert all(f"| **{i}** |" in registry and f"\n| {i} |" in board for i in ids)
    versions = {v["version"] for v in ROADMAP["versions"]}
    assert all(p.get("version") in versions | {None} for p in ROADMAP["phases"])


def test_what_only_the_board_reads_stays_out_of_the_site():
    site = json.loads((REPO / "site" / "data.json").read_text(encoding="utf-8"))
    assert "versions" not in site and not any({"shown", "version"} & set(p) for p in site["phases"])


def test_the_readmes_roadmap_names_every_phase_with_where_it_stands():
    root = Path(__file__).resolve().parents[2]
    readme = (root / "README.md").read_text(encoding="utf-8")
    named = readme[readme.index("\n## Roadmap"):readme.index("\n## The stack")]
    for phase in json.loads((root / "roadmap.json").read_text(encoding="utf-8"))["phases"]:
        assert f"**{phase['id']} " in named, f"the README's roadmap lacks {phase['id']}"
        if phase["status"] == "done":
            assert "`✓`" in named.split(f"**{phase['id']} ", 1)[1].split("·", 1)[0], phase["id"]
