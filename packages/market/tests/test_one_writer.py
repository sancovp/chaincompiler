"""The reports queue and the registry under several programs at once: no row lost, no id shared, never a half-written
file, and nothing left beside them."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

from ccmarket import list_reports, report_missed, resolve
from ccmarket.onewriter import one_writer, write_whole


def together(path: Path, go: str, writers: int = 4) -> list:
    """Run `go` in several programs at once, each given the path and its own number; what a reader found meanwhile."""
    running = [subprocess.Popen([sys.executable, "-c", go, str(path), str(i)]) for i in range(writers)]
    seen = []
    while any(w.poll() is None for w in running):
        if path.exists():
            seen.append(json.loads(path.read_text(encoding="utf-8")))       # a part of a file would raise here
    assert [w.returncode for w in running] == [0] * writers
    return seen


def test_programs_filing_at_the_same_time_lose_no_report_and_share_no_id(tmp_path):
    queue = tmp_path / "reports.json"
    seen = together(queue, "import sys; from ccmarket import report_missed\n"
                           "for n in range(20): report_missed(sys.argv[1], needed=f'{sys.argv[2]}-{n}', happened='x')")
    rows = list_reports(queue)
    assert {r["needed"] for r in rows} == {f"{i}-{n}" for i in range(4) for n in range(20)}
    assert len({r["id"] for r in rows}) == 80
    assert [len(s) for s in seen] == sorted(len(s) for s in seen)
    assert [p.name for p in tmp_path.iterdir()] == ["reports.json"]


def test_a_report_closed_while_others_are_filed_stays_closed(tmp_path):
    queue = tmp_path / "reports.json"
    for n in range(10):
        report_missed(queue, needed=f"old-{n}", happened="x")
    together(queue, "import sys; from ccmarket import report_missed, resolve\n"
                    "for n in range(10):\n"
                    "    if sys.argv[2] == '0': resolve(sys.argv[1], f'r{n + 1}', resolution='made')\n"
                    "    else: report_missed(sys.argv[1], needed='new', happened='x')")
    assert len(list_reports(queue)) == 30 and len(list_reports(queue, status="resolved")) == 10


def test_an_id_is_never_given_twice_when_a_row_was_taken_out(tmp_path):
    queue = tmp_path / "reports.json"
    for n in range(3):
        report_missed(queue, needed=str(n), happened="x")
    queue.write_text(json.dumps([r for r in json.loads(queue.read_text()) if r["id"] != "r1"]))
    assert report_missed(queue, needed="4", happened="x")["id"] == "r4"
    assert resolve(queue, "r3", resolution="made")["needed"] == "2"


def test_programs_publishing_at_the_same_time_lose_no_entry(tmp_path):
    registry = tmp_path / "registry.json"
    together(registry, "import sys; from ccmarket import publish\n"
                       "for n in range(15): publish(sys.argv[1], f'{sys.argv[2]}-{n}', 'x')")
    names = [e["name"] for e in json.loads(registry.read_text())["entries"]]
    assert sorted(names) == sorted(f"{i}-{n}" for i in range(4) for n in range(15))
    assert [p.name for p in tmp_path.iterdir()] == ["registry.json"]


def test_a_write_that_fails_leaves_the_file_as_it_was_and_frees_the_lock(tmp_path):
    path = tmp_path / "held.json"
    write_whole(path, ["kept"])
    path.chmod(0o640)
    with pytest.raises(TypeError):
        with one_writer(path):
            write_whole(path, [object()])
    with one_writer(path):                      # would wait for ever had the failure kept it
        write_whole(path, ["kept", "added"])
    assert json.loads(path.read_text()) == ["kept", "added"] and path.stat().st_mode & 0o777 == 0o640


def test_a_folder_another_program_keeps_locked_is_refused_in_time_and_nothing_written(tmp_path, monkeypatch):
    monkeypatch.setattr("ccmarket.onewriter.WAIT", 0.2)
    with one_writer(tmp_path / "queue.json"):
        with pytest.raises(TimeoutError, match="locked"):
            report_missed(tmp_path / "queue.json", needed="x", happened="y")
    assert not (tmp_path / "queue.json").exists()
    assert report_missed(tmp_path / "queue.json", needed="x", happened="y")["id"] == "r1"


def test_a_file_behind_a_link_is_written_where_it_lies(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    (tmp_path / "queue.json").symlink_to(real / "queue.json")
    report_missed(tmp_path / "queue.json", needed="x", happened="y")
    assert (tmp_path / "queue.json").is_symlink() and len(json.loads((real / "queue.json").read_text())) == 1
