"""cc — ChainCompiler. Construct a whole cognition-language for a domain."""
from __future__ import annotations

import functools
from pathlib import Path
import re
import shlex
import sys
import tempfile

import click

from accc import IN_A_LINE
from corcc.notation import Move, PersonaSpec

from . import __version__
from .construct import construct_language

# A sample domain persona: triage an incident → decide severity.
TRIAGE = PersonaSpec(
    name="TriageIncident",
    blurb="scope the blast radius, find the trigger, decide severity",
    moves=(
        Move("BlastRadius", ("who is affected", "scope", "how many")),
        Move("Trigger", ("what changed", "trigger", "first seen")),
        Move("Severity", ("severity", "sev", "decide", "priority")),
    ),
)


def says_why(command):
    """A command whose library call refuses — a name or a chain that cannot be used, a folder that holds no agent —
    prints why in one line, and exits 2 for what it was given (`ValueError`) and 1 for what is or is not on disk."""
    @functools.wraps(command)
    def run(*args, **kwargs):
        try:
            return command(*args, **kwargs)
        except ValueError as exc:
            raise click.UsageError(str(exc))
        except OSError as exc:
            raise click.ClickException(str(exc))
    return run


def advise(domain: str, atoms: tuple[str, ...]) -> None:
    """Say a word of advice under what was made, for each of its attention chains whose terms read as topics."""
    from accc import advice
    from .gba import named_atoms
    named = named_atoms(domain, list(atoms))
    for said in filter(None, map(advice, named.values() if isinstance(named, dict) else named)):
        click.echo(f"  {said} What was made stands as it is: a chain written anew goes beside it by `gba construct`, or "
                   "into an agent of another folder.")


def _build_agent(folder: Path, place: Path, name: str | None, answers: tuple[Path, ...], replace: bool, discard_grown: bool, question: bool) -> None:
    """Make an agent out of the folder of its sources, and say how each check went."""
    from .maker import FILE, Sources, make
    from .order import MOST
    if not (folder / FILE).is_file():
        raise ValueError(f"{folder} is nothing `build` can make anything of. It takes a file that tells a thing of a kind (examples/kinds/dinner.toml is one), the page of a thing "
                         f"made before, or the folder of an agent's sources, which has an {FILE} in it")
    sources = Sources.read(folder)
    if question:
        _order_told((sources.pile(), {}, set()), True, None, None, MOST)
        return
    if sources.given and sources.order is None:
        q = shlex.quote(str(folder))
        click.echo(f"Nothing was made. An agent's tree is ordered by what its skills mean, and nobody has said where these finished skills stand: {', '.join(sources.pile())}. Do one of these.\n\n"
                   f"Each its own place: the form this prints, filled in, goes into {folder / 'order.toml'}, and `order = \"order.toml\"` into {FILE}:\n  chaincompiler build {q} --question\n\n"
                   f"Under the root, and nobody asked: `order = \"as-given\"` in {FILE}", err=True)
        raise SystemExit(3)
    said = make(sources, place, name or sources.domain, answers={a.name: a.read_text(encoding="utf-8") for a in answers}, replace=replace, discard_grown=discard_grown)
    failed = [check for check, ok in said["checks"].items() if not ok]
    if failed:
        bad = [row["line"] for rows in said["corpus_gates"].values() for row in rows if not row["clean"]]
        raise ValueError(f"nothing was placed: {', '.join(failed)} did not hold" + (f". These examples are unlike the others of their family: {'; '.join(bad)}" if bad else ""))
    click.echo(f"{said['name']}: the agent {said['persona']}  →  {said['folder']}")
    click.echo(f"  {len(said['checks'])} checks held  ·  {said['gba']['indexed_skills']} skills" + ("" if said["recorded"] else f"  ·  not on the record of made agents: {said['record_error']}"))
    for skill, files in said["left_beside_given"].items():
        click.echo(f"  {skill} was given with its page; what lies beside that did not go along: {', '.join(files)}")
    if said["kept"]:
        click.echo(f"  the one before stands whole in {said['kept']}")


def _order_options(command):
    """How the place of a skill is said, on every command that puts one into a tree."""
    from .order import ORDERS
    for option in reversed((
            click.option("--under", default=None, help="the node of the tree it is a part of, made when there is none: a skill chain can choose among what stands "
                                                       "there, `[choice:<node>]`. The root's name says that it is a part of nothing there"),
            click.option("--why", default=None, help="with --under: what makes it a part of that one"),
            click.option("--order", type=click.Choice(ORDERS), default=None,
                         help="as-given puts it under the root this once, and asks nobody; by-meaning asks, of an agent that isn't set so too"))):
        command = option(command)
    return command


def _answer_options(command):
    """Who says where several skills belong, each its own place."""
    from .order import MOST
    for option in reversed((
            click.option("--question", is_flag=True, default=False, help="print the text that asks what each is a part of, and do nothing else"),
            click.option("--told", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None, help="the file that answers it, its form filled in"),
            click.option("--ask", "program", default=None, metavar="PROGRAM", help="a program that is given the text and answers it. It needs no hands, since what it reads are other people's pages: "
                                                                                       "--ask \"claude -p --tools '' --strict-mcp-config\" is Claude with no tool"),
            click.option("--most", type=click.IntRange(min=1000), default=MOST, show_default=True, help="how many characters the text may have, by what the one who answers can read"))):
        command = option(command)
    return command


def _order_told(asked_about, question: bool, told: Path | None, program: str | None, most: int):
    """The order of the skills asked about, as a file or a program tells it; None when neither is named. With `question` the text is printed."""
    from .order import ask, read, request
    if sum((question, told is not None, program is not None)) > 1:
        raise ValueError("one of --question, --told and --ask")
    pile, places, taken = asked_about
    if not pile:
        raise ValueError("there is nothing whose place has still to be said")
    if told is not None:
        return read(told.read_text(encoding="utf-8"), pile, places, taken)
    asked = request(pile, places, most=most)
    if asked.told:
        click.echo(asked.told, err=True)
    if program is not None:
        click.echo(f"asked: {program}. It may take a while; Ctrl-C ends it, and nothing is written.", err=True)
        return ask(program, asked, pile, places, taken)
    click.echo(asked.text, nl=False)
    return None


def _say_order(found) -> None:
    """Where each skill was put, and why, in the words of whoever said it: no program sees whether it is a good order, so a person reads it here."""
    for name, (of, why) in {**{n: (o, f"a heading: {w}") for n, (o, w) in found.headings.items()}, **found.skills}.items():
        click.echo(f"{name}  →  {of or 'the tree'}  ·  {why}")


def _nobody_said(exc, command: str) -> None:
    """What has to be typed, whole, by whoever reads this: exit 3, as a chain that waits."""
    q = shlex.quote
    many = len(exc.names) > 1
    click.echo(f"Nothing was written. This agent's tree is ordered by what its skills mean, and nobody has said what {', '.join(exc.names)} {'are' if many else 'is'} a part of. "
               f"Read {'their pages' if many else 'its page'}, then type one of these.", err=True)
    if exc.places:
        click.echo(f"\n{'All a' if many else 'A'} part of one that is there:\n  {command} --under <its name> --why '<what makes it a part of that>'", err=True)
        for name, line in exc.places.items():
            click.echo(f"    {name}: {line}", err=True)
    click.echo(f"\nA part of none{' of them' if exc.places else ', since nothing was given to this agent yet'}:\n  {command} --under {q(exc.root)} --why '<why it is a part of none>'", err=True)
    if many:
        click.echo(f"\nEach its own place: write the form the first prints into order.toml, filled in, and type the second:\n  {command} --question\n  {command} --told order.toml", err=True)
    click.echo(f"\nUnder the root, and nobody asked:\n  {command} --order as-given", err=True)
    raise SystemExit(3)


