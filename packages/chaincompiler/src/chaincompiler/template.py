"""template.py — the text a compiler's file writes a chain as.

A text is written as it is, but for what stands in braces: `{name}` a value, a list joined by commas; `{steps: → }` a
list joined by what follows the colon; `{end? … }` a piece that is there only where the value is; `{steps*…}` a piece
once for each of a list, `{it}` the item and `{n}` its number. An item that has parts of its own gives each by its name
there, `{repair*{name}: {crafts:, }}`, in place of an outer thing of that name. `{{` and `}}` are braces; inside a piece, where two closing
braces may as well end two pieces, `}}` is a brace after a `{{` of that same piece. A text is read once, against the names
it may use, so a name that is not there is refused when the compiler is read and never when a chain is compiled.
"""
from __future__ import annotations

import re

_HEAD = re.compile(r"([A-Za-z_]\w*)([:?*]?)")


def _within(known: "set[str] | dict", name: str) -> "set[str] | dict":
    """The names a piece written once for each `name` may use. Names given as a table say what each has of its own: a table
    again, or None for words."""
    if isinstance(known, dict):
        return {**known, **(known[name] or {"it": None}), "n": None}
    return known | {"it", "n"}


def _read(text: str, at: int, known: "set[str] | dict", inside: bool) -> tuple[list, int]:
    """The pieces of `text` from `at`, up to the brace that closes this level: a string, or (name, what to do, its own)."""
    pieces: list = []
    said, opened = "", 0                                    # how many `{{` of this level no `}}` has closed
    while at < len(text):
        if text[at:at + 2] == "{{" or (text[at:at + 2] == "}}" and (opened or not inside)):
            opened = opened + 1 if text[at] == "{" else max(opened - 1, 0)
            said, at = said + text[at], at + 2
        elif text[at] == "}":
            if not inside:
                raise ValueError(f"a closing brace opens nothing, before {text[at + 1:at + 25]!r}; write `}}}}` for a brace, "
                                 "inside a piece after its `{{{{`")
            return [*pieces, said], at + 1
        elif text[at] == "{":
            head = _HEAD.match(text, at + 1)
            if not head:
                raise ValueError(f"no name follows the brace at {text[at:at + 25]!r}; write `{{{{` for a brace")
            name, does = head.groups()
            if name not in known:
                raise ValueError(f"{{{name}}} names nothing there is; there is {', '.join(sorted(known))}")
            if isinstance(known, dict) and known[name] and does in ("", ":"):
                raise ValueError(f"{{{name}}} has parts of its own: write `{{{name}*…}}` with them inside")
            own, at = _read(text, head.end(), _within(known, name) if does == "*" else known, True)
            if not does and own != [""]:
                raise ValueError(f"after {{{name} stands {str(own[0])[:20]!r}: a name is followed by `}}`, `:`, `?` or `*`")
            pieces += [said, (name, does, own)]
            said = ""
        else:
            said, at = said + text[at], at + 1
    if inside:
        raise ValueError("a brace is never closed: each piece that opens, `{name*` or `{name?`, ends with a `}` of its own, the inner one first")
    return [*pieces, said], at


def _write(pieces: list, values: dict) -> str:
    out = []
    for piece in pieces:
        if isinstance(piece, str):
            out.append(piece)
            continue
        name, does, own = piece
        value = values[name]
        items = value if isinstance(value, list) else [] if value is None else [value]
        if does == "?":
            out.append(_write(own, values) if items and items != [""] else "")
        elif does == "*":
            out += [_write(own, {**values, **(item if isinstance(item, dict) else {"it": item}), "n": n})
                    for n, item in enumerate(items, 1)]
        else:
            out.append((_write(own, values) if does else ", ").join(map(str, items)))
    return "".join(out)


class Template:
    """A text with names in braces, read against the names it may use (`ValueError` for one it may not)."""

    def __init__(self, text: str, known: "set[str] | dict"):
        self.pieces, _ = _read(text, 0, known, False)

    def write(self, **values) -> str:
        return _write(self.pieces, values)


__all__ = ["Template"]
