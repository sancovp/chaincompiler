"""uvline.py — the one wording of how a shipped skill's code is run, and of the plugin's server launch (DESIGN.md §16).

The installed plugin runs ChainCompiler's packages from its own `packages/` folder, through `run.py` at its root, so what
it runs never waits for a release on PyPI; a clone where `./install.sh` ran runs them with its own `python3`; and a copy
of a skill that stands in neither asks PyPI for the newest. Every shipped skill that has an agent run package code says so
once, before its first code block, in these words. A package of ChainCompiler's is named by its name alone; an outside one
(`agent-prompt-engineering`, `agent-skilltree`) carries its lower bound, and a line that names only outside ones asks PyPI
directly. The skill generators (`build_meta_ape_skills.py`, `skills/bigdog/build.py`) write it from here, the hand-written
skills carry the same sentence, and `check_versions.py` parses the commands inside it.

    python_line(["chaincompiler-accc"])
    command_line("agent-skilltree>=1.7.3", "skilltree")
"""
from __future__ import annotations

RUN = "${CLAUDE_PLUGIN_ROOT}/run.py"        # Claude Code writes the plugin's folder in when it loads a SKILL.md


TOOL = ("tool", "run", "--quiet", "--python", ">=3.11", "python")      # uv's own Python, whatever folder it starts in


def spec(s: str) -> str:
    """A requirement as a shell word: quoted when it holds a character the shell would read (`[`, `>`, `<`)."""
    return f'"{s}"' if any(ch in s for ch in "[]<>") else s


def outside(s: str) -> bool:
    """Whether a requirement names a package that is not ChainCompiler's: it carries a bound."""
    return any(ch in s for ch in "=<>")


def python_line(specs: list[str], run: str = RUN) -> str:
    """The sentence that tells an agent how to run a skill's Python, naming every distribution its code imports. The block
    goes into a file, since Claude Code refuses, before it runs, a script piped in whose text it cannot check. `run` is
    where `run.py` is, for a page Claude Code does not write the plugin's folder into."""
    withs = " ".join(f"--with {spec(s)}" for s in specs)
    asked = f"`uv run --no-project {withs} python3`"
    if all(map(outside, specs)):
        return (f"**Run its Python** from a plugin install with {asked} — write the "
                "block to a file in your project and give it that file's path — and from a clone of the public repository "
                "where `./install.sh` ran, with the clone's `python3`.")
    return (f'**Run its Python** in the installed plugin with `python3 "{run}" {withs} python3` — write the block to a '
            "file in your project and give it that file's path — in a clone of the public repository where `./install.sh` "
            f"ran, with the clone's `python3`, and in a copy of this skill outside both, with {asked}.")


def server_launch() -> dict:
    """The plugin's `.mcp.json` entry for its self-interpreter: uv runs the launcher beside the plugin
    (`server/launch.py`, standard library only), which answers Claude Code at once and starts `si-server` behind it
    through `run.py`, from the plugin's own packages (DESIGN.md §16). `uv tool run`, never `uv run`: Claude Code starts it
    in the person's project, whose environment and settings are none of its."""
    return {"command": "uv", "args": [*TOOL, "${CLAUDE_PLUGIN_ROOT}/server/launch.py", "--with", "chaincompiler-si",
                                      "si-server"]}


def command_line(requirement: str, command: str) -> str:
    """The sentence that tells an agent how to run a console command a distribution installs."""
    asked = f"`uvx --from {spec(requirement)} {command} …`"
    if outside(requirement):
        return (f"**Run `{command}`** from a plugin install as {asked}, and from a "
                f"clone where `./install.sh` ran, as `{command} …` in the environment it installed into.")
    return (f'**Run `{command}`** in the installed plugin as `python3 "{RUN}" --with {spec(requirement)} {command} …`, in a '
            f"clone where `./install.sh` ran, as `{command} …` in the environment it installed into, and in a copy of this "
            f"skill outside both, as {asked}.")
