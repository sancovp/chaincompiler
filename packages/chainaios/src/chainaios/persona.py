"""Persona compiler — the front-end that ingests a glyph-persona-program and emits
the artifacts the rest of ChainCompiler already eats.

A BizziBee-style prompt is not prose: it is a program in a cognition-DSL with three
layers, each of which a ChainCompiler tool already compiles —

  [VarDefs]{ [🌸‍💧]=NectarWF, 📃=drilldown, … }  → a glyphsteer LEGEND (glyph↔meaning)
  🌸‍💧 → 🍯 → 🍹  (dense-rune chains)              → HoneyC compiles / rulecatcher gates
  ⚙️0–5  (if / while / for / 🔁 / terminal)        → a workflow, extracted and walked step by step
  [ROLE]…[/ROLE]  (the persona wrapper)            → a SKILL.md (the one type)

So this module parses the human-authored glyph-persona into: a `legend.json`, a list of
workflow steps (`workflow.json`), and a `<cogid>/SKILL.md` — putting the persona INSIDE the closed algebra.
The ⚙️ control flow is walked: `Workflow` is a cursor over the steps that follows their loop and their terminal
step, and `walk_step` (the `chaincompiler persona-step` command) keeps a walk between an agent's turns. The agent
performs each step; the walk holds the order.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import ClassVar, Tuple

from chaincompiler.skillpack import refuse_page, slugify, write_skill
from chaincompiler.standing import refuse_others
from chaincompiler.syntax import LANGUAGES, Field, Piece, Text, register_language, register_syntax
from chaincompiler.syntax import Persona as PersonaTemplate   # APE's one persona template; `Persona` below is ours

# operator glyphs that are NOT vocabulary entries (arrows / connectors)
_OPERATORS = set("→⇒⇔↔⟶⇄⟷=+/")
_NONASCII = re.compile(r"[^\x00-\x7f]+")
_IDENT = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_HEADER = re.compile(r"^\[([A-Za-z][A-Za-z0-9]*)\]:\s*(.*)$", re.M)
_VARDEFS = re.compile(r"\[VarDefs\]:\s*\{(.*?)\}\s*(?:\n|$)", re.S)
_STEP = re.compile(r"⚙️([0-9][0-9.]*)\)|(?<!-)⚙️([0-9][0-9.]*)(?=\[)")        # `⚙️4) …`, `⚙️4.1[…`
_TAG = re.compile(r"\[(/?)([A-Za-z][A-Za-z0-9]*)\]")                           # what opens a block or closes one
_OPENS = re.compile(r"^[\s`*]*\[(/?)([A-Za-z][A-Za-z0-9]*)\]")                 # a block's open or close that opens a line
_JOINS = " \t`*_+-|>#,.;:!?'\"()[]{}~/\\=&"                                     # what may stand before a step's marker and say nothing
_READ = ("ROLE", "CogID", "LAW", "Mission", "FnMx", "ActsLike", "OutputWrapper", "VarDefs")    # the headers a program is read by
_CTRL = re.compile(r"\b(if|while|for|end)\b|🔁", re.I)


@dataclass
class Persona:
    name: str
    description: str
    fields: dict[str, str] = field(default_factory=dict)
    legend: object = None                 # a glyphsteer.Vocabulary
    steps: list[dict] = field(default_factory=list)


# ---- block parsing ----------------------------------------------------------
def parse_header(text: str) -> dict[str, str]:
    """The `[TAG]: value` header fields (ROLE, CogID, LAW, Mission, …)."""
    return {k: v.strip() for k, v in _HEADER.findall(text)}


def vardefs_text(text: str) -> str:
    m = _VARDEFS.search(text)
    return m.group(1) if m else ""


# ---- VarDefs → legend -------------------------------------------------------
def _clean_glyph(run: str) -> str:
    return "".join(ch for ch in run if ch not in _OPERATORS).strip()


def extract_legend(text: str):
    """Parse the VarDefs glyph↔name pairs into a glyphsteer Vocabulary (best-effort)."""
    from glyphsteer import Axis, Vocabulary, author
    raw = vardefs_text(text) or text
    specs, gseen, nseen = [], set(), set()
    for piece in re.split(r"[,\n]", raw):
        glyph_runs = [g for g in (_clean_glyph(r) for r in _NONASCII.findall(piece)) if g]
        names = _IDENT.findall(piece)
        if not glyph_runs or not names:
            continue
        glyph, name = glyph_runs[0], names[0]
        if glyph in gseen or name in nseen:
            continue
        try:
            Vocabulary([Axis(name, glyph)])          # validates clean glyph + derivable tag
        except ValueError:
            continue
        gseen.add(glyph); nseen.add(name)
        specs.append({"name": name, "glyph": glyph, "description": piece.strip()})
    return author(specs)


# ---- ⚙️ steps → workflow ----------------------------------------------------
def _up_to_its_close(lines: list[str]) -> list[str]:
    """The last step's lines, up to a `[/Tag]` that opens a line and closes no tag the step has named, or to a header
    the program is read by. A tag the step names, by its open or by its close, is taken for its own, so what follows
    its close is kept: a line too many is seen, and one lost is not."""
    named: set[str] = set()
    for k, line in enumerate(lines):
        header, tag = _HEADER.match(line), _OPENS.match(line)
        if k and ((header and header.group(1) in _READ) or (tag and tag.group(1) and tag.group(2) not in named)):
            return lines[:k]
        named.update(name for _, name in _TAG.findall(line))
    return lines


def extract_workflow(text: str) -> list[dict]:
    """The numbered ⚙️ steps, in order. The first marker on a line starts a step, and any other on that line is its
    text. A step is everything from its marker to the next step's, a line that is only the `+` joining two of them left
    out. The last one ends at a `[/Tag]` that opens a line and closes no tag the step has named, or at a header the
    program is read by. A step's control-flow keywords are read from its first
    line alone, the line it is marked on, and `body` is its text's first 140 characters."""
    found: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        m = _STEP.search(line)
        if m:
            if found and line[:m.start()].strip(_JOINS):
                found[-1][1].append(line[:m.start()].rstrip())
            found.append((m.group(1) or m.group(2), [line[m.end():].rstrip()]))
        elif found and line.strip() != "+":
            found[-1][1].append(line.rstrip())
    if found:
        found[-1] = (found[-1][0], _up_to_its_close(found[-1][1]))
    steps = []
    for num, lines in found:
        body = "\n".join(lines).strip()
        if body.startswith("`") and not body.startswith("```") and (
                body.count("`") % 2 or (body.count("`") == 2 and body.endswith("`"))):
            body = body[1:]                                      # a backtick round the step, never one of its own
        if body.endswith("`") and not body.endswith("```") and body.count("`") % 2:
            body = body[:-1]
        body = body.strip()
        ctrl = sorted({m.group(0).lower() for m in _CTRL.finditer(body.split("\n", 1)[0])})
        steps.append({"step": num, "ctrl": ctrl, "body": body[:140], "text": body})
    return steps


