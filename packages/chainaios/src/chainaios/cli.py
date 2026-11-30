"""cc — ChainCompiler. Construct a whole cognition-language for a domain."""
from __future__ import annotations

from pathlib import Path
import tempfile

import click

from corcc.notation import Move, PersonaSpec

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


@click.group()
@click.version_option(message="cc %(version)s")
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
            ac_chain="[Symptom] ⇒ [Scope] ⇒ [Change] ⇒ |Severity|",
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


@main.group()
def gba() -> None:
    """General BanditAgent — a persistent AIOS dir an agent goes to and BECOMES."""


@gba.command("new")
@click.argument("domain")
@click.argument("root", type=click.Path(path_type=Path))
@click.option("--atom", "-a", "atoms", multiple=True, required=True,
              help="an attention chain, named: -a 'read-change=[Diff] ⇒ [Risk] ⇒ |Understood|'. Give -a once per "
                   "chain, every chain the agent starts with. A chain written without a name is called "
                   "<domain>-attention.")
def gba_new(domain: str, root: Path, atoms: tuple[str, ...]) -> None:
    """Emit a persistent GBA AIOS at ROOT (CLAUDE.md + live tree + index + kb), holding every chain given with -a
    under the name given to it."""
    from .gba import make_gba
    try:
        g = make_gba(domain, root, atoms=list(atoms))
    except ValueError as exc:
        raise click.UsageError(str(exc))
    click.echo(f"══ GBA '{domain}' → {g.root} ══")
    click.echo(f"  closed={g.closed}  ·  {g.report['indexed_skills']} skills indexed  ·  persona: CLAUDE.md")
    click.echo(f"  become it: cd {g.root} and run an agent there.")
    if g.report.get("recorded") is False:
        click.echo(f"  not on the record of made agents: {g.report.get('record_error')}")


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
def gba_mint(root: Path, name: str, atoms: tuple[str, ...], persona_json: Path | None) -> None:
    """Mint NAME as a sibling agent of the GBA at ROOT: an agent of its own in the folder beside ROOT, holding
    ATOMS as its attention chains, and one route to it placed in ROOT's tree. Refused unless minting was granted to
    the agent at ROOT (an accepted `mint-grant` request, goldenreq, which a person files and accepts)."""
    from .gba import load_gba, spawn_sibling
    g = load_gba(root)
    try:
        made = spawn_sibling(g, name, list(atoms), persona=_persona_from(persona_json))
    except (PermissionError, FileExistsError, FileNotFoundError) as exc:
        raise click.ClickException(str(exc))
    except ValueError as exc:
        raise click.UsageError(str(exc))
    click.echo(f"minted '{name}' → {made.root}  (closed={made.closed}; its route in this agent's tree: "
               f"{made.report['route']})")
    click.echo(f"  become it: Read {made.root.name}/CLAUDE.md beside this agent's folder.")


@gba.command("construct")
@click.argument("root", type=click.Path(exists=True, path_type=Path))
@click.argument("name")
@click.argument("atoms", nargs=-1, required=True)
@click.option("--persona-json", type=click.Path(exists=True, path_type=Path), default=None,
              help="JSON {name, blurb, moves:[{name, cues:[...]}]} — seat a bespoke CoR "
                   "(the melt-gauge) instead of the default bandit. This is how a walked "
                   "SDNA_Synth places a character with its OWN persona, not the selector.")
def gba_construct(root: Path, name: str, atoms: tuple[str, ...],
                  persona_json: Path | None) -> None:
    """Mint a new chain system NAME into the GBA at ROOT (persists into the tree + re-indexes). Each of ATOMS is an
    attention chain, named ('<name>=<chain>') or alone, when it is called NAME-attention.

    With --persona-json, the placed character gets a bespoke chain-of-reasoning seat (its own
    melt-gauge) rather than the generic ChainSelector — the operational half of SDNA_Synth."""
    from .gba import load_gba, construct_into
    persona = _persona_from(persona_json)
    g = load_gba(root)
    try:
        sysd = construct_into(g, name, list(atoms), persona=persona)
    except ValueError as exc:
        raise click.UsageError(str(exc))
    seat = persona.name if persona else "bandit (default selector)"
    click.echo(f"constructed '{name}' → {sysd.sc.parent.name}  (CoR seat: {seat}; "
               f"{g.report['indexed_skills']} skills now)")


@gba.command("search")
@click.argument("root", type=click.Path(exists=True, path_type=Path))
@click.argument("query")
@click.option("--scope", "scope_coord", default=None,
              help="restrict to a coordinate subtree, e.g. --scope 0.1 (where you are = what you see)")
@click.option("--newest", "newest_only", is_flag=True, default=False,
              help="forward only the newest version per logical skill (the self-expansion routing)")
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
def gba_check(root: Path) -> None:
    """Re-check the GBA at ROOT is closed: its bodies present, its tree the manifest's and valid, no skill outside the
    tree, its frontmatter parsing, no body edited by hand (exit 1 if not)."""
    from .gba import check_gba
    r = check_gba(root)
    click.echo(f"closed={r['closed']}  ·  {r['skills']} skills  ·  {len(r['violations'])} violations  ·  "
               f"{len(r['missing_sources'])} missing sources  ·  tree matches manifest={r['tree_matches_manifest']}  ·  "
               f"{len(r['unlisted_skills'])} unlisted skills  ·  {len(r['unparsed_frontmatter'])} unparsed frontmatter"
               f"  ·  {len(r['edited_bodies'])} edited bodies")
    for kind in ("violations", "missing_sources", "unlisted_skills", "unparsed_frontmatter", "edited_bodies"):
        for item in r[kind]:
            click.echo(f"  {kind}: {item}")
    raise SystemExit(0 if r["closed"] else 1)


