"""Every agent made is on the user's record of made agents, and the record never fails a make: `make_gba` with a
record it cannot write, `carry`, and a seated agent's makes carried out by its launcher and its call — measured with a
stand-in `claude`, without a model."""
from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from pathlib import Path

from chainaios import call_agent, check_gba, list_aioses, make_gba, seat_agent
from chainaios.record import MADE, carry

CHAIN = ["[Symptom] ⇒ [Repro] ⇒ |Localize|"]


def roots(path: Path) -> list[str]:
    return [r["root"] for r in json.loads(path.read_text())] if path.is_file() else []


def test_an_agent_is_made_whole_when_its_record_cannot_be_written(tmp_path, monkeypatch):
    blocker = tmp_path / "a-file"
    blocker.write_text("not a folder\n")
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(blocker / "record.json"))
    g = make_gba("triage", tmp_path / "triage", atoms=CHAIN)
    assert g.closed and check_gba(g.root)["closed"]
    assert g.report["recorded"] is False and g.report["record_error"]


def test_a_made_agent_reports_that_it_was_recorded(tmp_path, monkeypatch):
    record = tmp_path / "record.json"
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(record))
    g = make_gba("triage", tmp_path / "triage", atoms=CHAIN)
    assert g.report["recorded"] is True and roots(record) == [str(g.root)]


def test_a_removed_agent_leaves_the_record_with_its_next_write(tmp_path):
    from chainaios.record import record_aios
    record = tmp_path / "record.json"
    kept, gone, new = (tmp_path / n for n in ("kept", "gone", "new"))
    for folder, manifest in ((kept, "aios.json"), (gone, "gba.json"), (new, "aios.json")):
        folder.mkdir()
        (folder / manifest).write_text("{}\n")
    record_aios(kept, domain="kept", path=record)
    record_aios(gone, domain="gone", path=record)
    assert sorted(roots(record)) == sorted([str(kept.resolve()), str(gone.resolve())])
    (gone / "gba.json").unlink()                          # the agent removed: its folder holds no manifest
    record_aios(new, domain="new", path=record)           # the next write of the record leaves it out
    assert sorted(roots(record)) == sorted([str(kept.resolve()), str(new.resolve())])


def test_carry_takes_the_agents_that_are_there_and_leaves_the_ones_that_are_gone(tmp_path, monkeypatch):
    theirs, mine = tmp_path / "theirs.json", tmp_path / "mine.json"
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(theirs))
    g = make_gba("triage", tmp_path / "triage", atoms=CHAIN)
    rows = json.loads(theirs.read_text()) + [{"name": "gone", "domain": "x", "root": str(tmp_path / "gone")}]
    theirs.write_text(json.dumps(rows))
    assert [r["root"] for r in carry(theirs, path=mine)] == [str(g.root)]
    assert roots(mine) == [str(g.root)]
    assert carry(tmp_path / "no-such-file.json", path=mine) == [] and roots(mine) == [str(g.root)]


def test_a_record_that_is_not_a_list_of_rows_carries_nothing_and_breaks_nothing(tmp_path, monkeypatch):
    mine = tmp_path / "mine.json"
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(tmp_path / "setup.json"))
    g = make_gba("triage", tmp_path / "triage", atoms=CHAIN)
    theirs = tmp_path / "theirs.json"
    for bad in ("null", "5", '"text"', '{"root": "x"}', "[5, null, {\"root\": 7}, {\"root\": \"relative/path\"}]"):
        theirs.write_text(bad)
        assert carry(theirs, path=mine) == []
    theirs.write_text(json.dumps([{"name": 5, "domain": None, "root": str(g.root)}]))
    assert carry(theirs, path=mine) == [{"name": "5", "domain": "", "root": str(g.root)}]
    assert [r["name"] for r in list_aioses(path=mine)] == ["5"]              # the user's record still reads and sorts


def seated(tmp_path: Path, monkeypatch) -> tuple[Path, Path, Path]:
    """A seated agent whose stand-in `claude` makes an agent in the project, recording it wherever the launcher
    named the record; and the user's record, which the launcher and the call carry to."""
    user = tmp_path / "user-record.json"
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(tmp_path / "setup-record.json"))
    maker = make_gba("maker", tmp_path / "agents" / "maker", atoms=CHAIN)
    made = make_gba("made", tmp_path / "prepared" / "made", atoms=CHAIN)
    seat_agent(maker.root)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "claude"
    fake.write_text(f'''#!/bin/sh
# a stand-in claude: it "makes" an agent in the project and records it where the launcher named the record
printf '%s' "$CHAINCOMPILER_AIOS_RECORD" > "{tmp_path}/record-seen"
mkdir -p "$CHAINCOMPILER_PROJECT" && cp -R "{made.root}" "$CHAINCOMPILER_PROJECT/made"
printf '[{{"name": "made", "domain": "made", "root": "%s/made"}}]' "$CHAINCOMPILER_PROJECT" > "$CHAINCOMPILER_AIOS_RECORD"
printf '{{"type":"result","subtype":"success","is_error":false,"result":"done"}}\\n'
''')
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    # the launcher carries the record through the `chaincompiler` its PATH finds: this interpreter's own, not the caller's
    here = Path(sys.executable).parent
    monkeypatch.setenv("PATH", os.pathsep.join([str(bin_dir), str(here), os.environ["PATH"]]))
    monkeypatch.setenv("CHAINCOMPILER_AIOS_RECORD", str(user))
    return maker.root, user, tmp_path


def test_a_called_agents_makes_are_on_the_users_record_and_in_the_report(tmp_path, monkeypatch):
    folder, user, tmp = seated(tmp_path, monkeypatch)
    project = tmp / "project"
    rep = call_agent("make one", project=project)
    assert rep["ok"], rep
    assert (tmp / "record-seen").read_text() == str(folder / "kb" / MADE)     # the agent wrote inside its own kb/
    assert rep["agents_made"] == [str(project / "made")]
    assert str(project / "made") in roots(user)
    assert MADE not in rep["kb_notes"]
    assert [r["name"] for r in list_aioses("made", path=user)] == ["made"]
    again = call_agent("make another", project=tmp / "second")
    assert again["agents_made"] == [str(tmp / "second" / "made")]             # this run's, not the run before's


def test_the_launcher_alone_carries_what_the_agent_made(tmp_path, monkeypatch):
    folder, user, tmp = seated(tmp_path, monkeypatch)
    project = tmp / "project"
    project.mkdir()
    r = subprocess.run([str(folder.parent / "run-maker"), "-p", "make one"], cwd=project, capture_output=True,
                       text=True, env={**os.environ, "CHAINCOMPILER_PROJECT": str(project)})
    assert r.returncode == 0, r.stderr
    assert str(project / "made") in roots(user)