# ---- walking the workflow ---------------------------------------------------
_RANGE = re.compile(r"⚙️([0-9][0-9.]*)\s*-\s*⚙️([0-9][0-9.]*)")


def _number(step: str) -> tuple[int, ...]:
    """A step's number as its parts, so `4.10` comes after `4.9`."""
    return tuple(int(part) for part in re.findall(r"[0-9]+", step))


@dataclass
class Workflow:
    """A persona's `⚙️` workflow as something that is walked: a cursor over its steps that follows their control flow.

    The steps are instructions to whoever wears the persona, so performing a step is the agent's; what the walk
    holds is the ORDER — which step is next, how many rounds of the loop are done, and when the terminal step may
    be reached. A step marked `🔁` with a range (`🔁:{⚙️1-⚙️4.3}`) sends the walk back to the range's first step and
    counts a round; the step after it is the terminal one, reached only once the user confirms, and only after a
    whole round — a persona's final output comes after its looping steps, never in place of them. A workflow with
    no loop is walked straight through. The state is plain data (`at`, `rounds`, `done`), so a walk is kept in a
    file between an agent's turns."""
    steps: list[dict]
    at: int = 0
    rounds: int = 0
    done: bool = False

    def __post_init__(self) -> None:
        if not self.steps:                 # a persona with no `⚙️` steps has nothing to walk
            self.done = True

    @property
    def current(self) -> dict | None:
        return None if self.done or not self.steps else self.steps[self.at]

    def _loop_start(self, step: dict) -> int | None:
        """The index a `🔁` step sends the walk back to, or None when the step is no loop: its range's first step, and
        where the workflow has no step of that number up to the loop step, the first one it has past it up to there. A
        range that names none of those, and a `🔁` with no range, send it back to the workflow's first step — a step
        marked `🔁` is always a loop and a loop never leads on, so no range lets the terminal step be reached before a
        whole round."""
        if "🔁" not in step.get("ctrl", []):
            return None
        m = _RANGE.search((step.get("text") or step.get("body") or "").split("\n", 1)[0])       # the line it is marked on
        if m is None:
            return 0
        behind = [s["step"] for s in self.steps[:self.at + 1]]
        if m.group(1) in behind:
            return behind.index(m.group(1))
        return next((i for i, n in enumerate(behind) if _number(n) >= _number(m.group(1))), 0)

    def advance(self, *, confirm: bool = False) -> dict | None:
        """Finish the current step and move to the next one. At a loop step the walk goes back for another round,
        unless `confirm` is given: then it goes on to the step after the loop. Raises `ValueError` when `confirm`
        is given before one whole round is done. Returns the new current step, or None when the walk is done."""
        if self.done:
            return None
        if not self.steps:
            self.done = True
            return None
        start = self._loop_start(self.steps[self.at])
        if start is not None:
            if confirm:
                if self.rounds < 1:
                    raise ValueError("the terminal step is reached only after a whole round of the looping steps: "
                                     "walk the loop once more before confirming")
            else:
                self.rounds += 1
                self.at = start
                return self.current
        if self.at + 1 >= len(self.steps):
            self.done = True
            return None
        self.at += 1
        return self.current

    def state(self) -> dict:
        return {"at": self.at, "rounds": self.rounds, "done": self.done}

    @classmethod
    def load(cls, steps: list[dict], state: dict | None = None) -> "Workflow":
        state = state or {}
        at = int(state.get("at", 0))
        if steps and not 0 <= at < len(steps):
            raise ValueError(f"the saved walk is at step {at}, and the workflow has {len(steps)} steps")
        return cls(steps=steps, at=at, rounds=int(state.get("rounds", 0)), done=bool(state.get("done", False)))


