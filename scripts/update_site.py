#!/usr/bin/env python3
"""Regenerate everything downstream of roadmap.json + the README changelog.

  roadmap.json  ─┐
  README.md      ├─►  assets/roadmap.svg   (the cool roadmap image)
  (## Changelog) ─┘    site/data.json       (what the website renders dynamically)
                       .claude/rules/chaincompiler_states.md  (the board: a row per phase and per version,
                       each cell what shows its step)

Run after editing roadmap.json or the README changelog:

    python3 scripts/update_site.py
"""
from __future__ import annotations

import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
ROADMAP = ROOT / "roadmap.json"
README = ROOT / "README.md"
SVG_OUT = ROOT / "assets" / "roadmap.svg"
DATA_OUT = ROOT / "site" / "data.json"
BOARD_OUT = ROOT / ".claude" / "rules" / "chaincompiler_states.md"

STATUS = {
    "done":        {"label": "✓ done",        "fill": "#e9f7ef", "stroke": "#16a34a", "pill": "#16a34a"},
    "in_progress": {"label": "▸ in progress", "fill": "#eef4ff", "stroke": "#3b6fd4", "pill": "#3b6fd4"},
    "planned":     {"label": "○ planned",     "fill": "#f6f6f5", "stroke": "#c4c4bf", "pill": "#9a9a96"},
}


