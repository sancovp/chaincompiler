"""family.py — a family of compilers: what they share, what each fills in, and the compiler a filled-in form makes
(DESIGN.md §5, COMPILE A METACOMPILER).

What compilers share is found, never declared: their files are compared key by key, the texts of `[writes]` one by one and
every other table whole, since the order of the parts, or the examples of a language, mean something only together. What
all of them state alike is shared; the rest is filled in. A family is a maker of compilers, narrower than
`ChainCompiler` alone by as much as it shares, and `compile a compiler` takes either.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from .compiler import ChainCompiler, read_spec, toml_text

BY_TEXT = ("writes",)             # the tables whose keys are compared one by one


def _flat(spec: dict) -> dict:
    out = {}
    for key, value in spec.items():
        if key in BY_TEXT and isinstance(value, dict):
            out.update({f"{key}.{own}": v for own, v in value.items()})
        else:
            out[key] = value
    return out


def _whole(flat: dict) -> dict:
    out: dict = {}
    for key, value in flat.items():
        table, dot, own = key.partition(".")
        if dot:
            out.setdefault(table, {})[own] = value
        else:
            out[key] = value
    return out


def _alike(a, b) -> bool:
    """Whether two things of two files are the same, a table's order counted."""
    return a == b and (not isinstance(a, dict) or list(a) == list(b))