def walk_step(skill_dir: str | Path, *, advance: bool = False, confirm: bool = False, restart: bool = False) -> dict:
    """One move of a compiled persona's walk, kept in `walk.json` beside its `workflow.json`: with no flag, where
    the walk is; `advance` finishes the current step; `confirm` says the user confirmed, so a loop step goes on to
    the terminal step; `restart` begins again. Returns the step to perform now, with the round and whether the walk
    is done."""
    import json
    skill_dir = Path(skill_dir)
    steps = json.loads((skill_dir / "workflow.json").read_text(encoding="utf-8"))
    saved = skill_dir / "walk.json"
    state = None if restart or not saved.is_file() else json.loads(saved.read_text(encoding="utf-8"))
    walk = Workflow.load(steps, state)
    if advance or confirm:
        walk.advance(confirm=confirm)
    saved.write_text(json.dumps(walk.state()) + "\n", encoding="utf-8")
    step = walk.current
    return {"done": walk.done, "round": walk.rounds, "step": step["step"] if step else None,
            "ctrl": step["ctrl"] if step else [], "do": (step.get("text") or step["body"]) if step else None}


# ---- compile ----------------------------------------------------------------
def parse_persona(text: str) -> Persona:
    h = parse_header(text)
    name = h.get("CogID") or h.get("ROLE") or "persona"
    name = re.sub(r"[*]+$", "", name).strip()
    return Persona(
        name=name,
        description=h.get("Mission", f"{name} persona"),
        fields=h,
        legend=extract_legend(text),
        steps=extract_workflow(text),
    )


# ---- the glyph language and the glyph persona's syntax ------------------------
_ARROW = re.compile(r"→|⇒")


def _glyphs(body: str) -> list[str]:
    return [g for g in (_clean_glyph(r) for r in _NONASCII.findall(body)) if g]


def glyph_parses(body: str) -> bool:
    """A body is written in the glyph language when it holds an arrow and a glyph."""
    return bool(_ARROW.search(body)) and bool(_glyphs(body))


def glyph_gate(body: str) -> list[str]:
    """The glyph language's gate: the body is its own glyph chain, its glyphs joined by its arrow with nothing else
    between or around them; prose hidden between glyphs is a violation."""
    glyphs, arrow = _glyphs(body), _ARROW.search(body)
    if len(glyphs) < 2 or not arrow:
        return ["not a glyph chain: it needs two glyphs or more joined by an arrow"]
    canonical = f" {arrow.group(0)} ".join(glyphs)
    if " ".join(body.split()) != canonical:
        return [f"drifts from its glyph chain {canonical!r}"]
    return []


if "glyph" not in LANGUAGES:   # registered once, at this module's first import
    register_language("glyph", glyph_gate, parses=glyph_parses)


