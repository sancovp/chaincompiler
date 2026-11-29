"""The `ccmarket` command: reports filed, listed and closed; a registry published to, searched, validated, promoted."""
from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from ccmarket.cli import main


def test_reports_are_filed_listed_and_closed(tmp_path: Path):
    rp, run = str(tmp_path / "reports.json"), CliRunner().invoke
    assert run(main, ["report-missed", "--needed", "a csv skill", "--happened", "wrote it by hand",
                      "--reports", rp]).exit_code == 0
    assert run(main, ["mark-problem", "--skill", "deploy", "--expected", "used", "--happened", "skipped",
                      "--reports", rp]).exit_code == 0
    out = run(main, ["reports", "--reports", rp]).output
    assert "2 open / 2 total" in out and "a csv skill" in out and "deploy" in out
    assert run(main, ["resolve", "r1", "--resolution", "made the skill", "--reports", rp]).exit_code == 0
    assert "1 open / 2 total" in run(main, ["reports", "--reports", rp]).output
    assert run(main, ["resolve", "r9", "--resolution", "x", "--reports", rp]).exit_code == 1


def test_a_registry_is_published_to_searched_validated_and_promoted(tmp_path: Path):
    reg, run = str(tmp_path / "registry.json"), CliRunner().invoke
    assert run(main, ["registry", "publish", reg, "my-agent", str(tmp_path / "agent"), "--kind", "aios",
                      "--tag", "writing"]).exit_code == 0
    assert run(main, ["registry", "publish", reg, "x", str(tmp_path / "x"), "--kind", "widget"]).exit_code == 1
    assert run(main, ["registry", "validate", reg]).exit_code == 0
    assert [e["name"] for e in json.loads(run(main, ["registry", "search", reg, "writing"]).output)] == ["my-agent"]
    assert run(main, ["registry", "promote", reg, "my-agent"]).exit_code == 0
    assert json.loads(run(main, ["registry", "search", reg, "--min-trust", "verified"]).output)[0]["trust"] == "verified"
    assert run(main, ["registry", "promote", reg, "absent"]).exit_code == 1
