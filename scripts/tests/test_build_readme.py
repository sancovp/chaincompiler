"""The README's words live in `REFERENCE.md` and `CHANGELOG.md`, and it is made from them (`DESIGN.md` §17): the day a page drawn from the
design takes its place, nobody loses one."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
from build_readme import readme                                    # noqa: E402
from update_site import changelog_file, parse_changelog            # noqa: E402

THREE = ("REFERENCE.md", "CHANGELOG.md", "README.md")


def said(name: str) -> str:
    return (REPO / name).read_text(encoding="utf-8")


def tree(at: Path) -> Path:
    (at / "scripts").mkdir()
    for name in THREE:
        shutil.copy2(REPO / name, at / name)
    shutil.copy2(REPO / "scripts" / "build_readme.py", at / "scripts")
    return at


def check(root: Path) -> int:
    return subprocess.run([sys.executable, str(root / "scripts" / "build_readme.py"), "--check"], capture_output=True).returncode


def test_the_readme_is_what_its_two_homes_make():
    assert said("README.md") == readme()


def test_every_line_of_the_readme_has_a_home():
    homes = {*said("REFERENCE.md").splitlines(), *said("CHANGELOG.md").splitlines()}
    lines = [line for line in said("README.md").splitlines() if line.strip()]
    assert len([line for line in lines if re.match(r"#{1,3} ", line)]) > 100
    assert [line for line in lines if line not in homes and line != "## Changelog"] == []


def test_a_readme_changed_by_hand_and_one_left_behind_are_refused(tmp_path):
    root = tree(tmp_path)
    assert check(root) == 0
    for name in THREE:
        was = (root / name).read_text(encoding="utf-8")
        (root / name).write_text(was + "\nmore\n", encoding="utf-8")
        assert check(root) == 1, name
        (root / name).write_text(was, encoding="utf-8")


def test_the_history_is_read_in_the_readme_where_the_changelog_is_the_publishers(tmp_path):
    root = tree(tmp_path)
    versions = [e["version"] for e in parse_changelog(changelog_file(root).read_text(encoding="utf-8"))]
    assert changelog_file(root).name == "CHANGELOG.md" and versions[-1] != versions[0]
    (root / "CHANGELOG.md").write_text("# Changelog\n\n## b108d5a4d0 — 2026-11-13\n\n- Published from monorepo.\n", encoding="utf-8")
    assert changelog_file(root).name == "README.md"
    assert [e["version"] for e in parse_changelog(changelog_file(root).read_text(encoding="utf-8"))] == versions


def test_an_argument_it_does_not_know_writes_nothing(tmp_path):
    root = tree(tmp_path)
    (root / "README.md").write_text("mine")
    for args in (["--chek"], ["--check", "x"]):
        no = subprocess.run([sys.executable, str(root / "scripts" / "build_readme.py"), *args], capture_output=True, text=True)
        assert no.returncode == 2 and args[-1] in no.stderr and (root / "README.md").read_text() == "mine"
