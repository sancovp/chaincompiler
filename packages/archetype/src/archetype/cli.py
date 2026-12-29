"""archetype CLI (§7): compile an archetype and emit its individuation circuit.

    archetype compile Hero --substrate "example world" --depth 4 --emit all
    archetype compile Hero --emit skill --out skills
    archetype run circle.arc --emit readable
    archetype demo
"""
from __future__ import annotations

import click

from pathlib import Path

from .compile import compile_archetype, compile_source, compile_world
from .emit import cypher, emit, prolog, readable
from .stdlib import CYBERNETIC_CITY, CYCLE
from .validate import validate

_FORMS = ["readable", "cypher", "prolog", "json", "triples", "skill", "all"]


def _print(a, fmt: str, out: Path) -> None:
    """One archetype in the form asked for, then whether it is well-formed."""
    if fmt == "all":
        click.echo(readable(a, CYCLE))
        click.echo("\n── cypher ──\n" + cypher(a))
        click.echo("\n── prolog ──\n" + prolog(a))
    elif fmt == "triples":
        for s, p, o in emit(a, "triples"):
            click.echo(f"{s} —{p}→ {o}")
    else:
        try:
            click.echo(emit(a, fmt, pantheon=CYCLE, out_dir=out))
        except OSError as exc:                              # somebody's page stands where the skill would be written
            raise click.ClickException(str(exc)) from exc
    viol = validate(a)
    click.echo(f"\n{'✓ valid' if not viol else '✗ ' + '; '.join(viol)}")


@click.group()
def main() -> None:
    """The Archetype Compiler — archetype as state machine."""


@main.command()
@click.argument("name")
@click.option("--substrate", default=None)
@click.option("--domain", default=None)
@click.option("--conflict", default=None)
@click.option("--boundary", default=None)
@click.option("--integration-mode", default=None)
@click.option("--depth", type=int, default=None, help="how many pantheon members to visit in the Odyssey")
@click.option("--emit", "fmt", default="readable",
              type=click.Choice(_FORMS), help="`skill` writes the archetype as a skill folder under --out")
@click.option("--out", default=".", type=click.Path(file_okay=False, path_type=Path), help="where `--emit skill` writes")
def compile(name, substrate, domain, conflict, boundary, integration_mode, depth, fmt, out):
    """Compile an archetype into its full individuation circuit."""
    knobs = {k: v for k, v in {
        "substrate": substrate, "domain": domain, "conflict": conflict,
        "boundary": boundary, "integration_mode": integration_mode}.items() if v}
    _print(compile_archetype(name, knobs=knobs, depth=depth), fmt, out)


@main.command()
@click.argument("source", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--depth", type=int, default=None, help="how many pantheon members to visit in the Odyssey")
@click.option("--emit", "fmt", default="readable", type=click.Choice(_FORMS))
@click.option("--out", default=".", type=click.Path(file_okay=False, path_type=Path), help="where `--emit skill` writes")
def run(source, depth, fmt, out):
    """Compile every statement of SOURCE, a file of `archetype`, `chain` and `triangulate` blocks."""
    try:
        compiled = compile_source(source.read_text(encoding="utf-8"), depth=depth)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    for a in compiled:
        _print(a, fmt, out)


@main.command()
def demo() -> None:
    """Compile the Hero, then the Example World world."""
    click.echo("══ Hero — the individuation circuit + Odyssey ══")
    a = compile_archetype("Hero", knobs={"substrate": "founder building autonomous AI"})
    click.echo(readable(a, CYCLE))
    click.echo(f"\nvalid: {not validate(a)}")

    click.echo("\n══ Example World — a compiled world ══")
    world = compile_world(CYBERNETIC_CITY, with_odyssey=False)
    for nm, m in world.items():
        click.echo(f"  {nm}: {m.persona} → ⟂{m.shadow} → ⊕{m.self_} ⇒ {m.becoming}")


if __name__ == "__main__":
    main()
