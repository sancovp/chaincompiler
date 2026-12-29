"""The site's generator (`scripts/update_site.py`, `DESIGN.md` §17): a phase whose status and evidence disagree refused by
its id, what shows a step kept out of the site, and the board left alone, since it is written by hand.
Run from the repository root: `python3 -m pytest scripts/tests`."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import update_site as us  # noqa: E402

ROADMAP = json.loads((REPO / "roadmap.json").read_text(encoding="utf-8"))
BOARD = Path(".claude/rules/chaincompiler_states.md")
at_home = pytest.mark.skipif(not (REPO / BOARD).is_file(), reason="the board stays in the source home and is not published")


def test_a_point_of_the_changelog_is_told_whole():
    readme = ("## Changelog\n\n### v2 — today\n\nAn opening.\n\n- One that goes\n  on (and\n  ends).\n  - Its part,\n    with code:\n\n    ```bash\n    - no point\n    ```\n\n"
              "    and after it.\n\nNo point's words.\n\n### v1 — before\n\n- Short.\n\n## Next\n- not one\n")
    assert [e["changes"] for e in us.parse_changelog(readme)] == [["One that goes on (and ends).", "Its part, with code: and after it."], ["Short."]]


@pytest.mark.parametrize("phase", [
    {"id": "P1", "status": "planned"},
    {"id": "P2", "status": "in_progress", "shown": {"in_progress": "git:abc"}},
    {"id": "P3", "status": "done", "shown": {"in_progress": "git:abc", "done": "a.py#test_a"}},
])
def test_a_phase_whose_status_and_evidence_agree_goes_by(phase):
    assert us.phase_drift(phase) is None


@pytest.mark.parametrize("phase", [
    {"id": "P7", "status": "done", "shown": {"in_progress": "git:abc"}},                 # done with nothing to show it
    {"id": "P7", "status": "done", "shown": {"in_progress": "git:abc", "done": ""}},
    {"id": "P7", "status": "in_progress"},
    {"id": "P7", "status": "planned", "shown": {"in_progress": "git:abc"}},              # shown further than it stands
])
def test_a_phase_whose_status_and_evidence_disagree_is_named_by_its_id(phase):
    assert "P7 is" in us.phase_drift(phase).replace("`", "")


def copy_of_what_it_reads(to: Path) -> Path:
    """A repository of the generator's own inputs, and the board beside them where there is one."""
    for rel in ("scripts/update_site.py", "roadmap.json", "README.md", "CHANGELOG.md", str(BOARD)):
        if (REPO / rel).is_file():
            (to / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / rel, to / rel)
    return to


@at_home
def test_a_run_leaves_the_board_as_it_stands(tmp_path):
    at = copy_of_what_it_reads(tmp_path)
    ran = subprocess.run([sys.executable, "scripts/update_site.py"], cwd=at, capture_output=True, text=True)
    assert ran.returncode == 0, ran.stderr
    assert (at / BOARD).read_bytes() == (REPO / BOARD).read_bytes()


def test_a_run_over_a_phase_that_disagrees_writes_nothing(tmp_path):
    at = copy_of_what_it_reads(tmp_path)
    (at / "roadmap.json").write_text(json.dumps({**ROADMAP, "phases": [{"id": "P7", "status": "done"}]}), encoding="utf-8")
    ran = subprocess.run([sys.executable, "scripts/update_site.py"], cwd=at, capture_output=True, text=True)
    assert ran.returncode == 1 and "P7" in ran.stderr and not (at / "site").exists()


@at_home
def test_every_phase_and_version_on_the_board_is_in_the_design_s_registry():
    registry = (REPO / "design" / "ids.md").read_text(encoding="utf-8")
    standing = re.findall(r"(?<![\w.])(?:P\d+|V\d+\.\d+\.\d+)(?![\w.])", (REPO / BOARD).read_text(encoding="utf-8"))
    assert standing and [i for i in standing if f"| **{i}** |" not in registry] == []


def test_what_shows_a_step_stays_out_of_the_site():
    site = json.loads((REPO / "site" / "data.json").read_text(encoding="utf-8"))
    assert "versions" not in site and not any({"shown", "version"} & set(p) for p in site["phases"])


def test_the_readmes_roadmap_names_every_phase_with_where_it_stands():
    readme = (REPO / "REFERENCE.md").read_text(encoding="utf-8")
    named = readme[readme.index("\n## Roadmap"):readme.index("\n## The stack")]
    for phase in ROADMAP["phases"]:
        assert f"**{phase['id']} " in named, f"the README's roadmap lacks {phase['id']}"
        if phase["status"] == "done":
            assert "`✓`" in named.split(f"**{phase['id']} ", 1)[1].split("·", 1)[0], phase["id"]
