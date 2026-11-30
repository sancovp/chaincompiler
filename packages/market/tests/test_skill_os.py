"""The Skill OS over a folder of skills: the usage log read, the dashboard written, the metadata checked."""
from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from ccmarket.cli import main
from ccmarket.dashboard import build_dashboard, dashboard_data
from ccmarket.metadata import check_metadata
from ccmarket.reports import mark_problem
from ccmarket.usage import never_used, read_usage, usage_counts

SKILL = "---\nname: {name}\ndescription: {description}\n---\n\nbody\n"


def _skill(root: Path, folder: str, name: str | None = None, description: str = "what it does") -> Path:
    d = root / folder
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(SKILL.format(name=name or folder, description=description))
    return d


def _log(path: Path, *uses: tuple[str, str]) -> None:
    path.write_text("".join(json.dumps({"at": f"2026-01-0{i + 1}T00:00:00", "skill": s, "session": sess}) + "\n"
                            for i, (s, sess) in enumerate(uses)) + "not json\n" + json.dumps({"skill": ""}) + "\n")


def test_usage_counts_each_skill_by_its_own_name(tmp_path):
    log = tmp_path / "usage.jsonl"
    _log(log, ("triage", "a"), ("chaincompiler:triage", "b"), ("0.1-triage", "b"), ("rollback", "a"))
    assert len(read_usage(log)) == 4                                   # the two lines that are no use are left out
    counts = usage_counts(log)
    assert [(c["skill"], c["uses"], c["sessions"]) for c in counts] == [("triage", 3, 2), ("rollback", 1, 1)]
    assert counts[0]["last"] == "2026-01-03T00:00:00"
    assert usage_counts(tmp_path / "absent.jsonl") == []


def test_only_a_trees_coordinate_is_left_off_a_name(tmp_path):
    log = tmp_path / "u.jsonl"
    _log(log, ("2024-review", "s1"), ("0.1-review", "s1"), ("0-root", "s2"))
    assert {e["skill"]: e["uses"] for e in usage_counts(log)} == {"2024-review": 1, "review": 1, "root": 1}


def test_the_dashboard_escapes_what_a_skill_or_a_report_says(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    skills = tmp_path / "skills"
    _skill(skills, "plain", description="<script>alert(1)</script> & more")
    log = tmp_path / "u.jsonl"
    _log(log, ("<b>bold</b>", "s1"))
    store = tmp_path / "reports.json"
    mark_problem(store, skill="<img src=x onerror=1>", expected="plain", happened="it said <script>x</script>")
    page = build_dashboard(skills, tmp_path / "page.html", usage=log, reports=store).read_text()
    assert "<script>" not in page and "<img src=x" not in page and "<b>bold</b>" not in page
    assert "&lt;script&gt;" in page


def test_the_metadata_gate_reads_windows_line_ends_and_a_closing_line_that_ends_the_file(tmp_path):
    for folder, text in (("crlf", "---\r\nname: crlf\r\ndescription: d\r\n---\r\n\r\nbody\r\n"),
                         ("bare", "---\nname: bare\ndescription: d\n---")):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "SKILL.md").write_text(text, newline="")
    assert check_metadata(tmp_path) == []


def test_never_used_names_the_skills_a_folder_holds_and_nobody_opened(tmp_path):
    for name in ("triage", "rollback", "postmortem"):
        _skill(tmp_path / "skills", name)
    log = tmp_path / "usage.jsonl"
    _log(log, ("triage", "a"))
    assert never_used(tmp_path / "skills", log) == ["postmortem", "rollback"]


def test_the_dashboard_shows_the_tree_its_uses_and_the_open_reports(tmp_path):
    skills = tmp_path / "skills"
    _skill(skills, "triage")
    _skill(skills, "rollback")
    log, reports = tmp_path / "usage.jsonl", tmp_path / "reports.json"
    _log(log, ("triage", "a"), ("triage", "b"))
    mark_problem(reports, skill="rollback", expected="used on a bad deploy", happened="it was not")
    data = dashboard_data(skills, usage=log, reports=reports)
    assert {(r["skill"], r["uses"], r["open_reports"]) for r in data["tree"]} == {("triage", 2, 0), ("rollback", 0, 1)}
    assert data["never_used"] == ["rollback"] and data["summary"]["open"] == 1
    page = build_dashboard(skills, tmp_path / "out" / "page.html", usage=log, reports=reports).read_text()
    assert "<script" not in page and "http" not in page                 # one file, nothing fetched, nothing run
    for shown in ("triage", "rollback", "it was not", "ccmarket mark-problem --skill rollback",
                  "ccmarket resolve r1"):
        assert shown in page