def _tree_options(command):
    from .order import BY_MEANING, ORDERS
    for option in reversed((
            click.option("--order", type=click.Choice(ORDERS), default=BY_MEANING, show_default=True,
                         help="how a skill given to the agent finds its place: under what it is a part of, said by whoever gives it, or under the root, unasked"),
            click.option("--map/--no-map", "map_", default=False, show_default=True, help="whether each node of its tree also holds a page of where in the tree one is; for large trees"))):
        command = option(command)
    return command


class CommandLast(click.Command):
    """A command whose last argument is another program's command line: its own options are read up to that command's
    first word and no further, so an option the two share is the program's from there on."""

    def parse_args(self, ctx, args):
        own = {flag for option in self.params if isinstance(option, click.Option) for flag in option.opts}
        before = sum(isinstance(p, click.Argument) for p in self.params) - 1      # the arguments ahead of the command
        i = words = 0
        while i < len(args) and args[i] != "--":
            if args[i] in own:                                                     # an option and its value
                i += 2
            elif args[i] == "--help" or args[i].split("=", 1)[0] in own:
                i += 1
            elif words == before:                                                  # the command's first word
                args = [*args[:i], "--", *args[i:]]
                break
            else:
                words, i = words + 1, i + 1
        return super().parse_args(ctx, args)


@click.group()
@click.version_option(__version__, message="cc %(version)s")
def main() -> None:
    """ChainCompiler — the umbrella over ACCC / CORCC / SCCC."""


@main.command()
def layers() -> None:
    """Print the stack."""
    click.echo("CC (ChainCompiler)")
    click.echo("  ACCC  — attention template (how to think)        → SKILL.md")
    click.echo("  CORCC — spoken reasoning that makes a decision    → SKILL.md  (HAS AC)")
    click.echo("  SCCC  — chains AC + CoR + regular skills          → SKILL.md  (HAS CoR, AC, skills)")
    click.echo("  each: catch grammar → LINT (syntax only) → compile .md → package <name>/SKILL.md")


@main.command()
def demo() -> None:
    """Construct a brand-new domain language (AC + CoR + SC) in one call."""
    with tempfile.TemporaryDirectory() as tmp:
        bundle = construct_language(
            "triage",
            ac_chain="[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ [FindWhatChanged] ⇒ |SetTheSeverity|",
            cor_persona=TRIAGE,
            db=str(Path(tmp) / "cc.db"),
            skills_dir=str(Path(tmp) / "skills"),
            out_dir=str(Path(tmp) / "dist"),
        )
        click.echo("══ CC.construct_language('triage') — minted a new cognition-language ══")
        click.echo(f"  AC  → {bundle.ac.parent.name}/SKILL.md   (how to think)")
        click.echo(f"  CoR → {bundle.cor.parent.name}/SKILL.md   (spoken reasoning → decision)")
        click.echo(f"  SC  → {bundle.sc.parent.name}/SKILL.md   (chains AC + CoR)")
        click.echo(f"\n  default sequence: {bundle.sequence}")
        click.echo("\n  ── the SC rollup (publishable, auto-loadable by any agent) ──")
        head = bundle.sc.read_text().splitlines()
        click.echo("\n".join("  " + ln for ln in head[:14]))
        click.echo("\n  A new domain language, pre-powered with AC + CoR by default. "
                   "That is the bandit's 'construct-chain-language' move.")


@main.command()
@click.argument("prompt_file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--out", "out_dir", default="dist", type=click.Path(path_type=Path),
              help="output dir for the compiled <cogid>/ skill")
@says_why
def persona(prompt_file: Path, out_dir: Path) -> None:
    """Compile a glyph-persona-program (e.g. BizziBee) → <cogid>/SKILL.md + legend.json.

    Parses the three layers — [VarDefs] legend, ⚙️ workflow, [ROLE] wrapper — into the
    artifacts the rest of ChainCompiler eats. Gates a legend chain via rulecatcher.
    """
    from chainaios.persona import compile_persona
    res = compile_persona(prompt_file.read_text(encoding="utf-8"), out_dir)
    click.echo(f"══ compiled persona '{res['name']}' ══")
    click.echo(f"  legend : {res['axes']} glyph axes → {res['legend']}")
    click.echo(f"  workflow: {res['steps']} ⚙️ steps")
    click.echo(f"  skill  : {res['skill']}")
    if res["gate"]:
        click.echo(f"  gate   : chain {res['gate']['chain']} → {res['gate']['verdict']} (rulecatcher)")


