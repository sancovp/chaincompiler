"""The `ccmarket` command: an exchange, the reports queue, and a registry."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from . import __version__


@click.group()
@click.version_option(__version__, prog_name="ccmarket")
def main() -> None:
    """ChainCompiler's marketplace: exchanges, the reports queue, the registry."""


@main.group()
def exchange() -> None:
    """Several skill trees in one repository, under one master."""


@exchange.command(name="build")
@click.argument("manifest", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument("repo", type=click.Path(file_okay=False, path_type=Path))
def exchange_build(manifest: Path, repo: Path) -> None:
    """Materialize every member tree and the master from an exchange MANIFEST into REPO."""
    from .exchange import build, load_exchange
    ex = load_exchange(manifest)
    try:
        master = build(ex, repo)
    except (OSError, ValueError) as exc:                    # something stands there that no exchange of ours wrote
        raise click.ClickException(str(exc)) from exc
    click.echo(f"built exchange '{ex.name}' — {len(ex.trees)} tree(s) + master at {master}")


@exchange.command(name="validate")
@click.argument("manifest", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument("repo", type=click.Path(exists=True, file_okay=False, path_type=Path))
def exchange_validate(manifest: Path, repo: Path) -> None:
    """Validate a built exchange REPO against its MANIFEST; exits 1 on any error."""
    from .exchange import load_exchange, validate
    found = validate(repo, load_exchange(manifest))
    for v in found:
        click.echo(str(v))
    errors = [v for v in found if v.severity == "error"]
    click.echo("✓ exchange valid" if not errors else f"✗ {len(errors)} error(s)")
    if errors:
        sys.exit(1)


@main.command(name="report-missed")
@click.option("--needed", required=True, help="the capability that was needed")
@click.option("--happened", required=True, help="what happened without it")
@click.option("--suggests", default=None, help="what skill would have helped")
@click.option("--by", default="agent")
@click.option("--reports", "reports_path", default=None, help="the reports file (default: Claude Code's own folder)")
def report_missed_cmd(needed, happened, suggests, by, reports_path) -> None:
    """File a report that a needed skill did not exist."""
    from .reports import DEFAULT_REPORTS, report_missed
    e = report_missed(reports_path or DEFAULT_REPORTS, needed=needed, happened=happened, suggests=suggests, by=by)
    click.echo(f"✓ filed {e['id']} (missed_skill): {needed}")


@main.command(name="mark-problem")
@click.option("--skill", required=True, help="the skill that should have been used")
@click.option("--expected", required=True)
@click.option("--happened", required=True)
@click.option("--by", default="user")
@click.option("--reports", "reports_path", default=None)
def mark_problem_cmd(skill, expected, happened, by, reports_path) -> None:
    """File a report that a skill should have been used and was not."""
    from .reports import DEFAULT_REPORTS, mark_problem
    e = mark_problem(reports_path or DEFAULT_REPORTS, skill=skill, expected=expected, happened=happened, by=by)
    click.echo(f"✓ filed {e['id']} (expected_not_used): {skill}")


@main.command(name="reports")
@click.option("--reports", "reports_path", default=None)
@click.option("--kind", default=None)
def reports_cmd(reports_path, kind) -> None:
    """Show the open reports: the queue of whoever improves a tree."""
    from .reports import DEFAULT_REPORTS, list_reports, summary
    rp = reports_path or DEFAULT_REPORTS
    s = summary(rp)
    click.echo(f"reports: {s['open']} open / {s['total']} total  {s['open_by_kind']}")
    for r in list_reports(rp, kind=kind):
        what = r.get("needed") or r.get("skill") or ""
        click.echo(f"  {r['id']} [{r['kind']}] {what} — {r.get('happened', '')}")


@main.command(name="resolve")
@click.argument("report_id")
@click.option("--resolution", required=True)
@click.option("--reports", "reports_path", default=None)
def resolve_cmd(report_id, resolution, reports_path) -> None:
    """Close a report, naming what was made or improved for it."""
    from .reports import DEFAULT_REPORTS, resolve
    try:
        resolve(reports_path or DEFAULT_REPORTS, report_id, resolution=resolution)
    except KeyError as exc:
        click.echo(f"✗ {exc.args[0]}")
        sys.exit(1)
    click.echo(f"✓ resolved {report_id}")


@main.command(name="usage")
@click.option("--usage", "usage_path", default=None, help="the usage log (default: Claude Code's own folder)")
@click.option("--tree", "tree", default=None, type=click.Path(exists=True, file_okay=False, path_type=Path),
              help="a folder of skills: also list the ones the log holds no use of")
@click.option("--json", "as_json", is_flag=True)
def usage_cmd(usage_path, tree, as_json) -> None:
    """Show how often each skill was used, from the log the plugin's usage hook writes."""
    from .usage import never_used, usage_counts
    counts = usage_counts(usage_path)
    unused = never_used(tree, usage_path) if tree else []
    if as_json:
        click.echo(json.dumps({"usage": counts, "never_used": unused}, indent=2))
        return
    click.echo(f"usage: {sum(c['uses'] for c in counts)} uses of {len(counts)} skills")
    for c in counts:
        click.echo(f"  {c['uses']:4}  {c['skill']}  ({c['sessions']} session(s), last {c['last'] or '—'})")
    if tree:
        click.echo(f"never used under {tree}: {', '.join(unused) or 'none'}")


@main.command(name="dashboard")
@click.argument("root", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--out", default="skill-dashboard.html", type=click.Path(dir_okay=False, path_type=Path))
@click.option("--usage", "usage_path", default=None)
@click.option("--reports", "reports_path", default=None)
def dashboard_cmd(root: Path, out: Path, usage_path, reports_path) -> None:
    """Write one page showing the skills under ROOT, how often each was used, and the open reports."""
    from .dashboard import build_dashboard
    try:
        click.echo(f"✓ wrote {build_dashboard(root, out, usage=usage_path, reports=reports_path)}")
    except FileExistsError as exc:
        raise click.ClickException(str(exc)) from exc


@main.command(name="check-metadata")
@click.argument("root", type=click.Path(exists=True, file_okay=False, path_type=Path))
def check_metadata_cmd(root: Path) -> None:
    """Check that every skill under ROOT holds the metadata a skill must; exits 1 on any finding."""
    from .metadata import check_metadata
    findings = check_metadata(root)
    for f in findings:
        click.echo(f"✗ {f['skill']}: {f['finding']}")
    click.echo("✓ every skill's metadata holds" if not findings else f"✗ {len(findings)} finding(s)")
    if findings:
        sys.exit(1)


@main.group()
def registry() -> None:
    """The marketplace's one list."""


@registry.command(name="validate")
@click.argument("path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def registry_validate(path: Path) -> None:
    """Check a registry document; exits 1 on any error."""
    from .registry import load_registry, validate_registry
    errs = validate_registry(load_registry(path))
    for e in errs:
        click.echo(f"✗ {e}")
    click.echo("✓ registry valid" if not errs else f"✗ {len(errs)} error(s)")
    if errs:
        sys.exit(1)


@registry.command(name="publish")
@click.argument("path", type=click.Path(dir_okay=False, path_type=Path))
@click.argument("name")
@click.argument("target")
@click.option("--kind", default="skill")
@click.option("--public/--private", default=False)
@click.option("--tag", "tags", multiple=True)
@click.option("--by", default="author")
def registry_publish(path: Path, name, target, kind, public, tags, by) -> None:
    """Add or update NAME, pointing at TARGET, in the registry at PATH."""
    from .marketplace import publish
    try:
        e = publish(path, name, target, kind=kind, public=public, tags=list(tags), by=by)
    except ValueError as exc:
        click.echo(f"✗ {exc}")
        sys.exit(1)
    click.echo(f"✓ published {e['name']} ({e['kind']}, {e['trust']}) in {path}")


@registry.command(name="search")
@click.argument("path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument("query", required=False)
@click.option("--min-trust", default="unverified")
def registry_search(path: Path, query, min_trust) -> None:
    """List the entries of the registry at PATH whose name or tags hold QUERY."""
    from .registry import search
    try:
        found = search(path, query, min_trust=min_trust)
    except ValueError as exc:
        click.echo(f"✗ {exc}")
        sys.exit(1)
    click.echo(json.dumps(found, indent=2))


@registry.command(name="promote")
@click.argument("path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument("name")
@click.option("--to", default="verified")
@click.option("--by", default=None)
def registry_promote(path: Path, name, to, by) -> None:
    """Maintainer only: raise an entry's trust."""
    from .registry import promote
    try:
        e = promote(path, name, to=to, by=by)
    except (KeyError, ValueError) as exc:
        click.echo(f"✗ {exc.args[0]}")
        sys.exit(1)
    click.echo(f"✓ {e.name} → {e.trust}")


main.add_command(registry_promote, name="promote")      # the maintainer's door, at the top as the design names it


@main.command(name="validate-registry")
@click.argument("path", type=click.Path(exists=True, dir_okay=False, path_type=Path), default="registry.json")
@click.option("--base", "base_ref", default="origin/main", help="the git ref whose registry the contribution changes")
def validate_registry_cmd(path: Path, base_ref: str) -> None:
    """The contribution gate: a pull request may only add `unverified` entries that carry provenance — never change
    another entry's trust, remove an entry, or rename or re-parent the registry. PATH is the pull request's registry,
    read as data; the registry at BASE is what it changes (none there: an empty registry of the same name). Exits 1
    naming each refusal. `contribute.yml` runs the same gate from the base branch's `registry.py` alone, so a pull
    request cannot change its own gate."""
    from .registry import gate
    errs, added = gate(path, base_ref)
    if errs:
        click.echo("✗ contribution rejected:")
        for e in errs:
            click.echo(f"  - {e}")
        sys.exit(1)
    click.echo(f"✓ contribution OK — {added} new entry(ies) queued as `unverified` (awaiting maintainer promotion).")


if __name__ == "__main__":
    main()
