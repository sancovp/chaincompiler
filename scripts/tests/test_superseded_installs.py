"""The editable installs a checkout no longer builds are named, and nothing else is (DESIGN.md §18)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import superseded_installs as si_  # noqa: E402


class Dist:
    def __init__(self, name: str, direct_url: dict | None):
        self.metadata = {"Name": name}
        self._raw = json.dumps(direct_url) if direct_url is not None else None

    def read_text(self, name: str):
        return self._raw if name == "direct_url.json" else None


def editable(path: Path) -> dict:
    return {"url": path.as_uri(), "dir_info": {"editable": True}}


def a_checkout(tmp: Path) -> Path:
    root = tmp / "chaincompiler"
    (root / "packages" / "chainaios").mkdir(parents=True)
    (root / "install.sh").write_text("#!/bin/sh\n")
    for folder, name in (("accc", "chaincompiler-accc"), ("chainaios", "chainaios")):
        (root / "packages" / folder).mkdir(exist_ok=True)
        (root / "packages" / folder / "pyproject.toml").write_text(f'[project]\nname = "{name}"\n')
    return root


def test_an_old_name_beside_its_rename_and_a_package_gone_are_named(tmp_path: Path):
    root = a_checkout(tmp_path)
    dists = [Dist("chaincompiler-accc", editable(root / "packages" / "accc")),
             Dist("accc", editable(root / "packages" / "accc")),               # the name before the rename
             Dist("framework", editable(root / "packages" / "framework")),     # a package the checkout no longer has
             Dist("chainaios", editable(root / "packages" / "chainaios"))]
    assert si_.superseded(dists) == ["accc", "framework"]


def test_nothing_installed_from_elsewhere_is_named(tmp_path: Path):
    root = a_checkout(tmp_path)
    other = tmp_path / "someone-else" / "packages" / "si"
    other.mkdir(parents=True)
    dists = [Dist("si", editable(other)),                                       # not a ChainCompiler checkout
             Dist("archetype", {"url": "https://example.org/archetype.tar.gz", "archive_info": {}}),
             Dist("numpy", None),                                               # installed from an index
             Dist("chaincompiler-accc", editable(root / "packages" / "accc"))]
    assert si_.superseded(dists) == []


def test_a_build_file_read_as_toml_names_no_live_package(tmp_path: Path):
    """The name each build file declares under [project], however it is written, is the name the checkout builds."""
    for build in ("[project]\nname = 'chainaios'\n",                                  # single quotes
                  "[tool.x]\nname = \"other\"\n[project]\nname = \"chainaios\"\n",      # a table above [project]
                  "[project]\n  name = \"chainaios\"\n",                               # indented
                  "[project]\nname=\"chainaios\"\n"):
        root = a_checkout(tmp_path / str(abs(hash(build))))
        (root / "packages" / "chainaios" / "pyproject.toml").write_text(build)
        dists = [Dist("chainaios", editable(root / "packages" / "chainaios"))]
        assert si_.superseded(dists) == [], build


def test_a_checkout_whose_names_cannot_all_be_read_names_nothing(tmp_path: Path):
    root = a_checkout(tmp_path)
    (root / "packages" / "chainaios" / "pyproject.toml").unlink()                       # a folder with no build file
    (root / "packages" / ".pytest_cache").mkdir()                                        # a tool's folder is no package
    dists = [Dist("chainaios", editable(root / "packages" / "chainaios")),
             Dist("accc", editable(root / "packages" / "accc"))]
    assert si_.superseded(dists) == []


def test_a_direct_url_that_is_no_object_is_passed_over(tmp_path: Path):
    """A `direct_url.json` that parses to something other than an object names nothing and stops nothing."""
    root = a_checkout(tmp_path)
    (root / "packages" / "gone").mkdir()
    for raw in ([editable(root / "packages" / "gone")], "a string", 3, None):
        d = Dist("old-name", None)
        d._raw = json.dumps(raw)
        assert si_.superseded([d]) == [], raw