def test_the_dashboard_follows_a_materialized_trees_order(tmp_path):
    root = tmp_path / "tree"
    _skill(root / ".claude" / "skills", "0-root", name="0-root")
    _skill(root / "leaf" / ".claude" / "skills", "0.1-leaf", name="0.1-leaf")
    (root / "skilltree.json").write_text(json.dumps({"skilltree": {
        "name": "root", "coord": "0", "children": [{"name": "leaf", "coord": "0.1", "children": []}]}}))
    data = dashboard_data(root, usage=tmp_path / "none.jsonl", reports=tmp_path / "none.json")
    assert [(r["depth"], r["skill"]) for r in data["tree"]] == [(0, "root"), (1, "leaf")]


def test_the_metadata_gate_names_each_thing_a_skill_lacks(tmp_path):
    root = tmp_path / "skills"
    _skill(root, "good")
    assert check_metadata(root) == []
    _skill(root, "Bad_Name", name="Bad_Name")
    _skill(root, "renamed", name="something-else")
    _skill(root, "long", description="x" * 1025)
    (root / "broken").mkdir()
    (root / "broken" / "SKILL.md").write_text("---\nname: broken\ndescription: a: b: c\n---\n")
    (root / "empty").mkdir()
    (root / "empty" / "SKILL.md").write_text("---\nname: empty\n---\n")
    found = {(f["skill"].split("/")[0], f["finding"].split(":")[0].split(";")[0][:28]) for f in check_metadata(root)}
    assert {s for s, _ in found} == {"Bad_Name", "renamed", "long", "broken", "empty"}
    by = {f["skill"].split("/")[0]: f["finding"] for f in check_metadata(root)}
    assert "lowercase" in by["Bad_Name"] and "folder's name" in by["renamed"] and "1024" in by["long"]
    assert "does not parse" in by["broken"] and "no `description`" in by["empty"]


def test_a_stated_domain_must_be_the_trees_own(tmp_path):
    root = tmp_path / "tree"
    leaf = root / "leaf" / ".claude" / "skills" / "0.1-leaf"
    leaf.mkdir(parents=True)
    (leaf / "SKILL.md").write_text("---\nname: 0.1-leaf\ndescription: d\ndomain: elsewhere\nsubdomain: root\n---\n")
    (root / "skilltree.json").write_text(json.dumps({"skilltree": {
        "name": "root", "coord": "0", "children": [{"name": "leaf", "coord": "0.1", "children": []}]}}))
    findings = [f["finding"] for f in check_metadata(root)]
    assert findings == ["its domain 'elsewhere' is not its tree's root, 'root'"]


def test_the_commands_exit_one_on_a_finding_and_write_the_page(tmp_path):
    root = tmp_path / "skills"
    _skill(root, "good")
    run = CliRunner()
    assert run.invoke(main, ["check-metadata", str(root)]).exit_code == 0
    _skill(root, "renamed", name="other")
    bad = run.invoke(main, ["check-metadata", str(root)])
    assert bad.exit_code == 1 and "renamed/SKILL.md" in bad.output
    log = tmp_path / "usage.jsonl"
    _log(log, ("good", "a"))
    out = run.invoke(main, ["usage", "--usage", str(log), "--tree", str(root)])
    assert out.exit_code == 0 and "1  good" in out.output and "never used" in out.output
    page = tmp_path / "page.html"
    assert run.invoke(main, ["dashboard", str(root), "--out", str(page), "--usage", str(log),
                             "--reports", str(tmp_path / "r.json")]).exit_code == 0
    assert page.is_file()
