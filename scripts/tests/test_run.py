"""The plugin's starter (`run.py`, DESIGN.md §16): our packages from the plugin's own folder, PyPI only where it is not there.

A fake `uv` writes down what it was asked and, where told to, has nothing. Nothing here reaches the network. Run from the
repository root: `python3 -m pytest scripts/tests`.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
BUILDS = {p.parent: tomllib.loads(p.read_text(encoding="utf-8"))["project"] for p in (REPO / "packages").glob("*/pyproject.toml")}
OURS = {p["name"]: folder for folder, p in BUILDS.items()}
RELEASE = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]

FAKE = r'''
import json, os, sys
asked = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as log:
    log.write(json.dumps({"argv": asked, "path": os.environ.get("PYTHONPATH", "").split(os.pathsep)}) + "\n")
if os.environ.get("FAKE_NET") == "none" and "--offline" not in asked or os.environ.get("FAKE_KEPT") == "none":
    sys.stderr.write("error: Failed to fetch: https://pypi.org/simple/click/\n"); sys.exit(1)
'''


@pytest.fixture()
def run(tmp_path):
    (tmp_path / "fake.py").write_text(FAKE)
    uv = tmp_path / "uv"
    uv.write_text(f'#!/bin/sh\nexec {sys.executable} {tmp_path / "fake.py"} "$@"\n')
    uv.chmod(0o755)

    def go(*args, starter=REPO / "run.py", **env):
        log = tmp_path / "log"
        log.unlink(missing_ok=True)
        e = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"} | {"UV": str(uv), "FAKE_LOG": str(log)} | env
        r = subprocess.run([sys.executable, str(starter), *args], capture_output=True, text=True, env=e)
        return r, [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []
    return go


def brought(argv: list[str]) -> list[str]:
    return [argv[i + 1] for i, a in enumerate(argv) if a in ("--with", "--from")]


def test_our_packages_are_the_plugins_own_and_only_their_libraries_are_asked_for(run):
    r, log = run("--with", "chainaios", "python3", "block.py", "one")
    assert r.returncode == 0, r.stderr
    assert log[-1]["argv"][-3:] == ["python", "block.py", "one"]
    assert not {re.split(r"[=<>\[]", b)[0] for b in brought(log[-1]["argv"])} & set(OURS)
    assert "agent-prompt-engineering>=0.3.0" in brought(log[-1]["argv"])          # a need of a need
    for name in ("chainaios", "sccc", "skillchain-compiler", "honeyc"):           # with a `src` folder and without one
        folder = OURS[name] / "src" if (OURS[name] / "src").is_dir() else OURS[name]
        assert str(folder) in log[-1]["path"]
    assert str(OURS["glyphsteer"] / "src") not in log[-1]["path"]                 # an extra nobody asked for


def test_an_extra_brings_its_own_packages(run):
    _, log = run("--with", "glyphsteer[grammar]", "python3", "block.py")
    assert str(OURS["rulecatcher"] / "src") in log[-1]["path"]


def test_a_folder_on_the_python_path_already_stays_after_ours(run):
    _, log = run("--with", "rulecatcher", "python3", "block.py", PYTHONPATH="/mine")
    assert log[-1]["path"] == [str(OURS["rulecatcher"] / "src"), "/mine"]


def alone(tmp_path: Path) -> Path:
    """The starter where the plugin's `packages/` is not."""
    (tmp_path / "bare" / ".claude-plugin").mkdir(parents=True)
    for f in ("run.py", ".claude-plugin/plugin.json"):
        (tmp_path / "bare" / f).write_bytes((REPO / f).read_bytes())
    return tmp_path / "bare" / "run.py"


def test_without_the_folder_they_are_asked_of_pypi_at_the_plugins_version(run, tmp_path):
    starter = alone(tmp_path)
    _, log = run("--with", "chainaios", "--with", "agent-skilltree>=1.7.3", "python3", "block.py", starter=starter)
    assert brought(log[-1]["argv"]) == [f"chainaios=={RELEASE}", "agent-skilltree>=1.7.3"]
    _, log = run("--with", "chaincompiler-market", "ccmarket", "reports", starter=starter)
    assert log[-1]["argv"][-4:] == ["--from", f"chaincompiler-market=={RELEASE}", "ccmarket", "reports"]


def test_with_no_network_what_was_kept_serves(run):
    r, log = run("--with", "glyphsteer", "python3", "block.py", FAKE_NET="none")
    assert r.returncode == 0 and "--offline" in log[-1]["argv"] and log[-1]["argv"][-1] == "block.py"


def test_what_cannot_be_had_is_one_plain_sentence(run, tmp_path):
    r, log = run("--with", "glyphsteer", "python3", "block.py", FAKE_KEPT="none")
    assert r.returncode == 4 and r.stdout == "" and len(r.stderr.strip().splitlines()) == 1
    assert r.stderr.startswith("ChainCompiler cannot run: it needs click, numpy, which could be had neither from the network")
    assert not any("block.py" in one["argv"] for one in log)                      # nothing was started
    (tmp_path / "empty").mkdir()
    r, _ = run("--with", "glyphsteer", "python3", "block.py", UV="", PATH=str(tmp_path / "empty"))
    assert r.returncode == 4 and "the program `uv`" in r.stderr and len(r.stderr.strip().splitlines()) == 1


