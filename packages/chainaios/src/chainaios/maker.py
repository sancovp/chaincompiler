"""maker.py — an agent made out of a folder of its sources, and made again over itself (DESIGN.md §8, AN AGENT OUT OF A FOLDER).

`agent.toml` in the folder names the parts and holds none of them: who the agent is, its role, its families of chains, its rules, the finished
skills it is given, the definition by which Claude Code calls it, and what whoever installs it fills in. `make` makes the agent beside its
place, tries it, and moves it in only when every check holds. CompiloApe, ChainCompiler's own agent, is made so."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
import json
import os
import re
import shutil
import tempfile
import time
import tomllib

import accc
from chaincompiler import slugify
from skilltree import Skill

from .aios import Folder
from .gba import _reindex, as_role, default_rule_blocks, give_skill, load_gba, loads, make_gba
from .order import AS_GIVEN, BY_MEANING, Order, read as read_order
from .record import record_aios

FILE = "agent.toml"
ENV = "CHAINCOMPILER_AIOS_RECORD"
KEYS = {"domain": str, "unit": str, "persona": str, "role": str, "definition": str, "rules": list, "given": str, "order": str, "asked": list, "asks": list, "needs": str, "chains": dict}
MUST = ("domain", "persona", "role", "chains")


# by what Claude Code calls an agent whose sources bring no definition of their own
CALLED = """You are {{PERSONA}}, the agent of {{DOMAIN}}, seated in your own folder: its `CLAUDE.md` is your role, and its rules are your own. Follow them.

