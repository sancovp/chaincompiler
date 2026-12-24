#!/usr/bin/env python3
"""run.py — what the plugin's skills and its server start ChainCompiler's code with, by any `python3` (DESIGN.md §16).

    run.py --with <package> … python3 <file>       a Python with those packages, for a skill's block written to a file
    run.py --with <package> … <command> …          a command one of them installs (`ccmarket`, `glyphsteer`, `si-server`)

A package of ChainCompiler's is taken from `packages/` beside this file, which every install of the plugin carries, so what
runs is the code the plugin came with, whatever PyPI holds. It is asked of PyPI, at the plugin's own version, only where
that folder is not there. The libraries they need come through `uv`, and nothing is installed into the user's own Python.
What cannot be had is said in one sentence, with what to do.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = ">=3.11"
START = ("tool", "run")          # uv's own environment for tools: no environment and no settings of the folder it is run in
REQUIREMENT = re.compile(r"^\s*([A-Za-z0-9_.-]+)\s*(?:\[([^\]]*)\])?\s*(.*)$")


def packages():
    """The packages beside this file: name → (the folder its modules are in, its `[project]`)."""
    import tomllib
    found = {}
    for file in sorted((ROOT / "packages").glob("*/pyproject.toml")):
        project = tomllib.loads(file.read_text(encoding="utf-8"))["project"]
        source = file.parent / "src"
        found[project["name"]] = (source if source.is_dir() else file.parent, project)
    return found


def gather(asked, have, release):
    """(the folders the asked packages' modules are in, what they need from PyPI), each package's own needs followed."""
    folders, outside, seen, todo = [], [], set(), [(one, True) for one in asked]
    while todo:
        one, named = todo.pop(0)
        name, extras, bound = REQUIREMENT.match(one).groups()
        if name not in have:
            want = one if bound or not named else f"{one}=={release}"        # asked by name alone: a package of ours
            outside += [want] if want not in outside else []
            continue
        folder, project = have[name]
        folders += [str(folder)] if str(folder) not in folders else []
        for part in [None, *filter(None, (e.strip() for e in (extras or "").split(",")))]:
            if (name, part) not in seen:
                seen.add((name, part))
                extra = project.get("optional-dependencies", {})
                if part is not None and part not in extra:
                    raise LookupError(f"{name} has no extra `{part}`")
                needs = project.get("dependencies", []) if part is None else extra[part]
                todo += [(need, False) for need in needs]
    return folders, outside


def main(args):
    asked = []
    while args[:1] == ["--with"] and len(args) > 1:
        asked, args = asked + [args[1]], args[2:]
    if not asked or not args:
        print("usage: run.py --with <package> [--with <package> …] python3 <file> | <command> …", file=sys.stderr)
        return 2
    uv = os.environ.get("UV") or shutil.which("uv")
    if not uv:
        return stop("the program `uv`, which brings the libraries it needs, is not on this machine's path: install it "
                    "(https://docs.astral.sh/uv/getting-started/installation/) and run this again")
    if sys.version_info < (3, 11):                     # the build files are read with 3.11's own reader
        words = [w for one in asked for w in ("--with", one)]
        return become([uv, *START, "--quiet", "--python", PYTHON, "python", str(Path(__file__).resolve()), *words, *args])
    have = packages()
    release = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    try:
        folders, outside = gather(asked, have, release)
    except LookupError as e:
        return stop(f"{e.args[0]}: name it as the skill's page does")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([*folders, *filter(None, [os.environ.get("PYTHONPATH")])]))
    env.setdefault("UV_HTTP_TIMEOUT", "15")
    command, rest = args[0], args[1:]
    brings, then = [w for one in outside for w in ("--with", one)], rest
    if command != "python3":
        entry = next((p["scripts"][command] for folder, p in have.values()
                      if str(folder) in folders and command in p.get("scripts", {})), None)
        if entry is None and all(REQUIREMENT.match(one).group(1) in have for one in asked):
            return stop(f"none of {', '.join(asked)} has a command `{command}`: name both as the skill's page does")
        if entry:                                      # `-P`: a file of the folder it is started in is never imported
            module, name = entry.split(":")
            then = ["-P", "-c", f"import sys; from {module} import {name}; sys.argv[0] = {command!r}; sys.exit({name}())", *rest]
        else:                                          # its package is PyPI's here, and so is the command
            then = None
            brings = ["--from", outside[0], *(w for one in outside[1:] for w in ("--with", one))]
    said = ""
    for net in ([], ["--offline"]):                    # with no network, what an earlier run brought serves
        run = [uv, *START, "--compile-bytecode", "--python", PYTHON, *net, *brings]
        tried = subprocess.run([*run, "python", "-c", ""], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                               stderr=subprocess.PIPE)
        if tried.returncode == 0:
            break
        said = said or " ".join(tried.stderr.decode("utf-8", "replace").split())
    else:
        return stop("it needs " + (", ".join(outside) or "a Python " + PYTHON) + ", which could be had neither from the "
                    "network nor from what is kept on this machine: see that the network is there and run this again "
                    "(uv said: " + said[:300] + ")")
    return become([*run, command, *rest] if then is None else [*run, "python", *then], env)


def become(run, env=None):
    """Go on as that program: its input, its output and its end are this one's."""
    sys.stdout.flush()
    if os.name == "nt":                                # Windows cannot put one program in another's place
        return subprocess.call(run, env=env)
    os.execve(run[0], run, env or dict(os.environ))


def stop(why):
    print("ChainCompiler cannot run: " + why, file=sys.stderr)
    return 4


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
