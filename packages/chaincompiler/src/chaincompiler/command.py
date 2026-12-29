"""command.py — the command of a made compiler: `forge`, `gate`, `package` and `demo` over its `ChainCompiler`; and
`compile_one`, one chain compiled by any compiler, installed or not."""
from __future__ import annotations

from pathlib import Path
import sqlite3
import tempfile

import click

from .compiler import ChainCompiler
from .forge import chains, says

_FILE = click.Path(exists=True, dir_okay=False, path_type=Path)


def compile_one(compiler: ChainCompiler, name: str, chain: str, out_dir: Path, description: str | None = None) -> Path:
    """Hold one chain to the first of a compiler's own languages, and compile it to a skill; return its path. `ValueError`
    saying every fault of a chain that is refused, with nothing written."""
    first, given = next(iter(compiler.examples.items()))
    with tempfile.TemporaryDirectory() as tmp:
        language = compiler.forge(first, given, db=str(Path(tmp) / "gate.db"))
        violations = compiler.gate(language, chain)[0]
    if violations:
        raise ValueError("\n".join(says(v) for v in violations))
    return compiler.package(name, chain, out_dir=out_dir, description=description)


def command_of(compiler: ChainCompiler, version: str) -> click.Group:
    """The command group of one compiler, named as it is."""
    first, given = next(iter(compiler.examples.items()))

    @click.group(name=compiler.name, help=compiler.about)
    @click.version_option(version, message=f"{compiler.name} %(version)s")
    def main() -> None:
        pass

    @main.command("forge")
    @click.argument("name")
    @click.argument("examples_file", type=_FILE)
    @click.option("--db", default=f".{compiler.name}.db", help="the store the language is kept in")
    @click.option("--strict/--shape-only", default=False, help="Pin the terms too (strict), or the shape only.")
    def forge_cmd(name: str, examples_file: Path, db: str, strict: bool) -> None:
        """Make a language NAME from the chains of EXAMPLES_FILE, one to a line; a line that opens with `#` is a comment."""
        try:
            examples = chains(examples_file.read_text(encoding="utf-8"))
            for example in examples:                    # the corpus is given whole, so a bad line is named before any is learned
                compiler.parse(example)
            language = compiler.forge(name, examples, db=db, strict=strict)
        except (ValueError, sqlite3.OperationalError) as exc:
            raise click.UsageError(str(exc))
        click.echo(f"forged '{language.name}' (scope {language.scope}, {language.rule_count} rules):")
        for line in compiler.grammar(language):
            click.echo("  " + line)

    @main.command("gate")
    @click.argument("file", type=_FILE)
    @click.option("--like", default=first, type=click.Choice(list(compiler.examples)), show_default=True,
                  help="the language of its own the chains are held to")
    @click.option("--strict/--shape-only", default=False, help="Hold the terms too (strict), or the shape only.")
    def gate_cmd(file: Path, like: str, strict: bool) -> None:
        """Hold every chain of FILE to the shape of the compiler's own examples; exit 1 when one is refused."""
        try:
            read = chains(file.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise click.UsageError(f"{file} is no text: {exc}")
        if not read:
            raise click.UsageError(f"{file} holds no chain")
        refused = 0
        with tempfile.TemporaryDirectory() as tmp:
            language = compiler.forge(like, compiler.examples[like], db=str(Path(tmp) / "gate.db"), strict=strict)
            for chain in read:
                violations = compiler.gate(language, chain)[0]
                refused += bool(violations)
                click.echo(f"{'✗' if violations else '✓'} {chain}")
                for v in violations:
                    click.echo(f"    {says(v)}")
        raise SystemExit(1 if refused else 0)

    @main.command("package")
    @click.argument("name")
    @click.argument("chain")
    @click.option("--out", "out_dir", default=".", type=click.Path(file_okay=False, path_type=Path), show_default=True,
                  help="the folder the skill's folder is made in")
    @click.option("--description", default=None, help="the skill's description, in place of the one the chain gives")
    def package_cmd(name: str, chain: str, out_dir: Path, description: str | None) -> None:
        """Compile CHAIN to a skill, a folder NAME holding a `SKILL.md`."""
        try:
            click.echo(str(compile_one(compiler, name, chain, out_dir, description)))
        except ValueError as exc:
            raise click.UsageError(str(exc))
        except OSError as exc:
            raise click.ClickException(str(exc))

    @main.command("demo")
    def demo() -> None:
        """Show it at work: a language made, a chain compiled, and what it refuses."""
        with tempfile.TemporaryDirectory() as tmp:
            language = compiler.forge(first, given, db=str(Path(tmp) / "demo.db"))
            click.echo(f"the language '{first}', made from {len(given)} example(s): {language.rule_count} rules\n")
            click.echo(given[0] + "\n")
            click.echo(compiler.block(first, given[0]) + "\n")
            for chain in compiler.refuses:
                click.echo(f"✗ {chain}\n    {says(compiler.gate(language, chain)[0][0])}")
    return main


__all__ = ["command_of", "compile_one"]