def parse_changelog(readme_text: str) -> list[dict]:
    """Parse the `## Changelog` section: `### vX — date` + `- ` bullets."""
    m = re.search(r"^##\s+Changelog\s*$(.*?)(?=^##\s|\Z)", readme_text, re.M | re.S)
    if not m:
        return []
    body, entries, cur = m.group(1), [], None
    for line in body.splitlines():
        h = re.match(r"^###\s+(\S+)\s*(?:—|-)\s*(.+?)\s*$", line)
        if h:
            cur = {"version": h.group(1), "date": h.group(2), "changes": []}
            entries.append(cur)
        elif cur is not None and re.match(r"^\s*-\s+", line):
            cur["changes"].append(re.sub(r"^\s*-\s+", "", line).strip())
    return entries


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render_svg(data: dict) -> str:
    phases = data["phases"]
    pad, card_w, gap, top = 40, 232, 18, 96
    card_h = 300
    width = pad * 2 + len(phases) * card_w + (len(phases) - 1) * gap
    height = top + card_h + 40
    P = []
    P.append(f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" '
             f'font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif">')
    P.append(f'<rect x="0" y="0" width="{width}" height="{height}" rx="14" fill="#ffffff"/>')
    P.append(f'<text x="{pad}" y="44" font-size="22" font-weight="800" fill="#15151a">{_esc(data["project"])} — roadmap</text>')
    P.append(f'<text x="{pad}" y="68" font-size="13" fill="#5e5e66">{_esc(data["tagline"])}  ·  updated {_esc(data["updated"])}</text>')
    for i, ph in enumerate(phases):
        st = STATUS.get(ph["status"], STATUS["planned"])
        x = pad + i * (card_w + gap)
        # connector arrow
        if i > 0:
            ax = x - gap
            P.append(f'<path d="M{ax-2} {top+30} h{gap+2}" stroke="#c4c4bf" stroke-width="2" '
                     f'marker-end="url(#a)" fill="none"/>')
        P.append(f'<rect x="{x}" y="{top}" width="{card_w}" height="{card_h}" rx="11" '
                 f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.6"/>')
        P.append(f'<text x="{x+16}" y="{top+30}" font-size="12" font-weight="800" '
                 f'letter-spacing=".08em" fill="{st["pill"]}">{ph["id"]}</text>')
        P.append(f'<rect x="{x+card_w-104}" y="{top+16}" width="88" height="20" rx="10" fill="{st["pill"]}"/>')
        P.append(f'<text x="{x+card_w-60}" y="{top+30}" text-anchor="middle" font-size="10.5" '
                 f'font-weight="700" fill="#ffffff">{_esc(st["label"])}</text>')
        P.append(f'<text x="{x+16}" y="{top+58}" font-size="16" font-weight="800" fill="#15151a">{_esc(ph["title"])}</text>')
        # blurb (wrap to ~30 chars)
        words, line, ly = ph["blurb"].split(), "", top + 80
        for w in words:
            if len(line) + len(w) > 30:
                P.append(f'<text x="{x+16}" y="{ly}" font-size="11.5" fill="#5e5e66">{_esc(line)}</text>')
                line, ly = w, ly + 16
            else:
                line = (line + " " + w).strip()
        if line:
            P.append(f'<text x="{x+16}" y="{ly}" font-size="11.5" fill="#5e5e66">{_esc(line)}</text>')
        iy = ly + 26
        for it in ph["items"]:
            txt = it if len(it) <= 34 else it[:33] + "…"
            P.append(f'<text x="{x+16}" y="{iy}" font-size="11" fill="#15151a">•  {_esc(txt)}</text>')
            iy += 20
    P.append('<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
             'orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#c4c4bf"/></marker></defs>')
    P.append('</svg>')
    return "\n".join(P) + "\n"


PLUGIN = ROOT / ".claude-plugin" / "plugin.json"
STEPS = {"planned": (), "in_progress": ("in_progress",), "done": ("in_progress", "done")}


def _numbers(version: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", version))


def _row(*cells: str) -> str:
    return "| " + " | ".join(cells) + " |"


def _shown(evidence: str) -> str:
    return f"`{evidence}`" if evidence else ""


def phase_row(phase: dict) -> str:
    """One phase as a row of the board: its id, what shows each step it has reached, and the version that ships it.

    `status` is what the image and the site draw and `shown` is what the board shows for it, so a phase whose two
    disagree is refused by its id, with what to write."""
    shown, owed = phase.get("shown", {}), STEPS[phase["status"]]
    if tuple(shown) != owed or not all(shown.values()):
        raise SystemExit(f"✗ roadmap.json: {phase['id']} is `{phase['status']}`, so its `shown` holds "
                         f"{list(owed) or 'nothing'} in that order, each with what shows the step; it holds {shown}")
    version = f" · V{phase['version']}" if phase.get("version") else ""
    return _row(phase["id"], "`../../roadmap.json`", _shown(shown.get("in_progress", "")),
                _shown(shown.get("done", "")), f"RELEASE{version}")


def version_row(version: dict, made: str) -> str:
    """One version as a row of the board's top: made once the plugin's own version, `made`, has reached it."""
    number = version["version"]
    reached = _numbers(made) >= _numbers(number)
    return _row(f"V{number}", _shown("../../.claude-plugin/plugin.json" if reached else ""),
                _shown(version.get("released", "")))


def render_board(data: dict, made: str) -> str:
    """The board the host AIOS's state law asks for, generated so it never drifts from roadmap.json: one table per
    flow, a row per id, each cell what shows its step, `made` the version the plugin states."""
    return "\n".join([
        f"# {data['project'].lower()} — the board",
        "",
        '<docsys kind="states" role="instance"/>',
        "",
        f"TRIGGER:[work on {data['project']} · a phase or a version moved] · generated by `scripts/update_site.py` from",
        "`roadmap.json` — edit `roadmap.json` and regenerate, never this file · one table per flow, a row per id, each",
        "step's cell empty or what shows the step · what an id names is in `../../design/ids.md`, a phase's tasks in",
        "`../../BACKLOG.md`.",
        "",
        "```mermaid",
        "flowchart BT",
        '  T0["THE PHASES"] --> T1["THE VERSIONS"]',
        "```",
        "",
        "## THE PHASES",
        "",
        "A phase of the roadmap. Phases (`22-seq-the-phases.md`): PLANNED (`roadmap.json` names it) → IN PROGRESS (a task",
        "of it is done) → DONE (every task of it is done, on the default branch).",
        "",
        "| id | PLANNED | IN PROGRESS | DONE | NEXT |",
        "|---|:-:|:-:|:-:|---|",
        *[phase_row(phase) for phase in data["phases"]],
        "",
        "## THE VERSIONS",
        "",
        "A version `../../DESIGN.md` §21 names; the board's one top. Phases (`22-seq-chaincompiler-release.md`): MADE (the",
        "plugin's version has reached it) → RELEASED (PyPI holds its fifteen packages).",
        "",
        "| id | MADE | RELEASED |",
        "|---|:-:|:-:|",
        *[version_row(version, made) for version in data["versions"]],
    ]) + "\n"


def main() -> int:
    data = json.loads(ROADMAP.read_text(encoding="utf-8"))
    changelog = parse_changelog(README.read_text(encoding="utf-8")) if README.exists() else []

    SVG_OUT.parent.mkdir(parents=True, exist_ok=True)
    SVG_OUT.write_text(render_svg(data), encoding="utf-8")

    phases = [{k: v for k, v in phase.items() if k not in ("shown", "version")} for phase in data["phases"]]
    site_data = {**{k: v for k, v in data.items() if k != "versions"}, "phases": phases, "changelog": changelog}
    DATA_OUT.parent.mkdir(parents=True, exist_ok=True)
    DATA_OUT.write_text(json.dumps(site_data, indent=2), encoding="utf-8")

    BOARD_OUT.parent.mkdir(parents=True, exist_ok=True)
    made = json.loads(PLUGIN.read_text(encoding="utf-8"))["version"]
    BOARD_OUT.write_text(render_board(data, made), encoding="utf-8")

    print(f"✓ wrote {SVG_OUT.relative_to(ROOT)} ({len(data['phases'])} phases)")
    print(f"✓ wrote {DATA_OUT.relative_to(ROOT)} ({len(changelog)} changelog entries)")
    print(f"✓ wrote {BOARD_OUT.relative_to(ROOT)} ({len(data['phases']) + len(data['versions'])} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
