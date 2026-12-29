"""personacc — a persona's file, checked, and written as the role an agent carries or as a skill."""
from __future__ import annotations

import json
from pathlib import Path

import click

from . import __version__
from .forge import lint, lint_blocks, package, role_block
from .notation import PersonaBundle, bundle_of

_FILE = click.Path(exists=True, dir_okay=False, path_type=Path)


def read_bundle(path: Path) -> PersonaBundle:
    """The persona a file states, its notation held to its gates; `ValueError` naming what is wrong with it."""
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ValueError(f"{path} cannot be read: {exc}") from exc
    bundle = bundle_of(spec)
    wrong = lint(bundle) + lint_blocks(bundle)[0]
    if wrong:
        raise ValueError(f"the persona {bundle.name!r} does not hold to its notation:\n  " + "\n  ".join(wrong))
    return bundle


@click.group()
@click.version_option(__version__, message="personacc %(version)s")
def main() -> None:
    """Persona compiler. A persona's file is JSON: `name`, `blurb`, `moves` (each a `name` and `cues`), and, for who the
    agent is, `blocks` (each a `kind`, a `body` and the `lang` it is written in, `prose` for plain words)."""


@main.command("role")
@click.argument("file", type=_FILE)
def role_cmd(file: Path) -> None:
    """Print the role an agent made with this persona carries as its CLAUDE.md: `chaincompiler gba new --role` takes it."""
    try:
        bundle = read_bundle(file)
        if not bundle.blocks:
            raise ValueError(f"the persona {bundle.name!r} has no `blocks`: with none, an agent's role is written from its "
                             "moves, and `--role` is left out")
        click.echo(role_block(bundle))
    except ValueError as exc:
        raise click.UsageError(str(exc))


@main.command("package")
@click.argument("file", type=_FILE)
@click.option("--out", "out_dir", default=".", type=click.Path(file_okay=False), show_default=True,
              help="the folder the skill's folder is made in")
def package_cmd(file: Path, out_dir: str) -> None:
    """Compile the persona to one skill."""
    try:
        click.echo(str(package(read_bundle(file), out_dir)))
    except ValueError as exc:
        raise click.UsageError(str(exc))
    except OSError as exc:
        raise click.ClickException(str(exc))


if __name__ == "__main__":
    main()
