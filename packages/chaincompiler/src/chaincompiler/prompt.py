"""prompt.py — a prompt looked at by the prompt builder's own blocks, and every chain in a text that stands there already (DESIGN.md §14).

A prompt is an ordered row of blocks (APE, `design/terms.md`), each told as `{"type": ..., **fields}`; kept, it is APE's prompt template, a folder with a
`template.json` that names the blocks' files in their order. APE has no fixed parts for a prompt, and so none is asked for here. It builds the
blocks; what it lets through is looked at here: a field no block has, a slot nobody filled, a block that says nothing, a chain that is none.

    faults(blocks)              what is wrong with a row of blocks, every fault at once
    chains_wrong(text)          each chain in a text that cannot be read as one, by its line
    template(name, blocks, …)   the files of a prompt template, by their names
"""
from __future__ import annotations

import json
import re
import string

from prompt_engineering.blocks import REGISTRY, block_from_dict, render_prompt

from .answer import Fault

# a line that sets out to be a chain: a bracket, then its arrow, or the next bracket with an arrow after it
_CHAIN = re.compile(r"\[([^\]\n().,;:·]{1,60}⇒|[^\]\n]*\]\s*(⇒|[\[|].*⇒))")
_FENCE = re.compile(r"\s*(`{3,}|~{3,})\s*(\w*)")
_FORM = "each step in its own brackets, an arrow between two, and what it comes to between bars at the end"
_SIGNS = "[]|⇒"


def _chain_wrong(chain: str) -> bool:
    """The shape APE's `rune_gate` asks for, with a bracket left open seen as well, and with a step that is a sign alone, as `🧭 ⇒ 🎯 ⇒ |📜|` has them."""
    *steps, held = re.split(r"\s*⇒\s*", chain.strip())
    return not steps or not re.fullmatch(r"\|[^\[\]|⇒]+\|", held) or not all(re.fullmatch(r"\[[^\[\]|⇒]+\]|[^\sA-Za-z0-9\[\]|⇒]{1,4}", step) for step in steps)


def _mended(chain: str) -> str:
    """How that very chain would be written: its own words, each in its brackets. Somebody who is shown a sample instead takes the sample for the mend."""
    words = [w.strip() for w in re.split(r"[\[\]|⇒]+", chain) if w.strip()]
    return " ⇒ ".join([*(f"[{w}]" for w in words[:-1]), f"|{words[-1]}|"]) if len(words) > 1 else ""


def chains_in(text: str) -> list[tuple[int, str]]:
    """Every line that is written as a chain, with its number: one that begins with a bracket and goes on by an arrow, and any line of a `rune` fence.
    What lies in a fence of another language is code."""
    found, fence, lang = [], "", ""
    for n, line in enumerate(text.splitlines(), 1):
        mark = _FENCE.match(line)
        if mark and (not fence or line.strip().startswith(fence) and not mark[2]):
            fence, lang = ("", "") if fence else (mark[1], mark[2].lower())
            continue
        said = re.sub(r"\s+#\s.*$", "", line.strip()) if lang == "rune" else re.sub(r"^(?:[-*+]|\d+\.)\s+", "", line.strip()).strip("`").strip()
        if said and (lang == "rune" or lang == "" and _CHAIN.match(said)):
            found.append((n, said))
    return found


def chains_wrong(text: str) -> list[Fault]:
    return [Fault(f"line {n}, {chain!r}, is no chain", (f"if these are its steps, write it `{_mended(chain)}`: " if _mended(chain) else "write ") + _FORM) for n, chain in chains_in(text) if _chain_wrong(chain)]


def _words(value) -> list[str]:
    """Every name of a step in a chain's fields, however they are nested."""
    if isinstance(value, str):
        return [value]
    return [w for one in value for w in _words(one)] if isinstance(value, (list, tuple)) else []