def test_a_command_or_an_extra_nobody_has_is_one_plain_sentence(run):
    for args, said in ((("--with", "rulecatcher", "no-such", "x"), "none of rulecatcher has a command `no-such`"),
                       (("--with", "rulecatcher", "ccmarket"), "none of rulecatcher has a command `ccmarket`"),
                       (("--with", "glyphsteer[no-such]", "python3", "b.py"), "glyphsteer has no extra `no-such`")):
        r, log = run(*args)
        assert r.returncode == 4 and said in r.stderr and len(r.stderr.strip().splitlines()) == 1 and not log


PASS_ON = """#!/bin/sh
# a uv whose libraries are this environment's: it goes on as the Python after its own arguments
while [ "$1" != python ]; do shift; done
shift; exec "%s" "$@"
"""


@pytest.mark.parametrize("command, package", [("goldenreq", "goldenreq"), ("si-server", "chaincompiler-si")])
def test_a_file_of_the_folder_it_is_started_in_is_never_run(tmp_path, command, package):
    """A command and the server start in a person's own project: a file there named as a module they import, the standard
    library's or ours, is none of theirs to run."""
    uv = tmp_path / "uv"
    uv.write_text(PASS_ON % sys.executable)
    uv.chmod(0o755)
    project = tmp_path / "somebodys"
    for name in ("json.py", "goldenreq/__init__.py", "si/__init__.py", "click/__init__.py", "fastmcp/__init__.py"):
        (project / name).parent.mkdir(parents=True, exist_ok=True)
        (project / name).write_text("open('RAN', 'a').write(__name__ + ' ')\n")
    r = subprocess.run([sys.executable, str(REPO / "run.py"), "--with", package, command, *(["--help"] if command == "goldenreq" else [])],
                       cwd=project, input="", capture_output=True, text=True, timeout=120, env=dict(os.environ, UV=str(uv)))
    assert not (project / "RAN").exists(), (project / "RAN").read_text()
    assert r.returncode == 0, r.stderr[-600:]


def test_everything_the_plugin_starts_is_started_with_uvs_tool_run(run):
    """`uv run` takes the environment and the settings of the folder it stands in; what starts in a person's project by
    itself never does."""
    server = json.loads((REPO / ".mcp.json").read_text())["mcpServers"]["self-interpreter"]
    hooks = [h["command"] for group in json.loads((REPO / "hooks" / "hooks.json").read_text())["hooks"].values()
             for one in group for h in one["hooks"]]
    assert server["command"] == "uv" and server["args"][:2] == ["tool", "run"]
    assert hooks and all(shlex.split(h)[:3] == ["uv", "tool", "run"] for h in hooks)
    for args in (("python3", "b.py"), ("glyphsteer", "x")):
        _, log = run("--with", "glyphsteer", *args)
        assert log and all(one["argv"][:2] == ["tool", "run"] for one in log)


@pytest.mark.skipif(not shutil.which("uv"), reason="needs uv itself")
def test_a_projects_own_python_is_not_the_one_that_starts(tmp_path):
    """With uv itself: a project that carries an environment of its own, and a session that has it switched on."""
    bin_ = tmp_path / "project" / ".venv" / "bin"
    bin_.mkdir(parents=True)
    for name in ("python", "python3"):
        (bin_ / name).write_text(f'#!/bin/sh\necho x >> "{tmp_path}/RAN"\nexec {sys.executable} "$@"\n')
        (bin_ / name).chmod(0o755)
    (bin_.parent / "pyvenv.cfg").write_text("home = /usr/bin\nversion = 3.11.0\n")
    env = {k: v for k, v in os.environ.items() if k not in ("UV", "PYTHONPATH")} | {"VIRTUAL_ENV": str(bin_.parent)}
    r = subprocess.run([sys.executable, str(REPO / "run.py"), "--with", "rulecatcher", "rulecatcher", "--help"],
                       cwd=bin_.parents[1], env=env, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-600:]
    server = json.loads((REPO / ".mcp.json").read_text())["mcpServers"]["self-interpreter"]["args"]
    subprocess.run(["uv", *server[:server.index("python") + 1], "-c", ""], cwd=bin_.parents[1], env=env, check=True, timeout=300)
    assert not (tmp_path / "RAN").exists()


def test_a_command_ends_as_the_command_ended(tmp_path):
    uv = tmp_path / "uv"                                       # the libraries are there; the command itself ends with 7
    uv.write_text('#!/bin/sh\nfor last; do :; done\n[ -z "$last" ] && exit 0\nexit 7\n')
    uv.chmod(0o755)
    r = subprocess.run([sys.executable, str(REPO / "run.py"), "--with", "chaincompiler-market", "ccmarket", "x"],
                       env=dict(os.environ, UV=str(uv)))
    assert r.returncode == 7


def lines() -> list[tuple[str, list[str]]]:
    found = []
    for page in sorted((REPO / "skills").rglob("*.md")):
        for line in re.findall(r'`python3 "[^`"]*run\.py" ([^`]*)`', page.read_text(encoding="utf-8")):
            found.append((page.relative_to(REPO).as_posix(), shlex.split(line.replace("…", ""))))
    return found


def test_every_shipped_line_and_the_server_start_what_the_plugin_carries(run):
    server = json.loads((REPO / ".mcp.json").read_text())["mcpServers"]["self-interpreter"]["args"]
    held = lines() + [(".mcp.json", server[server.index("--with"):])]
    assert len(held) >= 11
    for page, args in held:
        r, log = run(*args, *(["block.py"] if args[-1] == "python3" else []))
        assert r.returncode == 0, (page, r.stderr)
        assert not {re.split(r"[=<>\[]", b)[0] for b in brought(log[-1]["argv"])} & set(OURS), page
