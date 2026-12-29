"""The version gate's planted refusals (`scripts/check_versions.py`, DESIGN.md §16 · §18).

A copy of the tree passes; each copy planting ONE defect fails with exit 1, naming the place. Run from the repository
root: `python3 -m pytest scripts/tests`.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
GATE = REPO / "scripts" / "check_versions.py"
SKIP = shutil.ignore_patterns(".git", "site", "assets", "examples", "__pycache__", "*.egg-info", ".index.db",
                              "node_modules", "dist", "build", ".pytest_cache", "*.db")


def gate(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(GATE), "--root", str(root)], capture_output=True, text=True)


@pytest.fixture()
def tree(tmp_path: Path) -> Path:
    root = tmp_path / "chaincompiler"
    root.mkdir()
    for name in ("CHANGELOG.md", "run.py", ".mcp.json", "LICENSE", "registry.json"):
        shutil.copy2(REPO / name, root / name)
    for d in ("packages", "skills", ".claude-plugin", "personas", "server"):
        shutil.copytree(REPO / d, root / d, ignore=SKIP, symlinks=True)
    (root / ".claude" / "skills").mkdir(parents=True)
    return root


def sub(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, f"the plant's anchor {old!r} is not in {path}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def release(root: Path) -> str:
    return re.search(r"^### v(\S+)", (root / "CHANGELOG.md").read_text(encoding="utf-8"), re.M).group(1)


def refused(root: Path, *names: str) -> str:
    r = gate(root)
    assert r.returncode == 1, r.stdout + r.stderr
    for n in names:
        assert n in r.stdout, f"{n!r} not named in:\n{r.stdout}"
    return r.stdout


def test_the_tree_passes(tree):
    r = gate(tree)
    assert r.returncode == 0, r.stdout + r.stderr


def test_a_package_version_that_differs_is_refused(tree):
    v = release(tree)
    sub(tree / "packages/goldenreq/pyproject.toml", f'version = "{v}"', 'version = "9.9.9"')
    refused(tree, "packages/goldenreq/pyproject.toml", "version '9.9.9'")


def test_a_dunder_version_that_differs_is_refused(tree):
    v = release(tree)
    sub(tree / "packages/sccc/src/sccc/__init__.py", f'__version__ = "{v}"', '__version__ = "9.9.9"')
    refused(tree, "packages/sccc/src/sccc/__init__.py", "__version__ '9.9.9'")


def test_a_plugin_manifest_that_differs_is_refused(tree):
    v = release(tree)
    sub(tree / ".claude-plugin/plugin.json", f'"version": "{v}"', '"version": "9.9.9"')
    refused(tree, ".claude-plugin/plugin.json")


def test_a_marketplace_entry_that_differs_is_refused(tree):
    v = release(tree)
    sub(tree / ".claude-plugin/marketplace.json", f'"version": "{v}"', '"version": "9.9.9"')
    refused(tree, ".claude-plugin/marketplace.json")


def test_a_sibling_not_pinned_exactly_is_refused(tree):
    v = release(tree)
    sub(tree / "packages/personapack/pyproject.toml", f'"personacc=={v}"', '"personacc"')
    refused(tree, "packages/personapack/pyproject.toml", "'personacc' is not pinned")


def test_an_extra_sibling_not_pinned_exactly_is_refused(tree):
    v = release(tree)
    sub(tree / "packages/glyphsteer/pyproject.toml", f'"chaincompiler=={v}"', '"chaincompiler>=0.1"')
    refused(tree, "packages/glyphsteer/pyproject.toml", "(extra grammar)")


def test_an_outside_dependency_without_its_lower_bound_is_refused(tree):
    sub(tree / "packages/market/pyproject.toml", '"agent-skilltree>=1.7.3"', '"agent-skilltree"')
    refused(tree, "packages/market/pyproject.toml", "lower bound >=1.7.3")


def test_a_build_file_requiring_an_ape_older_than_its_persona_template_is_refused(tree):
    # the base imports APE, and every persona text renders through APE 0.3.0's persona template (DESIGN.md §6 · §18)
    sub(tree / "packages/chaincompiler/pyproject.toml", '"agent-prompt-engineering>=0.3.0"',
        '"agent-prompt-engineering>=0.2.1"')
    refused(tree, "packages/chaincompiler/pyproject.toml", "lower bound >=0.3.0")


def test_a_build_file_without_its_readme_is_refused(tree):
    sub(tree / "packages/sccc/pyproject.toml", 'readme = "README.md"\n', "")
    refused(tree, "packages/sccc/pyproject.toml", "does not declare its folder's README.md")


def test_a_build_file_without_the_license_is_refused(tree):
    sub(tree / "packages/goldenreq/pyproject.toml", 'license = "MIT"', 'license = "Apache-2.0"')
    refused(tree, "packages/goldenreq/pyproject.toml", "license 'Apache-2.0' is not the repository's 'MIT'")


def test_a_setuptools_too_old_for_the_license_is_refused(tree):
    sub(tree / "packages/rulecatcher/pyproject.toml", '"setuptools>=77"', '"setuptools>=61.0"')
    refused(tree, "packages/rulecatcher/pyproject.toml", "is not >=77")


def test_an_undeclared_import_is_refused(tree):
    src = tree / "packages/goldenreq/src/goldenreq/__init__.py"
    src.write_text("import numpy\n" + src.read_text(encoding="utf-8"), encoding="utf-8")
    refused(tree, "packages/goldenreq/src/goldenreq/__init__.py", "does not declare numpy")


def test_a_server_pinned_to_a_version_is_refused(tree):
    # PyPI may not hold it yet: the server is the plugin's own package
    sub(tree / ".mcp.json", '"chaincompiler-si"', f'"chaincompiler-si=={release(tree)}"')
    refused(tree, ".mcp.json")


def test_a_server_launched_straight_through_uvx_is_refused(tree):
    # the launch Claude Code times out on a fresh machine: no launcher answering first
    v = release(tree)
    (tree / ".mcp.json").write_text(json.dumps({"mcpServers": {"self-interpreter": {
        "command": "uvx", "args": ["--from", f"chaincompiler-si=={v}", "si-server"]}}}))
    refused(tree, ".mcp.json", "does not launch as uv tool run")


@pytest.mark.parametrize("part", ["server/tools.json", "server/protocol_versions.json", "run.py"])
def test_a_plugin_without_its_server_launcher_is_refused(tree, part):
    (tree / part).unlink()
    refused(tree, part, "launcher is missing")


def test_set_version_moves_the_stored_server_version_and_nothing_else_in_it(tree):
    sys.path.insert(0, str(REPO / "scripts"))
    from set_version import set_version
    init = tree / "server" / "initialize.json"
    before = json.loads(init.read_text(encoding="utf-8"))
    assert "server/initialize.json" in set_version("9.9.9", tree)
    after = json.loads(init.read_text(encoding="utf-8"))
    assert after["serverInfo"]["version"] == "9.9.9"
    assert {**after, "serverInfo": before["serverInfo"]} == before   # the protocol version and capabilities untouched


def test_a_stored_server_version_that_differs_is_refused(tree):
    # the version a fastmcp release gave the server before the server stated the release as its own
    init = tree / "server" / "initialize.json"
    sub(init, f'"version": "{release(tree)}"', '"version": "4.1.7"')
    refused(tree, "server/initialize.json", "stored version '4.1.7' is not the release")


def test_a_skill_whose_code_has_no_uv_line_is_refused(tree):
    p = tree / "skills/forge-cor/SKILL.md"
    p.write_text(re.sub(r"(?m)^\*\*Run its Python\*\*.*\n\n", "", p.read_text(encoding="utf-8")), encoding="utf-8")
    refused(tree, "skills/forge-cor/SKILL.md", "states no uv line")


def test_a_uv_line_missing_a_distribution_its_code_reaches_is_refused(tree):
    p = tree / "skills/bandit-chain-system/SKILL.md"
    p.write_text(p.read_text(encoding="utf-8").replace(" --with glyphsteer", ""), encoding="utf-8")
    refused(tree, "skills/bandit-chain-system/SKILL.md", "does not name glyphsteer")


def test_a_line_that_gives_a_package_of_ours_a_version_is_refused(tree):
    v = release(tree)
    sub(tree / "skills/forge-skillchain/SKILL.md", "--with sccc ", f"--with sccc=={v} ")
    refused(tree, "skills/forge-skillchain/SKILL.md", f"names sccc=={v}; a package of ours")
    sub(tree / "skills/report-missed-skill/SKILL.md", "--with chaincompiler-market ", f"--with chaincompiler-market=={v} ")
    refused(tree, "skills/report-missed-skill/SKILL.md", f"names chaincompiler-market=={v}; a package of ours")


@pytest.mark.parametrize("skill, line, name", [
    ("forge-cor", "**Run its Python** with `uv run --no-project --with corcc python3`.", "corcc"),
    ("report-missed-skill", "**Run `ccmarket`** as `uvx --from chaincompiler-market ccmarket …`.", "chaincompiler-market")])
def test_a_plugin_that_asks_pypi_for_what_it_carries_is_refused(tree, skill, line, name):
    p = tree / "skills" / skill / "SKILL.md"
    p.write_text(re.sub(r"(?m)^\*\*Run .*$", lambda _: line, p.read_text(encoding="utf-8")), encoding="utf-8")
    refused(tree, f"skills/{skill}/SKILL.md", f"ask PyPI for {name}")


def test_a_command_without_its_uvx_line_is_refused(tree):
    p = tree / "skills/report-missed-skill/SKILL.md"
    p.write_text(re.sub(r"(?m)^\*\*Run `ccmarket`\*\*.*\n\n", "", p.read_text(encoding="utf-8")), encoding="utf-8")
    refused(tree, "skills/report-missed-skill/SKILL.md", "states no `uvx --from")


def test_a_packages_own_copy_of_a_shipped_skill_that_differs_is_refused(tree):
    p = tree / "packages/glyphsteer/.claude/skills/glyphsteer/SKILL.md"
    p.write_text(p.read_text(encoding="utf-8") + "\nan older reading kept in the package's own copy\n", encoding="utf-8")
    refused(tree, "packages/glyphsteer/.claude/skills/glyphsteer/SKILL.md", "differs from skills/glyphsteer/SKILL.md")


def test_a_package_without_the_license_is_refused(tree):
    (tree / "packages/sccc/LICENSE").unlink()
    refused(tree, "packages/sccc/LICENSE: is missing")


def test_a_copy_that_is_a_link_is_refused(tree):
    p = tree / "personas/chainforge/.claude/skills/bandit-chain-system/SKILL.md"
    p.unlink()
    p.symlink_to(tree / "skills/bandit-chain-system/SKILL.md")
    refused(tree, "personas/chainforge/.claude/skills/bandit-chain-system/SKILL.md", "is a link")


def test_a_copy_reached_through_a_linked_folder_is_refused(tree):
    # the working copy's folder is a link to the shipped skill's: its SKILL.md is no file of its own, and a walk that
    # does not enter linked folders never sees it
    (tree / ".claude/skills/report-missed-skill").symlink_to("../../skills/report-missed-skill")
    refused(tree, ".claude/skills/report-missed-skill", "is reached through the link")


def test_a_copy_under_a_linked_folder_above_it_is_refused(tree):
    # the link sits higher: a package's whole `.claude/skills/` linked to the shipped skills
    skills = tree / "packages/glyphsteer/.claude/skills"
    shutil.rmtree(skills)
    skills.symlink_to("../../../skills")
    refused(tree, "packages/glyphsteer/.claude/skills/glyphsteer/SKILL.md",
            "is reached through the link packages/glyphsteer/.claude/skills")


def test_set_version_moves_only_the_plugins_own_marketplace_entry(tree):
    # the marketplace file lists the plugin's dependency beside it; a version that entry carries is its own
    import importlib.util
    spec = importlib.util.spec_from_file_location("set_version", REPO / "scripts" / "set_version.py")
    sv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sv)
    market = tree / ".claude-plugin/marketplace.json"
    listing = json.loads(market.read_text(encoding="utf-8"))
    other = next(p for p in listing["plugins"] if p["name"] != "chaincompiler")
    other["version"] = "1.2.3"
    market.write_text(json.dumps(listing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    sv.set_version("9.9.9", tree)
    after = {p["name"]: p.get("version") for p in json.loads(market.read_text(encoding="utf-8"))["plugins"]}
    assert after == {"chaincompiler": "9.9.9", other["name"]: "1.2.3"}


def test_set_version_leaves_a_dependencys_range_alone(tree):
    # plugin.json names the base skill package by a range of its own versions, never the release's number
    import importlib.util
    spec = importlib.util.spec_from_file_location("set_version", REPO / "scripts" / "set_version.py")
    sv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sv)
    sv.set_version("9.9.9", tree)
    pj = json.loads((tree / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    assert pj["version"] == "9.9.9"
    assert pj["dependencies"] == [{"name": "paia-base-kit", "version": ">=0.2.0"}]


def test_a_dependency_range_that_differs_from_the_design_is_refused(tree):
    sub(tree / ".claude-plugin/plugin.json", '"version": ">=0.2.0"', f'"version": "{release(tree)}"')
    refused(tree, ".claude-plugin/plugin.json", "paia-base-kit")


def test_the_registrys_own_entry_moves_with_the_release_and_a_stale_one_is_refused(tree):
    import importlib.util
    spec = importlib.util.spec_from_file_location("set_version", REPO / "scripts" / "set_version.py")
    sv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sv)
    path = tree / "registry.json"
    listing = json.loads(path.read_text(encoding="utf-8"))
    listing["entries"].insert(0, {"name": "another", "kind": "skill", "repo": "github:you/y", "version": "0.0.7"})
    path.write_text(json.dumps(listing, indent=2) + "\n", encoding="utf-8")
    assert "registry.json" in sv.set_version("9.9.9", tree)
    after = {e["name"]: e["version"] for e in json.loads(path.read_text(encoding="utf-8"))["entries"]}
    assert after == {"another": "0.0.7", "self-interpreter": "9.9.9"}


def test_a_registry_entry_off_the_release_is_refused(tree):
    path = tree / "registry.json"
    path.write_text(re.sub(r'("version": )"[^"]*"', r'\1"0.1.0"', path.read_text(encoding="utf-8")), encoding="utf-8")
    refused(tree, "registry.json", "self-interpreter's entry states ['0.1.0']")


@pytest.mark.parametrize("field, place", [("repo", "/made/inst"), ("manifest", "~" + "/made/registry.json"),
                                          ("repo", "C:\\made\\inst"), ("repo", "../inst")])
def test_a_registry_entry_pointing_at_a_place_on_one_machine_is_refused(tree, field, place):
    path = tree / "registry.json"
    data = json.loads(path.read_text())
    data["entries"].append({"name": "inst", "kind": "registry", "repo": "github:someone/inst",
                            "manifest": "registry.json", field: place})
    path.write_text(json.dumps(data))
    refused(tree, "registry.json", "'inst'", "a place on one machine")


def test_a_script_kept_as_data_is_no_source_and_a_module_beside_it_is(tree):
    # a folder that is no package holds data: what a script in it imports is not the package's to declare
    package = tree / "packages" / "personapack" / "src" / "personapack"
    (package / "evidence" / "planted.py").write_text("import nothing_declared\n")
    assert gate(tree).returncode == 0
    (package / "planted.py").write_text("import nothing_declared\n")
    refused(tree, "personapack/planted.py", "nothing_declared")