@main.command(name="persona-step")
@click.argument("skill_dir", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--advance", is_flag=True, help="the current step is performed: move to the next one")
@click.option("--confirm", is_flag=True, help="the user confirmed: at a loop step, go on to the terminal step")
@click.option("--restart", is_flag=True, help="begin the walk again from the first step")
def persona_step(skill_dir: Path, advance: bool, confirm: bool, restart: bool) -> None:
    """Walk a compiled persona's ⚙️ workflow: say which step to perform now, and move when it is performed.

    The walk is kept in the persona's folder (`walk.json`). A looping step sends it back for another round; the
    terminal step is reached with --confirm, and only after a whole round.
    """
    from chainaios.persona import walk_step
    try:
        now = walk_step(skill_dir, advance=advance, confirm=confirm, restart=restart)
    except (ValueError, FileNotFoundError) as exc:
        raise click.ClickException(str(exc))
    if now["done"]:
        click.echo(f"the walk is done after {now['round']} round(s)")
        return
    ctrl = f"  [{', '.join(now['ctrl'])}]" if now["ctrl"] else ""
    click.echo(f"round {now['round'] + 1} · step ⚙️{now['step']}{ctrl}")
    click.echo(now["do"])


@main.command("build")
@click.argument("file", type=click.Path(exists=True, path_type=Path))
@click.option("--out", "out_dir", default=".", type=click.Path(file_okay=False, path_type=Path), show_default=True,
              help="the folder the made thing's own folder is put in")
@click.option("--give", "agent_folder", type=click.Path(exists=True, file_okay=False, path_type=Path), default=None,
              help="the folder of an agent that holds it from now on; made again, it takes the place of the one before")
@_order_options
@click.option("--name", default=None, help="of an agent's sources: the name of its folder, which is the name it is called by (default: what its sources call it)")
@click.option("--with", "answers", multiple=True, type=click.Path(exists=True, dir_okay=False, path_type=Path), help="of an agent's sources: a file they ask you for, filled in")
@click.option("--replace", is_flag=True, help="of an agent's sources: make it again where it stands; its kb/ is kept, and the old folder whole beside it")
@click.option("--discard-grown", is_flag=True, help="with --replace: without what it grew since, which stays in the old folder")
@click.option("--question", is_flag=True, help="of an agent's sources: print the text that asks where each of its finished skills stands, and do nothing else")
@says_why
def build(file: Path, out_dir: Path, agent_folder: Path | None, under: str | None, why: str | None, order: str | None, name: str | None,
          answers: tuple[Path, ...], replace: bool, discard_grown: bool, question: bool) -> None:
    """Build the thing FILE tells: a workshop, a dinner, any kind of thing whose file says what it is made of and how its page looks.
    FILE is such a file, or the page of a thing made before. Everything is tried first, and what does not fit is named.

    FILE may also be the folder of an agent's sources, with an `agent.toml` in it: the agent is made into --out."""
    if file.is_dir():
        if agent_folder or under or why or order:
            raise ValueError("--give, --under, --why and --order are for a thing that is given to an agent, and this is a folder")
        _build_agent(file, out_dir, name, answers, replace, discard_grown, question)
        return
    if name or answers or replace or discard_grown or question:
        raise ValueError("--name, --with, --replace, --discard-grown and --question are for the folder of an agent's sources, and this is a file")
    from chaincompiler import slugify
    from chaincompiler.kind import Thing
    thing = Thing.load(file)
    gba = None
    if agent_folder is not None:
        from .gba import GIVEN, _held_tree, give_skill, load_gba, names_held, places_in, refuse_by_hand, settings_of, skills_held
        from .order import BY_MEANING, NobodySaid, unfilled
        gba = load_gba(agent_folder)
        refuse_by_hand(gba)
        before = gba.root.parent / f".{gba.root.name}.src" / GIVEN / thing.name / "SKILL.md"
        stood = Thing.made(before) if before.is_file() else None
        if thing.name in names_held(gba) and stood != thing.kind.title:
            raise ValueError(f"nothing was made: {agent_folder.name} holds {thing.name!r} already, "
                             + (f"a {stood}, and this is a {thing.kind.title}" if stood else "and it was not made by this command")
                             + ", so this would take it away. Give yours another `name`")
        holds = skills_held(gba)
        lacks = [said for said in thing.kind.named(thing.found) if slugify(said) not in holds]
        if lacks:
            raise ValueError(f"nothing was made: {agent_folder.name} has no {', no '.join(map(repr, lacks))}. It holds: "
                             + ", ".join(sorted(holds)))
        if why and (unfilled(why) or not under):
            raise ValueError("nothing was made: `--why` says what makes it a part of the node named with `--under`, in words of your own")
        if stood is None and not under and (order or settings_of(_held_tree(gba))["order"]) == BY_MEANING:         # asked before the page is made
            _nobody_said(NobodySaid([thing.name], places_in(_held_tree(gba)), _held_tree(gba).root.name),
                         shlex.join(["chaincompiler", "build", str(file), *(["--out", str(out_dir)] if str(out_dir) != "." else []), "--give", str(agent_folder)]))
    page = thing.make(out_dir)
    click.echo(f"{thing.name}: a {thing.kind.title}  →  {page}")
    if gba is not None:
        for given in give_skill(gba, page.parent, again=stood is not None, **({"under": under, "why": why} if stood is None else {}), order=order):
            click.echo(f"  {agent_folder.name} holds it now  ·  [{given['coord']}] {given['name']}")
            for copy in given["kept_beside"]:
                click.echo(f"  what you had changed in the one before is kept: {copy}")


@main.group()
def chain() -> None:
    """A chain that says what each step requires and makes: make one, and lay chains side by side."""


@chain.command("new")
@click.argument("file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--out", "out_dir", default=".", type=click.Path(file_okay=False, path_type=Path), show_default=True, help="the folder its skills are put in")
@says_why
def chain_new(file: Path, out_dir: Path) -> None:
    """Make the chain FILE tells: a skill for each step, and one over them that says what the whole requires and makes."""
    from .chain import make
    page, whole = make(file, out_dir)
    click.echo(f"{whole.name}  →  {page}")
    click.echo(f"  from outside: {', '.join(whole.requires) or 'nothing'}  ·  it makes: {', '.join(whole.makes)}")


def _gone(word: str) -> click.Command:
    """A word of before 0.8.22: it says what to do instead, and does nothing."""
    @click.command(word, hidden=True, context_settings={"ignore_unknown_options": True, "help_option_names": []})
    @click.argument("rest", nargs=-1, type=click.UNPROCESSED)
    def gone(rest: tuple[str, ...]) -> None:
        raise click.UsageError(
            f"`chain {word}` is gone since 0.8.22, and nothing was done: ChainCompiler writes chains and checks them, and keeps nothing of how far one is. "
            "Follow the chain's page. Where it needs something from a person, stop and ask them. A chain made before still names this word on its page: "
            "make it again. `.chaincompiler-run.json` and `chaincompiler-answers.json` are read by nothing any more, and are yours to keep or delete.")
    return gone


for _word in ("stand", "make", "give", "back", "who"):
    chain.add_command(_gone(_word))


@chain.command("beside")
@click.argument("folders", nargs=-1, required=True, type=click.Path(exists=True, path_type=Path))
@says_why
def chain_beside(folders: tuple[Path, ...]) -> None:
    """Lay skills and chains side by side: each part one requires that none makes, and each one makes that none requires. It goes by the
    names alone, so one name for two things looks joined, and two names for one look open."""
    from chaincompiler.level import Level, beside
    levels = [Level.of(f) for f in folders]
    told = beside(levels)
    for word, line in (("unmade", "required, and none of these makes it"), ("unrequired", "made, and none of these requires it")):
        for part, names in told[word].items():
            click.echo(f"{part}  ·  {line}: {', '.join(names)}")
    dumb = [lv.name for lv in levels if not lv.says()]
    if dumb:
        click.echo(f"say neither what they require nor what they make: {', '.join(dumb)}")


# ── the self-interpreter's three (chainaios.si) ──
_WHERE = click.option("--where", default=".", type=click.Path(exists=True, file_okay=False), show_default=True, help="the folder you work in: names in a text, and `--into`, are told from it")


def _tell(answer) -> None:
    """Print an answer; exit 0 where it was done or is right, 1 where not."""
    click.echo(str(answer))
    raise SystemExit(0 if answer.ok else 1)


@main.command("how")
@click.argument("what", default="")
@click.argument("step", default="")
@_WHERE
def how_cmd(what: str, step: str, where: str) -> None:
    """How a thing is made: with nothing, what can be made; with WHAT, when one wants it and its first step; with STEP, that step."""
    from .si import answers
    _tell(answers.how(what, step, where))


@main.command("make", context_settings={"ignore_unknown_options": True, "allow_extra_args": True})
@click.argument("what")
@click.argument("text", required=False)
@click.option("--into", default="", help="the folder it goes in; an agent's folder takes it into its tree. Without it the text is checked, and nothing is written")
@_WHERE
@click.pass_context
def make_cmd(ctx: click.Context, what: str, text: str | None, into: str, where: str) -> None:
    """Make a WHAT from its TEXT, a file, or `-` for what is typed in. It says what is wrong, what is still missing, or where the thing is."""
    if Path(what).suffix in (".toml", ".md"):                             # up to 0.8.18 `make <file>` was what `build <file>` is
        raise click.UsageError(f"`make` is `build` now: {shlex.join(['chaincompiler', 'build', what, *filter(None, [text]), *ctx.args])}")
    if ctx.args:
        raise click.UsageError(f"`make` takes a WHAT, a TEXT, --into and --where, and not {shlex.join(ctx.args)}")
    from .si import answers
    if text and text != "-" and not Path(text).is_file():
        raise click.UsageError(f"there is no file {text!r}. TEXT is a file, or `-` for what is typed in")
    said = "" if not text else sys.stdin.read() if text == "-" else Path(text).read_text(encoding="utf-8")
    _tell(answers.make(what, said, into, where))


@main.command("check")
@click.argument("folder", type=click.Path(exists=True, file_okay=False))
def check_cmd(folder: str) -> None:
    """Look at everything in FOLDER that was made here: right, or what is wrong and how it is mended."""
    from .si import answers
    _tell(answers.check(folder))


@main.group()
def compiler() -> None:
    """Compile a compiler from one file, and a family of compilers from its members."""


@compiler.command("new")
@click.argument("file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--family", "family_file", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None,
              help="the family the compiler is one of: FILE is then the filled-in form, what the family shares left out")
@click.option("--out", "out_dir", default=".", type=click.Path(file_okay=False, path_type=Path), show_default=True,
              help="the folder the compiler's own folder is made in")
@says_why
def compiler_new(file: Path, family_file: Path | None, out_dir: Path) -> None:
    """Make a chain compiler from FILE: how a new kind of chain is read, how it is written, its examples, and what it must
    refuse. It is tried first; one that refuses an example, or takes a chain it must refuse, is not written."""
    from chaincompiler.compiler import ChainCompiler, installed_as, make_package, read_spec
    from chaincompiler.family import Family
    spec = read_spec(file)
    made = Family.load(family_file).fill(spec) if family_file else ChainCompiler.of(spec)
    folder = make_package(made, out_dir)
    taken = sum(len(given) for given in made.examples.values())
    click.echo(f"{made.name}: it compiles {made.one}  →  {folder}")
    click.echo(f"  tried: it takes its {taken} example(s), refuses each with an arrow taken out, and refuses "
               f"{len(made.refuses)} chain(s) it must")
    there, stood_on = installed_as(made.name, folder)
    if not there:
        click.echo(f"  use it: pip install -e {folder}  ·  {made.name} package <name> '<chain>' --out <folder>")
        return
    click.echo(f"  {made.name} is installed here already: {'; '.join(there)}")
    if stood_on:
        click.echo("  the made one stands on that itself, so under this name it can never be used beside it")
        click.echo(f"  to use it: give it another `name` in {file}, and make it again")
        return
    at, own = shlex.quote(str(folder)), shlex.quote(f"{folder}/.venv")
    click.echo("  in one environment only one of the two can answer, and nothing would say which; yours answers in one of its own:")
    click.echo(f"    {shlex.quote(sys.executable)} -m venv {own}")
    click.echo(f"    {own}/bin/pip install -e {at}")
    click.echo(f"    {own}/bin/{made.name} package <name> '<chain>' --out <folder>")
    click.echo(f"  or, for both in one environment: give it another `name` in {file}, and make it again")


@compiler.command("use")
@click.argument("compiler_file", metavar="COMPILER", type=click.Path(exists=True, path_type=Path))
@click.argument("name")
@click.argument("chain")
@click.option("--out", "out_dir", default=".", type=click.Path(file_okay=False, path_type=Path), show_default=True,
              help="the folder the skill's folder is made in")
@says_why
def compiler_use(compiler_file: Path, name: str, chain: str, out_dir: Path) -> None:
    """Compile CHAIN to a skill NAME with COMPILER: a compiler's file, a made compiler's folder, or its page (`SKILL.md`)
    wherever it stands, an agent's tree among the places. The compiler need not be installed."""
    from chaincompiler.command import compile_one
    from chaincompiler.compiler import ChainCompiler
    click.echo(str(compile_one(ChainCompiler.load(compiler_file), name, chain, out_dir)))


@compiler.command("family")
@click.argument("name")
@click.argument("compilers", nargs=-1, required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--out", "out_dir", default=".", type=click.Path(file_okay=False, path_type=Path), show_default=True,
              help="the folder the family's two files are written in")
@says_why
def compiler_family(name: str, compilers: tuple[Path, ...], out_dir: Path) -> None:
    """Find what COMPILERS share and what each fills in, and write the maker of such compilers: NAME.toml, and
    NAME-form.toml, which asks for the rest. Each of COMPILERS is a compiler's file or a made compiler's folder."""
    from chaincompiler.compiler import ChainCompiler
    from chaincompiler.family import write_family
    family, _ = write_family(name, [ChainCompiler.load(path) for path in compilers], out_dir)
    click.echo(f"{name}: the family of {', '.join(family.members)}")
    click.echo(f"  they share:     {', '.join(family.shared)}")
    click.echo(f"  each fills in:  {', '.join(family.fills)}")
    if family.may_fill:
        click.echo(f"  and may:        {', '.join(family.may_fill)}")
    click.echo(f"  a new one: fill in {out_dir / (name + '-form.toml')}, then chaincompiler compiler new <it> --family "
               f"{out_dir / (name + '.toml')}")


@main.group()
def gba() -> None:
    """General BanditAgent — a persistent AIOS dir an agent goes to and BECOMES."""


@gba.command("new")
@click.argument("domain")
@click.argument("root", type=click.Path(path_type=Path))
@click.option("--atom", "-a", "atoms", multiple=True, required=True,
              help="an attention chain, named: -a 'read-change=[ReadTheDiff] ⇒ [FindTheRisk] ⇒ |SayWhatItDoes|', "
                   + IN_A_LINE + ". Give -a once per chain, every chain the agent starts with. A chain written without a name is called "
                   "<domain>-attention.")
@click.option("--persona-json", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None,
              help="JSON {name, blurb, moves:[{name, cues:[...]}]} — the agent's own chain of reasoning, in place of the "
                   "default bandit")
@click.option("--role", "role_file", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None,
              help="a text file: who the agent is, its CLAUDE.md. `personacc role <persona>` writes one")
@click.option("--rules", "rules_dir", type=click.Path(exists=True, file_okay=False, path_type=Path), default=None,
              help="a folder of rules (*.md): each stands beside the four every agent has, or in place of the one whose "
                   "file name it carries")
@_tree_options
@says_why
def gba_new(domain: str, root: Path, atoms: tuple[str, ...], persona_json: Path | None, role_file: Path | None,
            rules_dir: Path | None, order: str, map_: bool) -> None:
    """Emit a persistent GBA AIOS at ROOT (CLAUDE.md + live tree + index + kb), holding every chain given with -a
    under the name given to it."""
    from .gba import default_rule_blocks, make_gba, refuse_where_one_stands
    refuse_where_one_stands(root)
    rules = None
    if rules_dir:
        own = {p.name: p.read_text(encoding="utf-8") for p in sorted(rules_dir.glob("*.md"))}
        if not own:
            raise ValueError(f"{rules_dir} holds no rule: a rule is a file ending in .md")
        rules = {**default_rule_blocks(domain), **own}
    g = make_gba(domain, root, atoms=list(atoms), persona=_persona_from(persona_json), rule_blocks=rules,
                 role_block=role_file.read_text(encoding="utf-8") if role_file else None, order=order, map=map_)
    click.echo(f"══ GBA '{domain}' → {g.root} ══")
    click.echo(f"  closed={g.closed}  ·  {g.report['indexed_skills']} skills indexed  ·  persona: CLAUDE.md")
    click.echo(f"  become it: cd {g.root} and run an agent there.")
    if g.report.get("recorded") is False:
        click.echo(f"  not on the record of made agents: {g.report.get('record_error')}")
    advise(domain, atoms)


def _persona_from(persona_json: Path | None):
    """The persona a `--persona-json` file states, or None when none was given."""
    if persona_json is None:
        return None
    import json as _json
    from corcc.notation import Move, PersonaSpec
    try:
        spec = _json.loads(Path(persona_json).read_text())
        return PersonaSpec(name=spec["name"], blurb=spec.get("blurb", ""),
                           moves=tuple(Move(m["name"], tuple(m.get("cues", []))) for m in spec["moves"]))
    except (ValueError, KeyError, TypeError) as exc:
        raise click.UsageError(f"{persona_json} is no persona: it needs a name and moves, each with a name ({exc})")


@gba.command("mint")
@click.argument("root", type=click.Path(exists=True, path_type=Path))
@click.argument("name")
@click.argument("atoms", nargs=-1, required=True)
@click.option("--persona-json", type=click.Path(exists=True, path_type=Path), default=None,
              help="JSON {name, blurb, moves:[{name, cues:[...]}]} — the minted agent's own chain of reasoning, "
                   "in place of the default bandit.")
@says_why
def gba_mint(root: Path, name: str, atoms: tuple[str, ...], persona_json: Path | None) -> None:
    """Mint NAME as a sibling agent of the GBA at ROOT: an agent of its own in the folder beside ROOT, holding
    ATOMS as its attention chains, and one route to it placed in ROOT's tree. Refused unless minting was granted to
    the agent at ROOT (an accepted `mint-grant` request, goldenreq, which a person files and accepts)."""
    from .gba import load_gba, spawn_sibling
    g = load_gba(root)
    made = spawn_sibling(g, name, list(atoms), persona=_persona_from(persona_json))
    click.echo(f"minted '{name}' → {made.root}  (closed={made.closed}; its route in this agent's tree: "
               f"{made.report['route']})")
    click.echo(f"  become it: Read {made.root.name}/CLAUDE.md beside this agent's folder.")
    advise(name, atoms)


@gba.command("construct")
@click.argument("root", type=click.Path(exists=True, path_type=Path))
@click.argument("name")
@click.argument("atoms", nargs=-1, required=True)
@click.option("--persona-json", type=click.Path(exists=True, path_type=Path), default=None,
              help="JSON {name, blurb, moves:[{name, cues:[...]}]} — seat a bespoke CoR "
                   "(the melt-gauge) instead of the default bandit. This is how a walked "
                   "SDNA_Synth places a character with its OWN persona, not the selector.")
@says_why
def gba_construct(root: Path, name: str, atoms: tuple[str, ...],
                  persona_json: Path | None) -> None:
    """Mint a new chain system NAME into the GBA at ROOT (persists into the tree + re-indexes). Each of ATOMS is an
    attention chain, named ('<name>=<chain>') or alone, when it is called NAME-attention.

    With --persona-json, the placed character gets a bespoke chain-of-reasoning seat (its own
    melt-gauge) rather than the generic ChainSelector — the operational half of SDNA_Synth."""
    from .gba import load_gba, construct_into
    persona = _persona_from(persona_json)
    g = load_gba(root)
    sysd = construct_into(g, name, list(atoms), persona=persona)
    seat = persona.name if persona else "bandit (default selector)"
    click.echo(f"constructed '{name}' → {sysd.sc.parent.name}  (CoR seat: {seat}; "
               f"{g.report['indexed_skills']} skills now)")
    advise(name, atoms)


@gba.command("give")
@click.argument("root", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument("skills", nargs=-1, required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@_order_options
@_answer_options
@click.option("--again", is_flag=True, default=False, help="put one that was given before in place of the one it holds; it keeps its place")
@says_why
def gba_give(root: Path, skills: tuple[Path, ...], under: str | None, why: str | None, order: str | None, question: bool, told: Path | None,
             program: str | None, most: int, again: bool) -> None:
    """Give the GBA at ROOT each skill whose folder is named in SKILLS, made by whatever compiler: a ritual, a compiled
    skill chain, a compiler that was made (its folder is a skill too). The agent holds a copy of the page and rebuilds
    without the folder it came from. A tree ordered by what its skills mean takes one when somebody has said what it is a part of."""
    from .gba import asked_about, give_skill, load_gba
    from .order import NobodySaid
    g = load_gba(root)
    if question or told or program:
        if under or order:
            raise ValueError("--under and --order say the place themselves: leave them out with --question, --told and --ask")
        order = _order_told(asked_about(g, skills, again=again), question, told, program, most)
        if question:
            return
    try:
        held = give_skill(g, *skills, under=under, again=again, why=why, order=order)
    except NobodySaid as exc:
        _nobody_said(exc, shlex.join(["chaincompiler", "gba", "give", str(root), *map(str, skills), *(["--again"] if again else [])]))
    for given in held:
        click.echo(f"gave [{given['coord']}] {given['name']}")
        for copy in given["kept_beside"]:
            click.echo(f"      the one it replaces was changed since it was given, or left no sign by which to tell: it is kept as {copy}")
        if given["left"]:
            click.echo(f"      its page alone is given; beside it stood {', '.join(given['left'])}")
    if told or program:
        _say_order(order)
    click.echo(f"  {g.report['indexed_skills']} skills now")


@gba.command("search")
@click.argument("root", type=click.Path(exists=True, path_type=Path))
@click.argument("query")
@click.option("--scope", "scope_coord", default=None,
              help="restrict to a coordinate subtree, e.g. --scope 0.1 (where you are = what you see)")
@click.option("--newest", "newest_only", is_flag=True, default=False,
              help="forward only the newest version per logical skill (the self-expansion routing)")
@says_why
def gba_search(root: Path, query: str, scope_coord: str | None, newest_only: bool) -> None:
    """Select's search half: BM25 over the GBA's live tree, optionally scoped + newest-version-routed. Under each hit
    it prints the hit's `SKILL.md`, relative to ROOT, which is what the Read tool is given to open it."""
    from .gba import load_gba, search
    g = load_gba(root)
    hits = search(g, query, scope_coord=scope_coord, newest_only=newest_only)
    if not hits:
        click.echo("  (no hits)")
    base = Path(root).resolve()
    for h in hits:
        click.echo(f"  [{h.get('coord','') or '–'}] {h['name']:28s} — {h.get('description','')}")
        where = h.get("path")
        if where:
            body = Path(where)
            body = body if body.name == "SKILL.md" else body / "SKILL.md"
            body = body if body.is_absolute() else base / body
            try:
                shown = body.resolve().relative_to(base).as_posix()
            except ValueError:
                shown = str(body)
            click.echo(f"      Read {shown}")


@gba.command("check")
@click.argument("root", type=click.Path(exists=True, path_type=Path))
@says_why
def gba_check(root: Path) -> None:
    """Re-check the GBA at ROOT is closed: its bodies present, its tree the manifest's and valid, no skill outside the
    tree, its frontmatter parsing, no body edited by hand (exit 1 if not)."""
    from .gba import check_gba
    r = check_gba(root)
    click.echo(f"closed={r['closed']}  ·  {r['skills']} skills  ·  {len(r['violations'])} violations  ·  "
               f"{len(r['missing_sources'])} missing sources  ·  tree matches manifest={r['tree_matches_manifest']}  ·  "
               f"{len(r['unlisted_skills'])} unlisted skills  ·  {len(r['unparsed_frontmatter'])} unparsed frontmatter"
               f"  ·  {len(r['edited_bodies'])} edited bodies  ·  {len(r['changed_by_hand'])} changed by hand")
    for kind in ("violations", "missing_sources", "unlisted_skills", "unparsed_frontmatter", "edited_bodies", "changed_by_hand"):
        for item in r[kind]:
            click.echo(f"  {kind}: {item}")
    if r["unsaid"]:
        click.echo(f"  no fault: {len(r['unsaid'])} skills stand under the root and nobody has said what they are a part of: chaincompiler tree order {shlex.quote(str(root))} --ask <a program>")
    if r["changed_by_hand"]:
        click.echo(f"  to keep what was changed: chaincompiler gba keep {root}  ·  to have it as it was made: chaincompiler gba rebuild {root} --keep-mine-beside")
    raise SystemExit(0 if r["closed"] else 1)


@gba.command("keep")
@click.argument("root", type=click.Path(exists=True, file_okay=False, path_type=Path))
@says_why
def gba_keep(root: Path) -> None:
    """Keep what was changed by hand in the GBA at ROOT: its CLAUDE.md, a lord's and its rules, each whole as it stands, go into its
    manifest, so that every giving, constructing and rebuilding after writes them back word for word."""
    from .gba import keep_by_hand
    kept = keep_by_hand(root)
    click.echo(f"kept: {', '.join(kept)}" if kept else "nothing was changed by hand, so there is nothing to keep")


@gba.command("rebuild")
@click.argument("root", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--keep-mine-beside", is_flag=True, help="copy each file changed by hand beside itself, as <its name>.mine, and write the agent as it was made")
@click.option("--order", type=click.Choice(["by-meaning", "as-given"]), default=None, help="from now on, how a skill given to it finds its place")
@click.option("--map/--no-map", "map_", default=None, help="from now on, whether each node holds a page of where in the tree one is")
@says_why
def gba_rebuild(root: Path, keep_mine_beside: bool, order: str | None, map_: bool | None) -> None:
    """Write the GBA at ROOT again from its own manifest, its sources beside it (exit 1 when its tree has violations). What was
    changed by hand is refused, and `gba keep` keeps it."""
    from .gba import by_hand, load_gba, rebuild_gba
    if keep_mine_beside:
        for name in by_hand(load_gba(root)):
            click.echo(f"{name} is kept beside itself, as {Path(name).name}.mine, or the next free name of that kind")
    viol, n, lords = rebuild_gba(root, mine_beside=keep_mine_beside, order=order, map=map_)
    click.echo(f"rebuilt {Path(root).name}: {n} skills indexed · {lords} lords · {viol} violations")
    raise SystemExit(0 if viol == 0 else 1)


@gba.command("hba")
@click.argument("domain")
@click.argument("root", type=click.Path(path_type=Path))
@click.option("--atom", "-a", "atoms", multiple=True, required=True,
              help="an attention chain for the HBA's tree, " + IN_A_LINE)
@_tree_options
@says_why
def gba_hba(domain: str, root: Path, atoms: tuple[str, ...], order: str, map_: bool) -> None:
    """Emit an HBA AIOS at ROOT: a GBA + select/construct seat subagents + the dispatch protocol."""
    from .gba import refuse_where_one_stands
    from .hba import make_hba
    refuse_where_one_stands(root)
    h = make_hba(domain, root, atoms=list(atoms), order=order, map=map_)
    click.echo(f"══ HBA '{domain}' → {h.root} ══")
    click.echo(f"  seats (subagents): {', '.join(f'{seat}.md' for seat in h.seats())}")
    click.echo(f"  dispatch protocol: .claude/rules/01-hba-dispatch.md  ·  base GBA tree + index")
    advise(domain, atoms)


@main.command("parts")
@click.argument("file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--out", "out_dir", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="the folder it is made in: one that is not there, or empty")
@says_why
def parts_cmd(file: Path, out_dir: Path) -> None:
    """A thing's view of its own parts: FILE is JSON, {part: {about, chains: [...]}}; each part becomes a closed chain
    system, and one tree stands over all of them. Exits 1 when it does not close."""
    import json
    from .bandit import hierarchicalize
    try:
        held = json.loads(file.read_text(encoding="utf-8"))
        parts = {name: (said["about"], list(said["chains"])) for name, said in held.items()}
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError(f"{file} names no parts: each needs what it is, `about`, and its `chains` ({exc})")
    if not parts or not all(chains for _, chains in parts.values()):
        raise ValueError(f"{file} names no part, or one with no chain")
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError(f"{out_dir} holds something already, and nothing is written over it")
    view = hierarchicalize(workdir=out_dir, components=parts)
    for system in view.systems:
        click.echo(f"  {system.domain}: closed={system.closed}  ·  {system.report['sequence']}")
    click.echo(f"closed={view.closed}  ·  {len(view.systems)} parts  ·  one tree over them: {view.tree_root}")
    raise SystemExit(0 if view.closed else 1)


@main.group()
def aios() -> None:
    """The general AIOS: make one, adopt a folder as it stands, check it, and walk its choice points."""


def _show(a) -> None:
    import json
    click.echo(json.dumps({"root": str(a.root), "case": a.case, "written": a.written, **{
        k: a.manifest.get(k) for k in ("name", "domain", "main", "dev", "workspace", "dev_space", "kb")},
        "choices": a.choices},
        indent=2, ensure_ascii=False))


@aios.command("new")
@click.argument("folder", type=click.Path(path_type=Path))
@click.option("--domain", default="", help="what it is made to be")
@click.option("--main", default=None, help="its starting skillchain")
@click.option("--dev", default=None, help="its development skillchain")
@click.option("--choice", "choices", multiple=True, help="a choice point of its starting skillchain (a node's name)")
@click.option("--dev-space", default=None, help="the worktree of its repository where its program changes")
@says_why
def aios_new(folder: Path, domain: str, main: str | None, dev: str | None, choices: tuple[str, ...],
             dev_space: str | None) -> None:
    """Make a new AIOS in FOLDER: its CLAUDE.md, its .claude/, its workspace, its kb/ and its aios.json."""
    from .aios import Aios, Refused
    try:
        _show(Aios.make(folder, domain=domain, main=main, dev=dev, choices=choices, dev_space=dev_space))
    except Refused as exc:
        raise click.ClickException(str(exc))


@aios.command("adopt")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--main", default=None, help="its starting skillchain, when its CLAUDE.md names none")
@click.option("--dev", default=None, help="its development skillchain, when its CLAUDE.md names none")
@click.option("--choice", "choices", multiple=True, help="a choice point (a node's name); default: the choice steps "
              "of its starting skillchain")
@click.option("--dev-space", default=None, help="the worktree of its repository where its program changes")
@click.option("--dry-run", is_flag=True, default=False, help="write nothing, not even aios.json; show what adopt "
              "would record")
@says_why
def aios_adopt(folder: Path, main: str | None, dev: str | None, choices: tuple[str, ...], dev_space: str | None,
               dry_run: bool) -> None:
    """Adopt FOLDER as it stands: write only its aios.json and record it — nothing else in it is written, moved or
    removed."""
    from .aios import Aios, Refused
    try:
        _show(Aios.adopt(folder, main=main, dev=dev, choices=choices or None, dev_space=dev_space,
                         write=not dry_run))
    except Refused as exc:
        raise click.ClickException(str(exc))


@aios.command("show")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@says_why
def aios_show(folder: Path) -> None:
    """Print what the AIOS at FOLDER's manifest names: its two places, its chains and its choice points."""
    from .aios import Aios
    try:
        _show(Aios.load(folder))
    except FileNotFoundError as exc:
        raise click.ClickException(str(exc))


@aios.command("check")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@says_why
def aios_check(folder: Path) -> None:
    """Run every installed detector's check and the manifest's own on the AIOS at FOLDER; exit 1 on an error."""
    from .aios import Aios
    try:
        r = Aios.load(folder).check()
    except FileNotFoundError as exc:
        raise click.ClickException(str(exc))
    errors = sum(f["level"] == "error" for f in r["findings"])
    click.echo(f"ok={r['ok']}  ·  case {r['case']}  ·  {len(r['findings'])} findings, {errors} errors")
    for f in r["findings"]:
        click.echo(f"  {f['level']} {f['kind']} at {f['at']}: {f['detail']}" + (f" — why: {f['why']}" if f.get("why") else "")
                   + (f" — fix: {f['fix']}" if f["fix"] else ""))
    raise SystemExit(0 if r["ok"] else 1)


@aios.command("choose")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument("node")
@says_why
def aios_choose(folder: Path, node: str) -> None:
    """Recall the options of the choice point NODE, best-graded first (an option last graded ❌ is left out)."""
    from .aios import Aios
    a = Aios.load(folder)
    ranked = a.best(node)
    if not ranked:
        click.echo(f"  (no option under {node} — write the gap: chaincompiler aios gap {folder} {node} \"<what>\")")
    for o in ranked:
        click.echo(f"  {o.get('grade') or '·'} [{o.get('coord') or '–'}] {o['name']}")


@aios.command("grade")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument("node")
@click.argument("option")
@click.argument("mark")
@click.argument("note", required=False, default="")
@says_why
def aios_grade(folder: Path, node: str, option: str, mark: str, note: str) -> None:
    """Write a run's graded note (MARK: 🏆 ✅ ⚠️ ❌) against the OPTION of NODE it ran."""
    from .aios import Aios, Refused
    try:
        click.echo(str(Aios.load(folder).grade(node, option, mark, note)))
    except Refused as exc:
        raise click.ClickException(str(exc))


@aios.command("gap")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument("node")
@click.argument("what")
@says_why
def aios_gap(folder: Path, node: str, what: str) -> None:
    """Write down for the dev space what no option of NODE covered; nothing is built in the run."""
    from .aios import Aios
    click.echo(str(Aios.load(folder).gap(node, what)))


@main.group()
def agent() -> None:
    """The agent slot: seat an agent made here, and hand a seated agent a task."""


@agent.command("seat")
@click.argument("folder", type=click.Path(file_okay=False, path_type=Path))
@click.option("--scope", type=click.Choice(["user", "project"]), default="user",
              help="where its binding is recorded: the user's configuration folder, or a project's .claude/")
@click.option("--project", type=click.Path(file_okay=False, path_type=Path), default=None,
              help="the project, for --scope project (default: here)")
@click.option("--make-default", is_flag=True, default=False, help="make this agent the binding's default")
@click.option("--build-tool", is_flag=True, default=False, hidden=True)
@click.option("--admit-settings", is_flag=True, default=False,
              help="seat a folder that brings Claude Code settings of its own (.claude/settings.json), once you have read "
                   "them: every session of the agent loads them")
@click.option("--keep-mine-beside", is_flag=True, help="copy a launcher or settings changed by hand beside itself, as <its name>.mine, and seat anew")
@click.option("--check", is_flag=True, help="write nothing: say whether this seat would be refused, and why; FOLDER may not be there yet")
@click.option("--desk", type=click.Path(file_okay=False, path_type=Path), default=None,
              help="the one folder it works in when a person starts it, wherever they stand (default: the folder they start "
                   "it from)")
def agent_seat(folder: Path, scope: str, project: Path | None, make_default: bool, build_tool: bool,
               admit_settings: bool, keep_mine_beside: bool, check: bool, desk: Path | None) -> None:
    """Write the launcher and settings of the agent at FOLDER — any AIOS with a manifest — beside it, and record its
    binding."""
    import json
    from .slot import Refused, seat
    if build_tool:
        raise click.UsageError("`--build-tool` is gone since 0.8.22, and nothing was seated: the tool server it loaded ran any Python it was sent. "
                               "Leave the option out. The agent uses `chaincompiler`, and Python over the packages, inside its sandbox.")
    try:
        report = seat(folder, scope=scope, project=project, make_default=make_default,
                      admit_settings=admit_settings, desk=desk, mine_beside=keep_mine_beside, check=check)
    except Refused as exc:
        click.echo(json.dumps({"ok": False, "why": str(exc)}, indent=2))
        raise SystemExit(1)
    click.echo(json.dumps(report, indent=2))


@agent.command("record")
@click.argument("source", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def agent_record(source: Path) -> None:
    """Carry the agents a seated agent recorded in SOURCE (its kb/made-agents.json) into the user's record; exits 1,
    saying why, when that record cannot be written."""
    import json
    from .record import carry, record_path, unread
    why = unread(source)
    if why:
        raise click.ClickException(why)
    try:
        carried = carry(source)
    except OSError as exc:
        raise click.ClickException(f"the record of made agents, {record_path()}, could not be written: {exc}")
    click.echo(json.dumps({"carried": [r["root"] for r in carried]}, indent=2))


@agent.command("look")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
def agent_look(folder: Path) -> None:
    """What the launcher of the agent at FOLDER asks before it starts Claude Code there, and it starts nothing itself: exits 1, saying
    why, where your login or a key would go to an address it does not belong to, or where the folder's settings came or changed since the
    seat; else prints a line `leave <name>` for each variable the launcher has to leave out,
    and `with <settings>` where the project names plugins, or a page outside the folder would let the agent write anywhere, which this start is
    to keep off. Its last line, `looked 1`, is what the launcher waits for: an end without it is no answer. CHAINCOMPILER_LOGIN_TO holds the addresses
    your login may go to."""
    import os
    import shlex
    from .slot import LOGIN_TO_ENV, PROJECT_ENV, Refused, look, notices, settings_for
    folder = folder.resolve()
    launcher = folder.parent / f"run-{folder.name}"
    project = Path(os.environ[PROJECT_ENV]).resolve() if os.environ.get(PROJECT_ENV) else None
    try:
        env, _, why, _ = look(folder, dict(os.environ), tuple(os.environ.get(LOGIN_TO_ENV, "").split()),
                              f"env {LOGIN_TO_ENV}={{}} {shlex.quote(str(launcher))}", project=project)
    except Refused as exc:                                     # what lies there cannot be read, or is too much to be
        why = str(exc)
    if why:
        raise click.ClickException(why)
    for name in sorted(set(os.environ) - set(env)):
        click.echo(f"leave {name}")
    settings = settings_for(folder, project)[0]
    if settings:
        click.echo(f"with {settings}")
    for told in notices(folder, project, env):
        click.echo(f"{launcher.name}: {told}", err=True)
    click.echo("looked 1")                                                        # the answer: a version that doesn't ask all this cannot say it


@agent.command("tidy", hidden=True)
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument("transcript", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def agent_tidy(folder: Path, transcript: Path) -> None:
    """What the launcher does once the agent of a call has ended: the keys it was started with are taken out of what was said, since the
    program that called may be gone by then."""
    import os
    from .slot import tidy
    tidy(folder.resolve(), transcript, dict(os.environ))


@agent.command("call")
@click.argument("task", required=False)
@click.option("--task-file", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None)
@click.option("--project", type=click.Path(file_okay=False, path_type=Path), default=None,
              help="the folder the agent makes things in (default: here)")
@click.option("--name", default=None, help="which bound agent, when the binding holds more than one")
@click.option("--timeout", type=int, default=3600, help="seconds before the call is stopped")
@click.option("--model", default=None, help="the model it is to run on (default: the agent's own choice)")
@click.option("--at", default=None, help="the address that model is reached at, http(s)://…; it is given no login and no key of "
                                         "yours but the one --key-from names")
@click.option("--key-from", default=None, metavar="VARIABLE", help="which variable of your environment holds the key for --at, 8 characters at least. What a server "
                   "says back is cleaned of it here; Claude Code's own record of the session, in its configuration folder, is not")
@click.option("--login-to", multiple=True, metavar="ADDRESS", help="an address other than Anthropic's own that your login may go to; "
                                                                  "a call that would send it to one is refused without this")
def agent_call(task: str | None, task_file: Path | None, project: Path | None, name: str | None,
               timeout: int, model: str | None, at: str | None, key_from: str | None, login_to: tuple[str, ...]) -> None:
    """Hand a bound agent a TASK and print what it made; exits 1 when the call is refused or did not succeed. The answer names
    the model that gave it, and says in `state` and `wants` how the call ended and what it wants of a person."""
    import json
    from .slot import Refused, call
    text = task_file.read_text() if task_file else task
    if not text:
        raise click.UsageError("give the task, or --task-file")
    try:
        report = call(text, project=project, name=name, timeout=timeout, model=model, at=at, key_from=key_from,
                      login_to=login_to)
    except Refused as exc:
        click.echo(json.dumps({"ok": False, "state": exc.state, "why": str(exc), "wants": list(exc.wants)}, indent=2))
        raise SystemExit(1)
    click.echo(json.dumps(report, indent=2))
    raise SystemExit(0 if report["ok"] and report["done"] is not False else 1)


@agent.command("state")
@click.option("--project", type=click.Path(file_okay=False, path_type=Path), default=None,
              help="the folder a call would be made from (default: here)")
@click.option("--name", default=None, help="which bound agent, when the binding holds more than one")
def agent_state(project: Path | None, name: str | None) -> None:
    """Print how the newest call of a bound agent stands, also while it is going; starts nothing. `state` is going, answered,
    failed, stopped, left, unknown (an earlier version made it), none or, with no such agent here, unbound, and `wants` lists what only a person can give: a login, a payment, a permission."""
    import json
    from .slot import Refused, state
    try:
        click.echo(json.dumps(state(project=project, name=name), indent=2))
    except Refused as exc:
        click.echo(json.dumps({"state": "unbound", "why": str(exc)}, indent=2))
        raise SystemExit(1)


@main.group()
def done() -> None:
    """The done-check of a project: one command whose exit 0 means the task there is finished."""


@done.command("set", cls=CommandLast)
@click.argument("project", type=click.Path(file_okay=False, path_type=Path))
@click.argument("command", nargs=-1, required=True, type=click.UNPROCESSED)
@click.option("--task", default="", help="the task the check is the end of, in a line")
@says_why
def done_set(project: Path, command: tuple[str, ...], task: str) -> None:
    """Record COMMAND as the check of the task in PROJECT; it is run in PROJECT's folder. An option of this command
    goes before COMMAND: everything from COMMAND's first word on is COMMAND's own."""
    from .done import set_check
    kept = set_check(project, list(command), task=task)
    click.echo(f"done-check of {project}: {' '.join(kept['check'])}")


@done.command("show")
@click.argument("project", type=click.Path(file_okay=False, path_type=Path))
def done_show(project: Path) -> None:
    """Print the check PROJECT carries and its last runs, or that it carries none. It exits 0 either way: saying
    that a project has no check is an answer, and `done check` is the command whose exit says whether a task is
    done."""
    import json
    from .done import read_check
    kept = read_check(project)
    if kept is None:
        click.echo(f"{project} carries no done-check")
        return
    click.echo(json.dumps(kept, indent=2))


@done.command("check")
@click.argument("project", type=click.Path(file_okay=False, path_type=Path))
@click.option("--timeout", type=int, default=600, help="seconds before the check is stopped")
def done_check(project: Path, timeout: int) -> None:
    """Run PROJECT's check: exits 0 when the task is done, 1 when it is not, 2 when PROJECT carries no check."""
    from .done import run_check
    r = run_check(project, timeout=timeout)
    if not r["set"]:
        click.echo(f"{project} carries no done-check")
        raise SystemExit(2)
    ran = " ".join(r["check"]) if r["check"] else "no check could be run"
    click.echo(f"done={r['done']}  ·  exit {r['exit']}  ·  {ran}")
    if r["output"].strip():
        click.echo(r["output"].rstrip())
    raise SystemExit(0 if r["done"] else 1)


@main.group()
def tree() -> None:
    """A tree of skills: an agent's, a mask over skills where they are, or one in folders."""


@tree.command("order")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@_answer_options
@says_why
def tree_order(folder: Path, question: bool, told: Path | None, program: str | None, most: int) -> None:
    """Put the skills of the tree in FOLDER in order by what they mean: each under what it is a part of. A program cannot tell that, so it asks:
    without --told or --ask it prints the text to be answered. Of an agent's tree only what was given to it, and stands under the root unsaid, is asked about."""
    from .gba import load_gba, order_given, put_in_order
    from .order import Standing
    agent = load_gba(folder) if (folder / "gba.json").is_file() else None
    stands = None if agent else Standing(folder)
    if agent and not order_given(agent)[0]:
        click.echo("nothing to order: of every skill this agent was given somebody has said where it belongs")
        return
    found = _order_told(order_given(agent) if agent else (stands.pile, stands.places, stands.taken), question, told, program, most)
    if found is None:
        if not question:
            click.echo(f"\nAnswer it into a file, then: chaincompiler tree order {shlex.quote(str(folder))} --told <the file>", err=True)
        return
    kept = put_in_order(agent, found) if agent else stands.put(found)
    for copy in kept or []:
        click.echo(f"as it was before: {copy}")
    _say_order(found)


@main.group()
def cog() -> None:
    """COG — a Challenger·Observer·Generator whose three seats are each a GBA."""


@cog.command("new")
@click.argument("domain")
@click.argument("root", type=click.Path(path_type=Path))
@click.option("--atom", "-a", "atoms", multiple=True, required=True,
              help="an attention chain for the Generator seat, " + IN_A_LINE)
@_tree_options
@says_why
def cog_new(domain: str, root: Path, atoms: tuple[str, ...], order: str, map_: bool) -> None:
    """Emit a COG AIOS at ROOT: the C→G→O flow skill + three role-AIOS seats (C/O/G) + a workspace."""
    from .cog import make_cog
    from .gba import refuse_where_one_stands
    refuse_where_one_stands(root)
    c = make_cog(domain, root, atoms=list(atoms), order=order, map=map_)
    click.echo(f"══ COG '{domain}' → {c.root}  (flow valid: {c.closed}) ══")
    click.echo(f"  seats: ./C ./G ./O (each an AIOS you go to)  ·  shared: ./workspace")
    click.echo(f"  flow : Read {c.flow.relative_to(c.root) if c.flow else '—'}  (the C→G→O workflow you walk)")
    advise(domain, atoms)


@cog.command("flow")
@click.argument("root", type=click.Path(exists=True, path_type=Path))
@says_why
def cog_flow(root: Path) -> None:
    """Print the COG's default-workflow flow skill — the C→G→O flow you walk (it's a prompt, not a run)."""
    from .cog import load_cog
    c = load_cog(root)
    if c.flow and c.flow.exists():
        click.echo(c.flow.read_text())
    else:
        click.echo("(no flow skill found — re-run `cog new`)")


if __name__ == "__main__":
    main()