def _one_wrong(spec, where: str) -> list[Fault]:
    if not isinstance(spec, dict):
        return [Fault(f"{where} is {spec!r}", 'a block is written {"type": "Section", "heading": "...", "body": "..."}')]
    kind = spec.get("type")
    cls = REGISTRY.get(kind) if isinstance(kind, str) else None
    if cls is None:
        return [Fault(f"{where} has " + (f"the type {kind!r}, and there is no such block" if kind else "no `type`"), f"there are {', '.join(sorted(n for n, c in REGISTRY.items() if c.__module__.split('.')[-1] in ('blocks', 'cognition')))}")]
    where, has = f"{where}, {kind}", list(cls.model_fields)
    out = [Fault(f"{where}: `{key}` means nothing there", f"it has {', '.join(f'`{f}`' for f in has)}") for key in spec if key != "type" and key not in has]
    if kind == "Group":
        held = spec.get("pieces")
        if not isinstance(held, list) or not held:
            return [*out, Fault(f"{where} holds no block", "`pieces` is a list of them")]
        return out + [fault for n, one in enumerate(held, 1) for fault in _one_wrong(one, f"{where}, piece {n}")]
    try:
        block = block_from_dict(spec)
    except ValueError as exc:                                # the block library's own refusal is one, and names each field
        told = exc.errors() if hasattr(exc, "errors") else []
        return out + ([Fault(f"{where}: `{'.'.join(map(str, one['loc']))}`: {one['msg'][0].lower()}{one['msg'][1:]}") for one in told] or [Fault(f"{where}: {exc}")])
    if kind == "Template":
        try:
            slots = {re.split(r"[.\[]", name)[0] for _, name, _, _ in string.Formatter().parse(spec["template"]) if name is not None}
        except ValueError as exc:
            return [*out, Fault(f"{where}: its template cannot be read, {exc}", "a brace that is no slot is written twice, `{{`")]
        empty = sorted(slots - set(spec.get("values") or {}))
        if empty:
            return [*out, Fault(f"{where}: nobody filled {', '.join(f'`{{{slot}}}`' for slot in empty)}", "`values` says what each slot holds")]
    chain = {key: getattr(block, key) for key in ("foci", "held", "steps", "goal") if key in cls.model_fields}
    if chain:
        if not chain.get("foci", chain.get("steps")):
            out.append(Fault(f"{where} has no step", f"`{'foci' if 'foci' in chain else 'steps'}` lists them"))
        if not chain.get("held", chain.get("goal")):
            out.append(Fault(f"{where} has nothing it comes to", f"`{'held' if 'held' in chain else 'goal'}` says it"))
        return out + [Fault(f"{where}: the step {word!r} holds a sign of a chain", "a step is its name alone; the brackets and arrows are written for you")
                      for value in chain.values() for word in _words(value) if any(sign in word for sign in _SIGNS)]
    try:
        text = block.render()
    except Exception as exc:                                 # noqa: BLE001 — whatever a block cannot write is a fault of its text
        return [*out, Fault(f"{where} cannot be written, {type(exc).__name__}: {exc}")]
    if kind == "Role":
        out += [Fault(f"{where}: `{key}` ends in a full stop", "leave it out, it is written for you") for key in ("role", "mission") if str(spec.get(key) or "").rstrip().endswith(".")]
    if not text.strip():
        out.append(Fault(f"{where} says nothing", "write its words, or leave the block out"))
    return out + [Fault(f"{where}: {fault.is_}", fault.mend) for fault in chains_wrong(text)]


def faults(blocks) -> list[Fault]:
    """What is wrong with a prompt's blocks, each fault by the block it stands in."""
    if not isinstance(blocks, list) or not blocks:
        return [Fault("a prompt is a list of blocks, and there is none", 'write `"blocks": [{"type": "Role", "role": "..."}]`')]
    return [fault for n, one in enumerate(blocks, 1) for fault in _one_wrong(one, f"block {n}")]


def template(name: str, blocks: list[dict], description: str = "") -> dict[str, str]:
    """The files of a prompt template as APE keeps one: its `render_template(name, base=<the folder it lies in>)` gives the prompt."""
    def text(held) -> str:
        return json.dumps(held, indent=2, ensure_ascii=False) + "\n"
    files = {f"{n:02d}-{one['type'].lower()}.json": text(one) for n, one in enumerate(blocks, 1)}
    return {"template.json": text({"name": name, "description": description, "blocks": list(files)}), **files}


__all__ = ["chains_in", "chains_wrong", "faults", "render_prompt", "template"]