@register_syntax
class GlyphPersonaSyntax(PersonaTemplate):
    """The compiled glyph persona's body: who it is with its header fields, the legend of its glyph language, its
    `⚙️` workflow, and how the workflow is walked — written in the glyph language."""
    SYNTAX: ClassVar[str] = "glyph_persona"
    SECTIONS: ClassVar[Tuple[str, ...]] = ("identity", "legend", "workflow", "walk", "modes", "extra")
    LANGUAGE: ClassVar[str] = "glyph"

    identity: Piece
    legend: Piece
    workflow: Piece
    walk: Piece = Field(default_factory=lambda: Text(text=WALK_NOTE))


WALK_NOTE = ("> Terminal output is reached only after a whole round of the looping steps. Walk the workflow "
             "with `chaincompiler persona-step <this folder>` — it says which step to perform now; `--advance` "
             "finishes it, and `--confirm` says the user confirmed, so the walk goes on to the terminal step.")


def _render_body(p: Persona) -> str:
    """The compiled persona's body, rendered through `GlyphPersonaSyntax`."""
    from glyphsteer import render_legend
    h = p.fields
    identity = [f"# {h.get('ROLE', p.name)} — compiled persona"]
    fields = [f"- **{key}**: {h[key]}" for key in ("LAW", "Mission", "FnMx", "ActsLike", "OutputWrapper")
              if h.get(key)]
    if fields:
        identity += ["", *fields]
    steps = []
    for s in p.steps:                       # a step's first line with its control flow, the rest of it beneath
        first, *rest = (s.get("text") or s["body"]).split("\n")
        steps += [f"{s['step']}. {first}" + (f"  _[{', '.join(s['ctrl'])}]_" if s["ctrl"] else ""),
                  *(f"   {line}" if line else "" for line in rest)]
    return GlyphPersonaSyntax(
        identity=Text(text="\n".join(identity)),
        legend=Text(text="\n".join(["## Legend (the glyph vocabulary)", "```", render_legend(p.legend), "```"])),
        workflow=Text(text="\n".join(["## Workflow (⚙️ steps)", "", *steps]))).render()


def lint_pipeline(p: Persona) -> dict | None:
    """If the legend + ChainCompiler grammar gate are available, lint a glyph chain
    drawn from the legend (rulecatcher syntax gate). Returns a verdict or None."""
    try:
        from glyphsteer import GlyphGrammar
    except Exception:
        return None
    glyphs = p.legend.glyphs
    if len(glyphs) < 2:
        return None
    code = p.legend.code(glyphs[:3])
    try:
        with GlyphGrammar(p.legend, scope=f"persona_{slugify(p.name)}") as gg:
            lint = gg.lint(code)
            return {"chain": code, "verdict": lint.verdict}
    except Exception:
        return None


def compile_persona(text: str, out_dir: str | Path) -> dict:
    """Compile a glyph-persona-program → `<cogid>/SKILL.md` + `legend.json`. Raises `ValueError`, before anything is
    written, for a text that holds none of a persona program's three layers."""
    from glyphsteer.legend import to_legend
    p = parse_persona(text)
    if not (p.fields or p.steps or vardefs_text(text)):
        raise ValueError("this is no persona program: it holds no `[ROLE]: …` header, no `[VarDefs]: { … }` legend and "
                         "no `⚙️1) …` step")
    folder = Path(out_dir) / slugify(p.name)
    refuse_page(folder, {"glyphs": ""})
    if not (folder / "SKILL.md").is_file():                       # with no page of ours there, neither is what goes with it
        refuse_others([folder / "legend.json", folder / "workflow.json"], instead="Name another folder")
    import json
    beside = {"legend.json": json.dumps(to_legend(p.legend), indent=2, ensure_ascii=False),
              "workflow.json": json.dumps(p.steps, ensure_ascii=False, indent=2) + "\n"}          # the steps `walk_step` walks
    skill_path = write_skill(p.name, p.description, _render_body(p), out_dir=out_dir,
                             extra={"glyphs": p.legend.code(p.legend.glyphs[:1]) or ""}, also=lambda description: beside)
    legend_path, workflow_path = (skill_path.parent / name for name in beside)
    return {
        "name": p.name,
        "skill": str(skill_path),
        "legend": str(legend_path),
        "workflow": str(workflow_path),
        "axes": len(p.legend.axes),
        "steps": len(p.steps),
        "gate": lint_pipeline(p),
    }