Open every task with one short paragraph that plans it through your moves, {{MOVES}}, in order. Then do the work, and end by reporting what you did and where it lies."""


class Refused(ValueError):
    """The agent is not made, and nothing was changed."""


def _version(text: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", text)[:3])


@dataclass
class Sources:
    """An agent's sources, read whole and found fit: what `agent.toml` names, each part by what it holds."""
    folder: Path
    domain: str
    persona: object
    role: str
    chains: dict[str, tuple[str, list[str]]]           # a family's name -> when it is wanted, its example chains, the first the one it holds
    definition: str | None = None
    unit: str | None = None                            # the published unit it was made for, by its name
    rules: dict[str, str] = field(default_factory=dict)
    given: list[Path] = field(default_factory=list)
    order: Order | str | None = None                   # where each skill of `given` stands: said of each, `as-given`, or None, nobody said
    asked: list[str] = field(default_factory=list)     # what somebody can ask the agent for: its skills, by the names they have in its tree
    asks: list[str] = field(default_factory=list)      # what the agent asks whoever installs it for: files to fill in

    @property
    def moves(self) -> str:
        return " → ".join(m.name for m in self.persona.moves)

    def pile(self) -> dict[str, tuple[str, str]]:
        """The finished skills, as whoever says where they stand reads them: name -> its line, its page."""
        return {slugify(skill.name): (skill.description, skill.content) for skill in map(Skill.read, self.given)}

    def filled(self, text: str, name: str) -> str:
        return text.replace("{{NAME}}", name).replace("{{DOMAIN}}", self.domain).replace("{{PERSONA}}", self.persona.name).replace("{{MOVES}}", self.moves)

    def called_by(self, name: str) -> str:
        """The definition by which Claude Code calls it: its maker's own, else one that says who it is and when each of its families is wanted."""
        if self.definition:
            return self.filled(self.definition, name)
        who = f": {self.persona.blurb.rstrip('.')}" if self.persona.blurb else ""
        return Skill.new(name, f"{self.persona.name}, the agent of {self.domain}{who}. Call it {' · '.join(when for when, _ in self.chains.values())}", self.filled(CALLED, name)).text()

    @classmethod
    def read(cls, folder: str | Path) -> "Sources":
        """The sources in a folder, every fault in what `agent.toml` says named at once."""
        from corcc.notation import Move, PersonaSpec
        from . import __version__
        folder = Path(folder).resolve()
        file = folder / FILE
        if not file.is_file():
            raise Refused(f"{folder} holds no {FILE}, which names the parts of an agent")
        try:
            said = tomllib.loads(file.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            raise Refused(f"{file} cannot be read: {exc}") from None
        wrong = [f"`{key}` means nothing here; there are {', '.join(KEYS)}" for key in said if key not in KEYS]
        wrong += [f"`{key}` is not given" for key in MUST if not said.get(key)]
        wrong += [f"`{key}` is no {'text' if kind is str else 'list' if kind is list else 'table'}" for key, kind in KEYS.items() if key in said and not isinstance(said[key], kind)]
        if wrong:
            raise Refused(f"{file} tells no agent:\n  " + "\n  ".join(wrong))
        if said.get("needs") and _version(__version__) < _version(said["needs"]):
            raise Refused(f"this ChainCompiler is {__version__}, and {said['domain']} needs {said['needs']} or newer")

        def text(name: str, what: str) -> str:
            at = folder / name if isinstance(name, str) else folder
            if not at.is_file() or not at.resolve().is_relative_to(folder):
                wrong.append(f"{what} names {name!r}, and no such file lies in the folder")
                return ""
            return at.read_text(encoding="utf-8")

        persona, chains = None, {}
        if (held := text(said["persona"], "`persona`")):
            try:
                spec = json.loads(held)
                persona = PersonaSpec(name=spec["name"], blurb=spec.get("blurb", ""), moves=tuple(Move(m["name"], tuple(m.get("cues", []))) for m in spec["moves"]))
            except (ValueError, KeyError, TypeError) as exc:
                wrong.append(f"{said['persona']} is no persona: it needs a name and moves, each with a name ({exc})")
        for family, entry in said["chains"].items():
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", family):
                wrong.append(f"the family {family!r}: small letters, digits and hyphens")
            if not isinstance(entry, dict) or set(entry) != {"examples", "when"} or not all(isinstance(v, str) and v.strip() for v in entry.values()):
                wrong.append(f"`[chains.{family}]` says `examples`, a file of chains, and `when`, the line it stands in the tree by, and nothing else")
                continue
            lines = [line.strip() for line in text(entry["examples"], f"`[chains.{family}]`").splitlines() if line.strip()]
            if len(lines) == 1 or not lines and (folder / entry["examples"]).is_file():
                wrong.append(f"{entry['examples']} holds {len(lines)} chain(s); it needs two or more, so that each is tried by a language made from the others")
            chains[family] = (entry["when"], lines)
        if "unit" in said and not re.fullmatch(r"[A-Za-z0-9][\w.-]*", said["unit"]):
            wrong.append(f"`unit` is {said['unit']!r}: it says which published unit the agent was made for, by its name alone and never by a folder")
        role = text(said["role"], "`role`")
        definition = text(said["definition"], "`definition`") if said.get("definition") else None
        rules = {}
        for name in said.get("rules", []):
            held = text(name, "`rules`")
            if held:
                rules[Path(name).name.removeprefix("rule-")] = held
        every = default_rule_blocks(said["domain"])
        for name in rules:
            if not re.fullmatch(r"\d\d-[\w-]+\.md", name):
                wrong.append(f"the rule `rule-{name}`: `rule-<two digits>-<its name>.md`")
            elif name not in every and (same := [one for one in every if one[:3] == name[:3]]):
                wrong.append(f"the rule `rule-{name}` has the number of `{same[0]}`, which every agent gets, and another name: call it `rule-{same[0]}` to put it in that one's place, or give it a number of its own")
        given = []
        if said.get("given"):
            at = folder / said["given"]
            given = [one for one in (Folder(at).entries() if at.is_dir() else []) if (one / "SKILL.md").is_file()]
            outside = [one.name for one in given if not (one / "SKILL.md").resolve().is_relative_to(folder)]
            if outside or not at.resolve().is_relative_to(folder):
                wrong.append(f"`given` names {said['given']!r}, and what it leads to lies outside the folder: {', '.join(outside) or at.resolve()}")
            elif not given:
                wrong.append(f"`given` names {said['given']!r}, and no skill's folder lies in it")
            wrong += [f"the skill in {one} would not load: its head gives no name and description that can be read" for one in given if not loads(Skill.read(one, errors="replace"))]
        order = said.get("order")
        if order is not None and order != AS_GIVEN and not wrong:
            if not given:
                wrong.append("`order` says where finished skills stand, and `given` names none")
            elif (held := text(order, "`order`")):
                try:
                    order = read_order(held, [slugify(Skill.read(one).name) for one in given])
                except ValueError as exc:
                    wrong.append(f"{order}: {exc}")
        every_one = {**{slugify(Skill.read(one).name): slugify(Skill.read(one).name) for one in given if not wrong}, **{family: f"{said['domain']}-{family}" for family in chains}}
        asked = said.get("asked") or [name for name in every_one if name not in chains] or list(chains)
        wrong += [f"`asked` names {name!r}, which is neither a family of its chains nor a finished skill it is given: {', '.join(every_one)}" for name in asked if name not in every_one]
        asks = said.get("asks", [])
        wrong += [f"`asks` names {name!r}: a file's name ending in .md" for name in asks if not isinstance(name, str) or not re.fullmatch(r"[\w-]+\.md", name)]
        if wrong:
            raise Refused(f"{file} tells no agent:\n  " + "\n  ".join(wrong))
        return cls(folder, said["domain"], persona, role, chains, definition, said.get("unit"), rules, given, order, [slugify(f"{said['domain']}-loop"), *(slugify(every_one[name]) for name in asked)], asks)


def what_stands(root: Path, src: Path, domain: str) -> str:
    """`none`: neither the agent's folder nor its sources are there. `install`: this very agent stands there. `foreign`: anything else, a file,
    a link, another agent."""
    present = [p for p in (root, src) if p.exists() or p.is_symlink()]
    if not present:
        return "none"
    if any(p.is_symlink() or not p.is_dir() for p in present):
        return "foreign"
    try:
        return "install" if json.loads((root / "gba.json").read_text(encoding="utf-8")).get("domain") == domain else "foreign"
    except (OSError, ValueError):
        return "foreign"


def try_examples(sources: Sources, db: str) -> dict[str, list[dict]]:
    """Each example chain against the language made from the OTHERS of its family: held to one made with itself in it, it passes whatever it says."""
    out = {}
    for family, (_, lines) in sources.chains.items():
        out[family] = []
        for n, line in enumerate(lines):
            language = accc.forge(f"{sources.domain}-{family}-without-{n + 1}", lines[:n] + lines[n + 1:], db=db)
            violations, suggestions = accc.gate(language, line)
            out[family].append({"line": line, "violations": [str(v) for v in violations], "suggestions": [str(s) for s in suggestions], "clean": not violations})
    return out


def _paths(node: dict, above: tuple = ()) -> set[str]:
    here = (*above, node.get("name", "?"))
    return {"/".join(here)} | {p for child in node.get("children", []) for p in _paths(child, here)}


def _files(folder: Path, name: str | None = None) -> list[Path]:
    """Every file below a folder, or those of one name."""
    return [at / file for at, files in Folder(folder).every_file() for file in files if name in (None, file)]


def _head(page: Path) -> dict:
    """A page's name and its line, where a reader finds both; else nothing."""
    skill = Skill.read(page.parent, errors="replace") if page.name == "SKILL.md" else Skill.parse(page.read_text(encoding="utf-8", errors="replace"))
    return {"name": skill.name, "description": skill.description} if skill.name and skill.description else {}


def _folder_for_the_old(place: Path, name: str) -> Path:
    """A new folder beside the agent for the one that stood there, named by the hour. No launcher, list or record names it."""
    said = f".{name}.before-{time.strftime('%Y-%m-%d-%H%M%S')}"
    for n in range(1, 1000):
        at = place / (said if n == 1 else f"{said}-{n}")
        try:
            at.mkdir()
            return at
        except FileExistsError:
            continue
    raise Refused(f"{place / said} and its like are there already")


def _swap(new: tuple[Path, Path], to: tuple[Path, Path], aside: Path | None) -> None:
    """The old folder and its sources aside, the new ones in their place; on any failure, an interrupt among them, everything back where it was."""
    try:
        for old in to if aside else ():
            if old.exists():
                os.replace(old, aside / old.name)
        for made, at in zip(new, to):
            os.replace(made, at)
    except BaseException:
        for made, at in zip(new, to):                      # what was moved is asked of the folders, since a stop can fall right after a move
            if at.exists() and not made.exists():
                os.replace(at, made)
        if aside is not None:
            for old in to:
                if (aside / old.name).exists():
                    os.replace(aside / old.name, old)
            aside.rmdir()
        raise


@contextmanager
def _recorded_in(file: Path):
    """The record of made agents is `file` meanwhile: `make_gba` records the folder it makes, and here that is one that will be moved."""
    was = os.environ.get(ENV)
    os.environ[ENV] = str(file)
    try:
        yield
    finally:
        if was is None:
            os.environ.pop(ENV, None)
        else:
            os.environ[ENV] = was


def make(sources: Sources | str | Path, place: str | Path, name: str, *, answers: dict[str, str] | None = None, replace: bool = False, discard_grown: bool = False) -> dict:
    """Make the agent into `<place>/<name>` and tell how it went: `closed`, each of its `checks`, and where everything stands. `answers` holds the text of
    each file the sources ask whoever installs it for; it stands among the agent's rules.

    `Refused`, with nothing changed: finished skills of which nobody said where they stand, a name that is no agent's, a place where something else stands, this agent standing there already without
    `replace`, an answer that is missing or was not asked for, and chains it grew since that its sources don't hold, unless `discard_grown`. Made over
    itself the agent keeps its `kb/` and every definition in its folder but its own; the old folder and its sources are moved whole into a folder beside it, whose place the
    report says. Where a check fails nothing is placed, and the report says which."""
    sources = sources if isinstance(sources, Sources) else Sources.read(sources)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise Refused(f"the name {name!r} must be lower-case letters, digits and dashes")
    if sources.given and sources.order is None:
        raise Refused(f"nobody has said where {', '.join(sources.pile())} stand in the tree of {sources.domain}: `order` in {FILE} names the file that says it, or is \"{AS_GIVEN}\"")
    answers = dict(answers or {})
    if sorted(answers) != sorted(sources.asks):
        raise Refused(f"{sources.domain} asks whoever installs it for {', '.join(sources.asks) or 'nothing'}, and was given {', '.join(sorted(answers)) or 'nothing'}")
    place = Path(place).resolve()
    root, src = place / name, place / f".{name}.src"
    stands = what_stands(root, src, sources.domain)
    if stands == "foreign":
        raise Refused(f"{root} or {src} is there and is not a {sources.persona.name} install, but a file, a link or something else: choose another place or name")
    if stands == "install" and not replace:
        raise Refused(f"{sources.domain} stands in {root} already: `--replace` makes it again, and its kb/ and the other definitions in it are kept")
    defaults = default_rule_blocks(sources.domain)
    rules = {**defaults, **sources.rules, **answers}
    role = sources.filled(sources.role, name)

    place.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=f".{name}.forging-", dir=place))
    try:
        new_root, new_src = work / name, work / f".{name}.src"
        with _recorded_in(work / "record.json"):
            tried = try_examples(sources, str(work / "corpus.db"))
            gba = make_gba(sources.domain, new_root, atoms={f"{sources.domain}-{family}": (lines[0], when) for family, (when, lines) in sources.chains.items()},
                           persona=sources.persona, role_block=role, rule_blocks=rules, unit=sources.unit, asked=sources.asked, order=None if sources.order == AS_GIVEN else BY_MEANING)
            try:
                gave = give_skill(gba, *sources.given, order=sources.order) if sources.given else []
            except ValueError as exc:
                raise Refused(f"what {FILE} gives cannot be given: {exc}") from None
        definition = gba.agents_dir / f"{name}.md"
        gba.agents_dir.mkdir(parents=True, exist_ok=True)
        definition.write_text(sources.called_by(name), encoding="utf-8")

        carried, grown = {"kb": [], "agent_files": []}, []
        if stands == "install":
            grown = sorted(_paths(json.loads((root / "gba.json").read_text(encoding="utf-8"))) - _paths(json.loads(gba.manifest.read_text(encoding="utf-8"))))
            if grown and not discard_grown:
                raise Refused(f"{root} grew what its sources do not hold ({', '.join(grown)}), and the new one would be without it: "
                              f"`--discard-grown` leaves it in the old folder alone")
            if (root / "kb").is_dir():
                shutil.copytree(root / "kb", gba.kb, dirs_exist_ok=True)
                carried["kb"] = sorted(p.relative_to(root / "kb").as_posix() for p in _files(root / "kb"))
            there = Folder(root).agents_dir
            for file in Folder(there).entries() if there.is_dir() else []:
                if file.name != definition.name and file.is_file():
                    gba.agents_dir.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(file, gba.agents_dir / file.name)
                    carried["agent_files"].append(file.name)

        profile = json.loads(gba.manifest.read_text(encoding="utf-8")).get("_profile") or {}
        pages = sorted(p for folder in (new_root, new_src) for p in _files(folder, "SKILL.md"))
        unread = [str(p.relative_to(work)) for p in pages if not _head(p)]
        names = sorted({_head(p).get("name", "?") for p in _files(new_root, "SKILL.md")})
        written = {p.name: p.read_text(encoding="utf-8") for p in Folder(gba.rules_dir).entries()}
        text = gba.claude_md.read_text(encoding="utf-8")
        holds = lambda skill: any(n.endswith(skill) for n in names)
        checks = {
            "corpus_gates_clean": all(row["clean"] for rows in tried.values() for row in rows),
            "closed": bool(gba.closed) and gba.report.get("violations") == 0,
            "chains": all(holds(f"{sources.domain}-{family}") for family in sources.chains),
            "given_skills": all(holds(folder.name) for folder in sources.given),
            "loop_flow": holds(f"{sources.domain}-loop"),
            "bandit_chain_system": (gba.skills_root / "bandit-chain-system" / "SKILL.md").is_file(),
            "frontmatter": not unread,
            "rules_in_profile": sorted(profile.get("rules") or {}) == sorted(rules) and written == rules,
            "role_in_profile": profile.get("role") == role and text == as_role(role),
            "agent_defined": _head(definition).get("name") == name,
            "unit_in_profile": profile.get("unit") == sources.unit,
            "asked_in_profile": profile.get("asked") == sources.asked and all(map(holds, sources.asked)),
            "kb": gba.kb.is_dir(),
        }
        report = {
            "name": name, "folder": str(root), "sources": str(src), "persona": sources.persona.name, "moves": sources.moves, "over": stands,
            "corpus_gates": tried, "tree_skills": names, "rules": sorted(written), "unparsed_frontmatter": unread, "carried": carried,
            "left_beside_given": {skill["name"]: skill["left"] for skill in gave if skill["left"]},
            "discarded_grown": grown, "gba": {k: gba.report.get(k) for k in ("sequence", "violations", "indexed_skills", "lords")},
            "checks": checks, "closed": all(checks.values()),
        }
        if not report["closed"]:
            return {**report, "placed": False}
        aside = _folder_for_the_old(place, name) if stands == "install" else None
        _swap((new_root, new_src), (root, src), aside)
        report["kept"] = str(aside) if aside else None
        report["kept_note"] = aside and (f"the folder as it was stands whole in {aside}; its kb/ and other agent files are in the "
                                         f"new one, and what somebody changed besides is to be taken over from there by hand")
        _reindex(load_gba(root))                            # its search index, for the place it now has
        try:                                               # the agent is placed and whole whether or not its row could be written
            record_aios(root, domain=sources.domain)
            report["recorded"] = True
        except OSError as exc:
            report["recorded"], report["record_error"] = False, str(exc)
        return report
    finally:
        if work.exists():
            shutil.rmtree(work)


__all__ = ["FILE", "Refused", "Sources", "make", "try_examples", "what_stands"]
