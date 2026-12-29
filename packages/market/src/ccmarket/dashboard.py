"""The dashboard — one page showing a skill tree, how it is used, and what is open against it (DESIGN.md §15).

`build_dashboard` reads three things — the skills under a folder (a materialized tree's nodes in their order, where
the folder holds one), the usage log and the reports queue — and writes one self-contained HTML file: no server, no
script, nothing fetched. Marking a problem is a command, so the page shows, beside each skill, the command that
files it; the report then appears on the next build.
"""
from __future__ import annotations

import hashlib
import html
from pathlib import Path

from skilltree import SkillTree, placed
from skilltree.model import ManifestError

from .reports import DEFAULT_REPORTS, list_reports, summary
from .usage import _bare, never_used, skills_under, usage_counts


def _tree_rows(root: Path) -> list[tuple[int, str]]:
    """(depth, name) for every skill under `root`: a materialized tree's nodes in tree order, then every skill that
    is no node of one, at depth 0."""
    rows: list[tuple[int, str]] = []
    seen: set[str] = set()
    for manifest in sorted(root.rglob("skilltree.json")):
        try:
            places = placed(SkillTree.load(manifest), manifest.parent)
        except ManifestError:
            continue
        rows += [(p.depth, p.node.name) for p in places]
        seen |= {p.node.name for p in places}
    rows += [(0, s) for s in skills_under(root) if s not in seen]
    return rows


def dashboard_data(root: str | Path, *, usage: str | Path | None = None,
                   reports: str | Path | None = None) -> dict:
    """Everything the page shows, as data: the tree's rows with each skill's uses, the usage table, the skills never
    used, and the open reports."""
    root = Path(root).resolve()
    reports = reports or DEFAULT_REPORTS
    counts = usage_counts(usage)
    uses = {e["skill"]: e["uses"] for e in counts}
    open_reports = list_reports(reports)
    against: dict[str, int] = {}
    for r in open_reports:
        if r.get("skill"):
            against[_bare(str(r["skill"]))] = against.get(_bare(str(r["skill"])), 0) + 1
    return {
        "root": str(root),
        "tree": [{"depth": d, "skill": s, "uses": uses.get(s, 0), "open_reports": against.get(s, 0)}
                 for d, s in _tree_rows(root)],
        "usage": counts,
        "never_used": never_used(root, usage),
        "reports": open_reports,
        "summary": summary(reports),
    }


def _table(head: list[str], rows: list[list[str]]) -> str:
    cells = lambda tag, row: "".join(f"<{tag}>{c}</{tag}>" for c in row)      # noqa: E731
    body = "".join(f"<tr>{cells('td', r)}</tr>" for r in rows) or \
        f"<tr><td colspan='{len(head)}' class='none'>none</td></tr>"
    return f"<table><thead><tr>{cells('th', head)}</tr></thead><tbody>{body}</tbody></table>"


def render_dashboard(data: dict) -> str:
    e = html.escape
    tree = [[f"<span style='padding-left:{row['depth'] * 1.4}em'>{e(row['skill'])}</span>", str(row["uses"]),
             str(row["open_reports"]),
             f"<code>ccmarket mark-problem --skill {e(row['skill'])} --expected &quot;…&quot; --happened &quot;…&quot;"
             f"</code>"] for row in data["tree"]]
    usage = [[e(u["skill"]), str(u["uses"]), str(u["sessions"]), e(u["last"])] for u in data["usage"]]
    reports = [[e(str(r.get("id"))), e(str(r.get("kind"))), e(str(r.get("needed") or r.get("skill") or "")),
                e(str(r.get("happened") or "")), f"<code>ccmarket resolve {e(str(r.get('id')))} --resolution "
                                                 f"&quot;…&quot;</code>"] for r in data["reports"]]
    never = ", ".join(e(s) for s in data["never_used"]) or "none"
    s = data["summary"]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Skill tree — {e(Path(data['root']).name)}</title>
<style>
body{{font:15px/1.5 system-ui,sans-serif;margin:2rem auto;max-width:70rem;padding:0 1rem;color:#1c1c1a}}
h1{{font-size:1.4rem}} h2{{font-size:1.05rem;margin-top:2rem}}
table{{border-collapse:collapse;width:100%}} th,td{{text-align:left;padding:.3rem .6rem;border-bottom:1px solid #e3e3df}}
th{{font-weight:600;background:#f6f6f5}} code{{font-size:.82rem;color:#444}} .none{{color:#888}}
</style></head><body>
<h1>Skill tree — {e(data['root'])}</h1>
<p>{len(data['tree'])} skills · {sum(u['uses'] for u in data['usage'])} uses logged · {s['open']} open reports of
{s['total']}.</p>
<h2>The tree, with how often each skill was used</h2>
{_table(["skill", "uses", "open reports", "to mark a problem"], tree)}
<h2>Usage, most used first</h2>
{_table(["skill", "uses", "sessions", "last used"], usage)}
<h2>Never used</h2>
<p>{never}</p>
<h2>Open reports</h2>
{_table(["id", "kind", "what", "what happened", "to close it"], reports)}
</body></html>
"""


def build_dashboard(root: str | Path, out: str | Path, *, usage: str | Path | None = None,
                    reports: str | Path | None = None) -> Path:
    """Write the dashboard of the skills under `root` to `out`. Returns `out`."""
    out = Path(out)
    page = _summed(render_dashboard(dashboard_data(root, usage=usage, reports=reports)))
    if out.exists():
        stood = out.read_text(encoding="utf-8", errors="replace")
        if stood != page and stood != _summed(stood.rpartition("<!-- ")[0]):
            raise FileExistsError(f"{out} stands there already and is no dashboard as this wrote it: somebody's own file, one changed "
                                  f"since, or an earlier version's, which left no sign. Nothing was written. Name another file, or move "
                                  f"it away first")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return out


def _summed(page: str) -> str:
    """A dashboard with the sum of its own text on its last line, by which the next one tells whether somebody changed it."""
    return f"{page}<!-- {hashlib.sha256(page.encode('utf-8')).hexdigest()[:16]} -->\n"