@dataclass
class Family:
    """What compilers share (`shared`), what each of them fills in (`fills`), and what one may leave out (`may_fill`)."""
    name: str
    members: list[str]
    shared: dict
    fills: list[str]
    may_fill: list[str]

    @classmethod
    def of(cls, name: str, members: list[ChainCompiler]) -> "Family":
        """The family of two or more compilers. `ValueError` for fewer, for two of one name, for compilers that share
        nothing, and for a family that would not give a member back."""
        names = [m.name for m in members]
        if len(set(names)) < 2 or len(set(names)) < len(names):
            raise ValueError(f"a family is found by comparing two compilers or more, each another; given: {', '.join(names) or 'none'}")
        specs = [_flat(m.spec()) for m in members]
        keys = list(dict.fromkeys(key for spec in specs for key in spec))
        shared = {k: specs[0][k] for k in keys if all(k in s and _alike(s[k], specs[0][k]) for s in specs)}
        if not shared:
            raise ValueError(f"{', '.join(names)} share nothing: no key of their files says the same in all of them, so there is no family")
        family = cls(name, names, shared, [k for k in keys if k not in shared and all(k in s for s in specs)],
                     [k for k in keys if not all(k in s for s in specs)])
        for member, spec in zip(members, specs):
            if _flat(family.fill(family.form_of(member)).spec()) != spec:
                raise ValueError(f"the family {name!r} does not give {member.name} back")
        return family

    def apart(self, compiler: ChainCompiler) -> dict[str, tuple]:
        """What keeps a compiler out of the family: each shared thing it states otherwise, as (the family's, its own)."""
        own = _flat(compiler.spec())
        return {k: (v, own.get(k)) for k, v in self.shared.items() if not _alike(v, own.get(k))}

    def form_of(self, compiler: ChainCompiler) -> dict:
        """What a compiler fills in: its file without what the family shares."""
        return _whole({k: v for k, v in _flat(compiler.spec()).items() if k not in self.shared})

    def fill(self, form: dict) -> ChainCompiler:
        """The compiler a filled-in form makes with what the family shares. `ValueError` naming every shared thing the form
        says otherwise and everything it was asked for and leaves out."""
        given = _flat(form)
        wrong = [f"`{k}` is shared, and the form says it otherwise\n      the family: {self.shared[k]!r}\n      the form:   {v!r}"
                 for k, v in given.items() if k in self.shared and not _alike(v, self.shared[k])]
        wrong += [f"`{k}` is not filled in" for k in self.fills if k not in given]
        if wrong:
            raise ValueError(f"no compiler of the family {self.name!r} is made from this form:\n  " + "\n  ".join(wrong))
        return ChainCompiler.of(_whole({**self.shared, **given}))

    # ── its file, and the blank form ─────────────────────────────────────────────────────────────────────────────
    def text(self) -> str:
        return toml_text({"family": self.name, "members": self.members, "fills": self.fills, "may_fill": self.may_fill,
                          "shared": _whole(self.shared)})

    @classmethod
    def load(cls, path: str | Path) -> "Family":
        """The family a file states. `ValueError` for a file that states none."""
        spec = read_spec(path)
        kinds = {"family": str, "members": list, "fills": list, "may_fill": list, "shared": dict}
        if set(spec) != set(kinds) or not all(isinstance(spec[k], t) for k, t in kinds.items()):
            raise ValueError(f"{path} is no family's file: it states {', '.join(kinds)}, and nothing else")
        return cls(spec["family"], spec["members"], _flat(spec["shared"]), spec["fills"], spec["may_fill"])

    def blank_form(self, example: ChainCompiler) -> str:
        """The form a new compiler of the family is filled in on: each thing asked for, empty, under what `example` has."""
        own = _flat(example.spec())
        asked = [*self.fills, *self.may_fill]
        lines = [f"# A new compiler of the family {self.name}: fill this in, then",
                 f"#   chaincompiler compiler new <this file> --family {self.name}.toml --out <a folder>",
                 f"# What the family shares is not asked for: {', '.join(self.shared)}.",
                 f"# After each `#` stands what {example.name} has there.", ""]

        def ask(key: str, value, inside: str = "") -> None:
            shown = toml_text({inside or key: value}) if isinstance(value, dict) else toml_text({key: value})
            lines.extend(f"# {row}".rstrip() for row in shown.rstrip("\n").split("\n"))
        plain = [k for k in asked if "." not in k and not isinstance(own.get(k), dict) and k != "also"]
        for key in plain:
            may = key in self.may_fill
            if key in own:
                ask(key, own[key])
            blank = "[]" if isinstance(own.get(key), list) else "true" if isinstance(own.get(key), bool) else '""'
            lines += [f"# (may be left out) {key} = {blank}" if may else f"{key} = {blank}", ""]
        tables = list(dict.fromkeys(k.partition(".")[0] for k in asked if k not in plain))
        for table in tables:
            texts = [k.partition(".")[2] for k in asked if k.startswith(table + ".")]
            held = {t: own[f"{table}.{t}"] for t in texts if f"{table}.{t}" in own} if texts else own.get(table)
            if held:
                ask(table, held)
            lines.append(f"[{table}]" if table in self.fills or any(f"{table}.{t}" in self.fills for t in texts)
                         else f"# (may be left out) [{table}]")
            lines += [f'{t} = ""' if f"{table}.{t}" in self.fills else f'# (may be left out) {t} = ""' for t in texts]
            lines.append("")
        return "\n".join(lines)


def write_family(name: str, members: list[ChainCompiler], out_dir: str | Path) -> tuple[Family, list[Path]]:
    """Find what compilers share and what each fills in, and write the maker of such compilers: `<name>.toml`, and `<name>-form.toml`, which
    asks for the rest. Written over nothing."""
    if not re.fullmatch(r"[A-Za-z][\w-]*", name):
        raise ValueError(f"a family cannot be called {name!r}: letters, digits, `_` and `-`, a letter first")
    family, out_dir = Family.of(name, members), Path(out_dir)
    files = {out_dir / f"{name}.toml": family.text(), out_dir / f"{name}-form.toml": family.blank_form(members[0])}
    there = [str(path) for path in files if path.exists()]
    if there:
        raise FileExistsError(f"{' and '.join(there)} there already, and nothing is written over it")
    out_dir.mkdir(parents=True, exist_ok=True)
    for path, text in files.items():
        path.write_text(text, encoding="utf-8")
    return family, list(files)

__all__ = ["Family", "write_family"]