@gba.command("hba")
@click.argument("domain")
@click.argument("root", type=click.Path(path_type=Path))
@click.option("--atom", "-a", "atoms", multiple=True, required=True,
              help="an attention chain for the HBA's tree")
def gba_hba(domain: str, root: Path, atoms: tuple[str, ...]) -> None:
    """Emit an HBA AIOS at ROOT: a GBA + select/construct seat subagents + the dispatch protocol."""
    from .hba import make_hba
    h = make_hba(domain, root, atoms=list(atoms))
    click.echo(f"══ HBA '{domain}' → {h.root} ══")
    click.echo(f"  seats (subagents): {', '.join(p.name for p in sorted(h.agents_dir.glob('*.md')))}")
    click.echo(f"  dispatch protocol: .claude/rules/01-hba-dispatch.md  ·  base GBA tree + index")


@main.group()
def agent() -> None:
    """The agent slot: seat an agent made here, and hand a seated agent a task."""


@agent.command("seat")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--scope", type=click.Choice(["user", "project"]), default="user",
              help="where its binding is recorded: the user's configuration folder, or a project's .claude/")
@click.option("--project", type=click.Path(file_okay=False, path_type=Path), default=None,
              help="the project, for --scope project (default: here)")
@click.option("--make-default", is_flag=True, default=False, help="make this agent the binding's default")
@click.option("--build-tool", is_flag=True, default=False,
              help="load the building half of the self-interpreter in the agent's sessions; its tools run outside "
                   "the sandbox the agent's commands run in")
def agent_seat(folder: Path, scope: str, project: Path | None, make_default: bool, build_tool: bool) -> None:
    """Write an agent's launcher and settings beside its FOLDER and record its binding."""
    import json
    from .slot import Refused, seat
    try:
        report = seat(folder, scope=scope, project=project, make_default=make_default, build_tool=build_tool)
    except Refused as exc:
        click.echo(json.dumps({"ok": False, "why": str(exc)}, indent=2))
        raise SystemExit(1)
    click.echo(json.dumps(report, indent=2))


@agent.command("record")
@click.argument("source", type=click.Path(dir_okay=False, path_type=Path))
def agent_record(source: Path) -> None:
    """Carry the agents a seated agent recorded in SOURCE (its kb/made-agents.json) into the user's record."""
    import json
    from .record import carry
    click.echo(json.dumps({"carried": [r["root"] for r in carry(source)]}, indent=2))


@agent.command("call")
@click.argument("task", required=False)
@click.option("--task-file", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None)
@click.option("--project", type=click.Path(file_okay=False, path_type=Path), default=None,
              help="the folder the agent makes things in (default: here)")
@click.option("--name", default=None, help="which bound agent, when the binding holds more than one")
@click.option("--timeout", type=int, default=3600, help="seconds before the call is stopped")
def agent_call(task: str | None, task_file: Path | None, project: Path | None, name: str | None,
               timeout: int) -> None:
    """Hand a bound agent a TASK and print what it made; exits 1 when the call is refused or did not succeed."""
    import json
    from .slot import Refused, call
    text = task_file.read_text() if task_file else task
    if not text:
        raise click.UsageError("give the task, or --task-file")
    try:
        report = call(text, project=project, name=name, timeout=timeout)
    except Refused as exc:
        click.echo(json.dumps({"ok": False, "why": str(exc)}, indent=2))
        raise SystemExit(1)
    click.echo(json.dumps(report, indent=2))
    raise SystemExit(0 if report["ok"] and report["done"] is not False else 1)


@main.group()
def done() -> None:
    """The done-check of a project: one command whose exit 0 means the task there is finished."""


@done.command("set", context_settings={"ignore_unknown_options": True})
@click.argument("project", type=click.Path(file_okay=False, path_type=Path))
@click.argument("command", nargs=-1, required=True, type=click.UNPROCESSED)
@click.option("--task", default="", help="the task the check is the end of, in a line")
def done_set(project: Path, command: tuple[str, ...], task: str) -> None:
    """Record COMMAND as the check of the task in PROJECT; it is run in PROJECT's folder."""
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
    click.echo(f"done={r['done']}  ·  exit {r['exit']}  ·  {' '.join(r['check'])}")
    if r["output"].strip():
        click.echo(r["output"].rstrip())
    raise SystemExit(0 if r["done"] else 1)


@main.group()
def cog() -> None:
    """COG — a Challenger·Observer·Generator whose three seats are each a GBA."""


@cog.command("new")
@click.argument("domain")
@click.argument("root", type=click.Path(path_type=Path))
@click.option("--atom", "-a", "atoms", multiple=True, required=True,
              help="an attention chain for the Generator seat")
def cog_new(domain: str, root: Path, atoms: tuple[str, ...]) -> None:
    """Emit a COG AIOS at ROOT: the C→G→O flow skill + three role-AIOS seats (C/O/G) + a workspace."""
    from .cog import make_cog
    c = make_cog(domain, root, atoms=list(atoms))
    click.echo(f"══ COG '{domain}' → {c.root}  (flow valid: {c.closed}) ══")
    click.echo(f"  seats: ./C ./G ./O (each an AIOS you go to)  ·  shared: ./workspace")
    click.echo(f"  flow : cat {c.flow.relative_to(c.root) if c.flow else '—'}  (the C→G→O workflow you walk)")


@cog.command("flow")
@click.argument("root", type=click.Path(exists=True, path_type=Path))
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
