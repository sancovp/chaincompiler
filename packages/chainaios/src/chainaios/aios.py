"""aios.py — the general AIOS: the one object every maker calls (DESIGN.md §8, THE GENERAL AIOS).

An AIOS is a folder that carries a devdir: a program its harness runs by reading it. `Aios` is that kind as an object,
and every agent shape of this package is a case of it.

  - TWO PLACES. A workspace, where its main skillchain runs and what it makes is saved, and a dev space, where its
    development skillchain runs and its own program changes — a worktree of its repository, never the folder in use.
    Exploit is a run in the workspace (`exploit_path`); explore is a change written in the dev space (`explore_path`).
    A GBA is the case where both are its one folder.
  - CHOICE POINTS. A step of the main skillchain may be a node of the AIOS's tree whose children are the proven options
    for that step. `options` recalls them, `best` orders them by the grades `kb/` holds for each, `grade` writes a run's
    graded note against the option it ran, and `gap` writes down for the dev space what no option covered; nothing is
    built inside a run.
  - MAKE, ADOPT, LOAD, CHECK. `Aios.make` makes a new one; `make_gba` makes the case that owns its folder. `Aios.adopt`
    takes a folder as it stands and writes only its manifest, `aios.json`, and with `write=False` writes nothing.
    `Aios.load` opens either, a GBA by its `gba.json`. `Aios.check` runs every installed detector's check on what the
    folder holds and the manifest's own: every chain and choice point it names exists.

A skill is read through SkillTree's skill type, and a kind through the detectors SkillTree has installed; this module
names no particular system's patterns — a system that requires a design, a board or a map of its AIOSes plugs in a
detector of its own, and `check` runs it.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from array import array
from dataclasses import dataclass, field
from pathlib import Path

from ccmarket.onewriter import write_text_whole

from .record import read_manifest
from skilltree import Problem, Skill
from skilltree.detect import check_row, detect_found
from skilltree.position import is_map_dir

from chaincompiler import slugify, stands

from sccc.forge import SKIP, files_below, other_checkout    # the folders no walk of an AIOS enters: one rule, the compiler's

from . import detectors as _detectors
from .detectors import DEVDIRS

MANIFEST = "aios.json"
GBA_MANIFEST = "gba.json"
VERSION = 1
TREE_MANIFEST = "skilltree.json"
CHAIN_MANIFEST = "chain.json"
MANIFESTS = (CHAIN_MANIFEST, TREE_MANIFEST, GBA_MANIFEST, MANIFEST)
"""Every manifest an AIOS's readers read inside its folder: a skillchain's steps, a tree's kinds, a GBA's and an
AIOS's own — each in the measure's stamp, since an edit made in place to one changes no folder's time."""
GRADES = ("🏆", "✅", "⚠️", "❌")                         # best first; ❌ is demoted out of what a choice recalls
_RANK = {g: i for i, g in enumerate(GRADES)}
_STARTING = re.compile(r"starting skillchain[^`\n]*`([^`]+)`", re.I)
_DEVELOPMENT = re.compile(r"development skillchain[^`\n]*`([^`]+)`", re.I)


class Refused(ValueError):
    """A make, an adopt or a write the general AIOS will not do, with the reason; nothing was written."""


def _rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix() or "."
    except ValueError:
        return str(path.resolve())


OWN, OTHER, LEFT, NESTED = "own", "other", "left", "nested"
_ASKED = frozenset(("SKILL.md", ".git", *MANIFESTS, *DEVDIRS))        # every name a walk asks a folder for


def _listing(folder: str) -> tuple[list[str], frozenset]:
    """The folders in `folder`, sorted, and which of the names a walk asks for (`_ASKED`) it holds. A folder that cannot
    be listed is asked for each of those names, since a file in it may still be read by its path."""
    folders, held = [], []
    try:
        with os.scandir(folder) as entries:
            for e in entries:
                if e.name in _ASKED:
                    held.append(e.name)
                try:
                    if e.is_dir():
                        folders.append(e.name)
                except OSError:
                    pass
    except OSError:
        return [], frozenset(n for n in _ASKED if os.path.exists(os.path.join(folder, n)))
    return sorted(folders), frozenset(held)


def _walk(root: str | Path, nested: bool = False, leave_out: tuple = (), passed: tuple | None = None):
    """The one walk of an AIOS's folder, `root` first: `(folder, which, held)` for each folder it meets, in the order
    `os.walk` meets them, `held` the names of `_ASKED` that lie in it. `which` is

      - `OWN`: one of the AIOS's own folders;
      - `OTHER`: a folder a name the AIOS gives resolves against and its own skills do not: one inside it that carries a
        devdir, which is another AIOS, read on its own, and every folder below that one — save a folder inside a tree
        the AIOS holds (under a `skilltree.json` or `gba.json` of its own), whose nodes each carry `.claude` and are the
        tree's;
      - `LEFT`: a folder it does not enter: one no program's source lives in (`SKIP`), another checkout below it (its own
        `.git`), an AIOS made inside it (its own `aios.json` or `gba.json`), and a path the caller names in `leave_out`;
      - `NESTED`: the place in the order where what lies below an `OTHER` folder comes. It is entered there with `nested`;
        without it the walk goes on past it, `held` then the folders in it, and `_walk(folder, True, leave_out, held)`
        gives what it passed.

    Each folder is listed once, and nothing is kept of a listing but the names asked for."""
    root = os.fspath(root)
    if passed is None:
        folders, held = _listing(root)
        yield root, OWN, held
        ahead = [(root, folders, _holds(root, held, TREE_MANIFEST, GBA_MANIFEST), True, True)]
    else:
        ahead = [(root, passed, False, False, True)]
    while ahead:
        here, folders, tree, own, entered = ahead.pop()
        if not entered:
            yield here, NESTED, tuple(folders)
            continue
        below = []
        for name in folders:
            sub = os.path.join(here, name)
            if name in SKIP or sub in leave_out:
                yield sub, LEFT, frozenset()
                continue
            inside, held = _listing(sub)
            if (".git" in held and other_checkout(Path(sub))) or _holds(sub, held, MANIFEST, GBA_MANIFEST):
                yield sub, LEFT, held
                continue
            of_tree = tree or _holds(sub, held, TREE_MANIFEST)
            sub_own = own and (of_tree or not any(os.path.isdir(os.path.join(sub, d)) for d in DEVDIRS if d in held))
            yield sub, OWN if sub_own else OTHER, held
            if not inside or os.path.islink(sub):     # a link to a folder is read as the folder, and not entered
                continue
            below.append((sub, inside, of_tree, sub_own, nested or sub_own or not own))
        ahead += reversed(below)


def _holds(folder: str, held, *names: str) -> bool:
    """Whether one of `names` that a folder's listing gave is a file in it."""
    return any(n in held and os.path.isfile(os.path.join(folder, n)) for n in names)


def _folders(root: Path, names: bool = False):
    """Every folder of the AIOS at `root` (`_walk`'s `OWN`), `root` first. With `names`, the folders a name the AIOS
    gives resolves against — its starting and development skillchains: every `OTHER` folder as well."""
    for folder, which, _ in _walk(root, names):
        if which is OWN or (names and which is OTHER):
            yield Path(folder)


def _stamp(paths) -> array:
    """Each path's modification time, or -1 for a path that is gone."""
    out = array("q")
    for p in paths:
        try:
            out.append(os.stat(p).st_mtime_ns)
        except OSError:
            out.append(-1)
    return out


class _Part:
    """What one walk met, kept as little as its readers need: the skill folders in the walk's order, and the stamp — the
    modification time of every folder the walk met, entered or left out, of every `SKILL.md` in them and of every manifest
    the walk reads (`MANIFESTS`) — that tells whether a folder changed since (`current`): a skill, a folder, a manifest or
    a `.git` added or removed changes a folder's time, an edit a `SKILL.md`'s or a manifest's, an edit made in place
    leaving its folder's time as it was."""
    def __init__(self, walk):
        self.own: list[str] = []
        self.places: list = []                        # a skill folder `(folder, whether its own)`, or a `_Passed`
        self._met: list[str] = []
        for folder, which, held in walk:
            if which is NESTED:
                self.places.append(_Passed(folder, held))
                continue
            self._met.append(folder)
            if which is LEFT:
                continue
            if which is OWN:
                self.own.append(folder)
            if _holds(folder, held, "SKILL.md"):
                self.places.append((folder, which is OWN))
                self._met.append(os.path.join(folder, "SKILL.md"))
            self._met += [os.path.join(folder, m) for m in MANIFESTS if _holds(folder, held, m)]
        self._stamp = _stamp(self._met)

    def current(self) -> bool:
        return _stamp(self._met) == self._stamp


class _Passed:
    """A folder inside an AIOS that carries a devdir, its folders below not walked until a name is looked for there."""
    def __init__(self, folder: str, inside: tuple):
        self.folder, self.inside, self.part = folder, inside, None


class _Measure:
    """One walk of an AIOS's own folders, and each `SKILL.md` read at most once by the AIOS's own readers: what `skills`,
    `read_kinds` and `find_skill` read, so a viewer that adopts an AIOS and checks it walks its folder once. The detectors
    read a skill's kind through SkillTree, on their own. What lies below a folder inside it that carries a devdir is
    walked the first time a name is looked for and none of the folders before it carries the name, and kept with the rest;
    `current` tells whether anything walked so far changed since."""
    def __init__(self, root: Path, leave_out: tuple = ()):
        self._leave_out = tuple(os.path.join(root, p) for p in leave_out)
        self._part = _Part(_walk(root, False, self._leave_out))
        self._read: dict[str, Skill | None] = {}
        self._names: dict[str, str | None] = {}

    def current(self) -> bool:
        return all(part.current() for part in (self._part, *(p.part for p in self._part.places
                                                             if isinstance(p, _Passed) and p.part)))

    def own(self) -> list[Path]:
        return [Path(f) for f in self._part.own]

    def skills(self) -> list[Skill]:
        found = (self._skill(p[0]) for p in self._part.places if not isinstance(p, _Passed) and p[1])
        return [s for s in found if s is not None and not is_map_dir(s.folder)]                  # a node's map is no skill

    def _skill(self, folder: str) -> Skill | None:
        """The skill in a folder the walk met; None when its `SKILL.md` was removed since: it is no skill any more."""
        if folder not in self._read:
            try:
                self._read[folder] = Skill.read(Path(folder), errors="replace")
            except FileNotFoundError:
                self._read[folder] = None
        return self._read[folder]

    def _name(self, folder: str, own: bool) -> str | None:
        """The name in a skill's frontmatter; of a skill that is not the AIOS's own nothing else is kept."""
        if folder not in self._names:
            skill = self._skill(folder)
            self._names[folder] = skill.name if skill else None
            if not own:
                del self._read[folder]
        return self._names[folder]

    def _places(self):
        for place in self._part.places:
            if isinstance(place, _Passed):
                if place.part is None:
                    place.part = _Part(_walk(place.folder, True, self._leave_out, place.inside))
                yield from place.part.places
            else:
                yield place

    def find(self, name: str) -> Path | None:
        """The first folder, in the walk's order, whose skill carries `name` as its folder's name, that name after a
        coordinate prefix, or its frontmatter name — the folder's names are read before its file, which is read only
        when they do not match."""
        for folder, own in self._places():
            base = os.path.basename(folder)
            bare = base.split("-", 1)[1] if re.match(r"^\d+(\.\d+)*-", base) else base
            if name in (base, bare) or self._name(folder, own) == name:
                return Path(folder)
        return None


def _left_out(folders) -> tuple:
    """The folders a caller names, each spelled as a path below the AIOS's own; one that is not below it is refused."""
    out = tuple(os.path.normpath(os.fspath(f)) for f in folders)
    for f in out:
        if os.path.isabs(f) or f.split(os.sep)[0] in ("..", "."):
            raise Refused(f"{f} is no folder below the AIOS's own: name what no walk is to enter by its path in it")
    return out


def _within(path: Path, base: Path) -> bool:
    path, base = path.resolve(), base.resolve()
    return path == base or base in path.parents


NOT_LOOKED_IN = frozenset({".git", "node_modules", "__pycache__", ".venv"})
"""The folders in which nobody looks for what Claude Code takes from a folder, nor for what a call changed: the one list, told to whoever starts an agent
(`slot.seat`). Fewer than what holds no program's source (`SKIP`): a plugin may lie in what somebody built."""


def is_named(name: str, *known: str) -> bool:
    """Whether a file or a folder has one of these names, whatever its capitals: a disk that takes both for one, as a Mac's does, gives Claude Code either."""
    return name.lower() in known


class Folder:
    """An agent's folder, or any folder a session of one is started in or works in: where its parts lie, and every way it is
    listed. Every agent shape of this package is one (`Aios`, `GBA`, `HBA`, `COG`), and no module of the package finds what lies in
    such a folder by itself: two walks that differ by one folder are a thing one of them never sees."""

    def __init__(self, root: str | Path):
        self.root = Path(root)

    @property
    def claude_md(self) -> Path: return self.root / "CLAUDE.md"
    @property
    def devdir(self) -> Path: return self.root / ".claude"
    @property
    def skills_root(self) -> Path: return self.devdir / "skills"
    @property
    def rules_dir(self) -> Path: return self.devdir / "rules"
    @property
    def agents_dir(self) -> Path: return self.devdir / "agents"
    @property
    def settings(self) -> Path: return self.devdir / "settings.json"
    @property
    def local_settings(self) -> Path: return self.devdir / "settings.local.json"
    @property
    def servers(self) -> Path: return self.root / ".mcp.json"

    def entries(self) -> list[Path]:
        """What lies in the folder itself, sorted, hidden things and links among it."""
        return sorted(self.root.iterdir())

    def skill_folders(self) -> list[Path]:
        """The folders in its `.claude/skills`, sorted."""
        return [p for p in sorted(self.skills_root.glob("*")) if p.is_dir()]

    def seats(self) -> list[str]:
        """The names of the helpers defined in its `.claude/agents`, sorted."""
        return [p.stem for p in sorted(self.agents_dir.glob("*.md"))]

    def every_file(self):
        """`(folder, its files)` for the folder and every folder below it, whatever its name, linked folders followed, none twice."""
        seen = set()
        for at, folders, files in os.walk(self.root, followlinks=True):
            real = os.path.realpath(at)
            if real in seen:
                folders[:] = []
                continue
            seen.add(real)
            folders.sort()
            yield Path(at), sorted(files)

    def devdirs(self, skip=frozenset()):
        """`(folder, devdirs)` for the folder and every folder below it that holds something Claude Code takes from a folder:
        `devdirs` which of `.claude` and `.claude-plugin`, by whatever capitals they have. Another AIOS and another checkout are entered too, since Claude Code asks
        for no manifest, unlike the walk of what is the AIOS's own (`_walk`); no folder named in `skip` is, and none that a link leads to; a link
        that is itself a `.claude` is named like any other."""
        for at, folders, _ in os.walk(self.root):
            folders[:] = sorted(d for d in folders if d not in skip)
            held = {d for d in folders if is_named(d, ".claude", ".claude-plugin")}
            if held:
                yield Path(at), held

    def sums(self, skip=frozenset()) -> dict[str, str]:
        """The sum of every file in the folder and below it, by its path there; no folder named in `skip` is entered."""
        out = {}
        for at, folders, files in os.walk(self.root):
            folders[:] = [d for d in folders if d not in skip]
            for name in files:
                file = Path(at) / name
                try:
                    out[str(file.relative_to(self.root))] = hashlib.sha256(file.read_bytes()).hexdigest()
                except OSError:
                    pass
        return out

    def files_named(self, name: str) -> list[Path]:
        """Every file of that name in the folder and below it, sorted, a nested AIOS's among them, by the compiler's bounded read
        (`sccc.forge.files_below`)."""
        return files_below(self.root, name)


@dataclass
class Aios(Folder):
    """One AIOS: its folder and its manifest. `case` is `made`, `adopted` or `gba`."""
    root: Path
    manifest: dict
    case: str
    written: bool = True
    kinds: dict = field(default_factory=dict)
    _measured: "_Measure | None" = field(default=None, repr=False, compare=False)
    # choice points read from the starting skillchain's `chain.json` (neither given nor kept) follow that file: read
    # again with each new measure, so a check judges the steps it holds when it runs
    _follow_chain: bool = field(default=False, repr=False, compare=False)
    _chain_choices: "list[str] | None" = field(default=None, repr=False, compare=False)
    # the folders the caller asked not to have entered, each a path below the AIOS's own; never written into a manifest
    leave_out: tuple = field(default=(), repr=False, compare=False)

    def _measure(self) -> "_Measure":
        """The one walk of this AIOS's folder, made the first time any reader needs it and kept until `refresh`, or
        until `check` finds the folder changed since it was taken: `adopt`, `check`, `skills`, `read_kinds` and
        `find_skill` all read it, as `check` reads the kinds `adopt` found."""
        if self._measured is None:
            self._measured = _Measure(self.root, self.leave_out)
        return self._measured

    def refresh(self) -> None:
        """Measure the folder again at the next read, the kinds found with it: an `Aios` held while its folder changes
        answers `skills`, `read_kinds`, `find_skill` and the choice points it read from `chain.json` from the walk it
        took, until this or a `check`."""
        self._measured = None
        self.kinds = {}
        self._chain_choices = None

    # ── what the manifest names ───────────────────────────────────────────────
    @property
    def name(self) -> str:
        return self.manifest.get("name") or self.root.name

    @property
    def domain(self) -> str:
        return self.manifest.get("domain") or ""

    @property
    def main(self) -> str | None:
        return self.manifest.get("main")

    @property
    def dev(self) -> str | None:
        return self.manifest.get("dev")

    @property
    def choices(self) -> list[str]:
        """The choice points: as given or kept in the manifest, or, where `adopt` read them from the starting
        skillchain's `chain.json`, that file's choice steps as the walk the AIOS holds finds it — written back into the
        manifest the AIOS holds, so whatever reads `manifest["choices"]` reads the same list."""
        if self._follow_chain:
            if self._chain_choices is None:
                self._chain_choices = self._choice_steps()
                self.manifest["choices"] = list(self._chain_choices)
            return list(self._chain_choices)
        return list(self.manifest.get("choices") or [])

    @property
    def workspace(self) -> Path:
        return (self.root / (self.manifest.get("workspace") or ".")).resolve()

    @property
    def dev_space(self) -> Path | None:
        named = self.manifest.get("dev_space")
        if not named:
            return None
        p = Path(named)
        return (p if p.is_absolute() else self.root / p).resolve()

    @property
    def kb(self) -> Path:
        return self.root / (self.manifest.get("kb") or "kb")

    # ── make · adopt · load ───────────────────────────────────────────────────
    @classmethod
    def make(cls, folder: str | Path, *, name: str | None = None, domain: str = "", what_for: str = "",
             main: str | None = None, dev: str | None = None, choices: tuple[str, ...] | list[str] = (),
             workspace: str = "workspace", dev_space: str | None = None, record: bool = True) -> "Aios":
        """Make a new AIOS in `folder`: its `CLAUDE.md` (its role, and the lines naming its starting and development
        skillchains), its `.claude/rules`, `.claude/skills` and `.claude/agents`, its workspace and `kb/`, and its
        manifest. Refuses a folder that already holds anything — that one is adopted, never made over."""
        root = Path(folder).expanduser().resolve()
        held = stands(root)
        if held:
            raise Refused(f"{root} already holds files ({', '.join(held[:6])}): adopt it (`Aios.adopt`, `chaincompiler aios "
                          "adopt`), which writes only its manifest, or name another folder")
        name = name or root.name
        manifest = {"aios": VERSION, "case": "made", "name": name, "domain": domain, "main": main, "dev": dev,
                    "choices": list(choices), "workspace": workspace, "dev_space": dev_space, "kb": "kb"}
        lines = [f"# {name}", "", what_for or f"The AIOS {name}" + (f", for {domain}" if domain else "") + "."]
        lines += ["", f"Its starting skillchain: `{main}`." if main else "Its starting skillchain: none yet.",
                  f"Its development skillchain: `{dev}`." if dev else "Its development skillchain: none yet.",
                  "", f"What its work makes is saved in `{workspace}/`; its graded notes are in `kb/`."]
        wrote = ["CLAUDE.md", ".claude/rules", ".claude/skills", ".claude/agents", workspace, "kb", MANIFEST]
        root.mkdir(parents=True, exist_ok=True)
        (root / "CLAUDE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        for d in (".claude/rules", ".claude/skills", ".claude/agents", "kb"):
            (root / d).mkdir(parents=True, exist_ok=True)
        ws = root / workspace
        ws.mkdir(parents=True, exist_ok=True)
        if ws != root:
            (ws / "CLAUDE.md").write_text(f"# {workspace}\n\nWhat {name}'s work made, sorted by kind.\n",
                                          encoding="utf-8")
        manifest["wrote"] = wrote
        write_text_whole(root / MANIFEST, json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
        made = cls(root=root, manifest=manifest, case="made")
        if record:
            made._record()
        return made

    @classmethod
    def adopt(cls, folder: str | Path, *, name: str | None = None, domain: str = "", main: str | None = None,
              dev: str | None = None, choices: tuple[str, ...] | list[str] | None = None,
              workspace: str | None = None, dev_space: str | None = None, write: bool = True,
              record: bool = True, leave_out: tuple[str, ...] | list[str] = ()) -> "Aios":
        """Take an AIOS that already exists as it stands. Its skills are read through SkillTree's skill type and its
        kinds through the installed detectors; its starting and development skillchains are the ones its `CLAUDE.md`
        names on a line holding those words and the skill's name in backticks, unless given; its choice points are the
        choice steps of its starting skillchain's `chain.json`, unless given; its workspace is its `workspace/` when it
        has one. With `write`, only `aios.json` is written and the folder is recorded; without, nothing is written and
        nothing recorded — the AIOS is returned as adopt would record it. `leave_out` names folders below the AIOS's own
        (`devspace`) that no walk of it enters while this object is held; the manifest does not carry them. Refuses a folder that carries no devdir, and
        one a GBA owns (it is loaded, never adopted)."""
        root = Path(folder).expanduser().resolve()
        if not root.is_dir():
            raise Refused(f"{root} is not a folder")
        if (root / GBA_MANIFEST).is_file():
            raise Refused(f"{root} is a GBA, which owns its folder: open it with `Aios.load`")
        found = {kind: (row, d) for kind, (row, d) in detect_found(root).items()}
        if "aios" not in found and not (root / ".claude").is_dir():
            raise Refused(f"{root} carries no devdir (`.claude` and the rest): it is no AIOS to adopt")
        if (root / MANIFEST).is_file():
            kept = read_manifest(root / MANIFEST)
            if "aios" not in kept:
                raise Refused(f"{root / MANIFEST} is no manifest of ours, and the one adopting writes would take its place: "
                              "give that file another name first. Nothing was written")
        else:
            kept = {}
        page = Folder(root).claude_md
        claude = page.read_text(encoding="utf-8", errors="replace") if page.is_file() else ""
        m_main, m_dev = _STARTING.search(claude), _DEVELOPMENT.search(claude)
        manifest = {"aios": VERSION, "case": "adopted", "name": name or kept.get("name") or root.name,
                    "domain": domain or kept.get("domain", ""),
                    "main": main or kept.get("main") or (m_main.group(1).strip() if m_main else None),
                    "dev": dev or kept.get("dev") or (m_dev.group(1).strip() if m_dev else None),
                    "choices": None,
                    "workspace": workspace or kept.get("workspace") or ("workspace" if (root / "workspace").is_dir()
                                                                         else "."),
                    "dev_space": dev_space or kept.get("dev_space"),
                    "kb": kept.get("kb", "kb"), "wrote": [MANIFEST]}
        adopted = cls(root=root, manifest=manifest, case="adopted", written=write,
                      leave_out=_left_out(leave_out))
        adopted.kinds = adopted.read_kinds()
        # choice points given, or kept in `aios.json` as given, are the AIOS's own; ones read from `chain.json` are
        # written with `choices_from`, so a later adopt or load of the manifest follows that file too
        if choices is not None:
            manifest["choices"] = list(choices)
        elif kept.get("choices") is not None and kept.get("choices_from") != CHAIN_MANIFEST:
            manifest["choices"] = list(kept["choices"])
        else:
            adopted._follow_chain = True
            manifest["choices"] = adopted.choices
            manifest["choices_from"] = CHAIN_MANIFEST
        if write:
            write_text_whole(root / MANIFEST, json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
            if record:
                adopted._record()
        return adopted

    @classmethod
    def load(cls, folder: str | Path, *, leave_out: tuple[str, ...] | list[str] = ()) -> "Aios":
        """Open an AIOS by its manifest: `aios.json`, or a GBA's `gba.json` — the case whose two places are its one
        folder, whose starting skillchain is its loop and whose one choice point is its tree's root. `leave_out` as `adopt`
        takes it."""
        root = Path(folder).expanduser().resolve()
        if (root / MANIFEST).is_file():
            manifest = read_manifest(root / MANIFEST)
            loaded = cls(root=root, manifest=manifest, case=manifest.get("case", "adopted"),
                         leave_out=_left_out(leave_out))
            loaded._follow_chain = manifest.get("choices_from") == CHAIN_MANIFEST
            return loaded
        if (root / GBA_MANIFEST).is_file():
            gba = read_manifest(root / GBA_MANIFEST)
            domain = gba.get("domain") or gba.get("name") or root.name
            loop = slugify(f"{domain}-loop")
            manifest = {"aios": VERSION, "case": "gba", "name": root.name, "domain": domain, "main": loop,
                        "dev": loop, "choices": [gba.get("name") or slugify(domain)], "workspace": ".",
                        "dev_space": ".", "kb": "kb", "wrote": "the GBA's own tree (`gba.json`)"}
            profile = gba.get("_profile") or {}                          # the published unit it was made for, and its skills somebody can ask it for
            manifest.update({key: profile[key] for key in ("unit", "asked") if profile.get(key)})
            return cls(root=root, manifest=manifest, case="gba", leave_out=_left_out(leave_out))
        raise FileNotFoundError(f"{root} holds no AIOS manifest ({MANIFEST} or {GBA_MANIFEST}): make it "
                                f"(`Aios.make`) or adopt it (`Aios.adopt`)")

    def _record(self) -> None:
        from .record import record_aios
        try:
            record_aios(self.root, domain=self.domain, name=self.manifest.get("name"))
        except OSError:
            pass

    # ── what the folder holds ─────────────────────────────────────────────────
    def skills(self) -> list[Skill]:
        """Every skill in the AIOS's folder, read through SkillTree's skill type, as its walk found them (`_measure`)."""
        return self._measure().skills()

    def read_kinds(self) -> dict[str, list[dict]]:
        """Every row the installed detectors find in the folder, by kind: each the row and the folder it is in. The AIOS
        kind's row is the AIOS's own folder's alone: every other folder of its walk that carries a devdir is a node of a
        tree it holds, read with that tree and never an AIOS of its own (`DESIGN.md` §8)."""
        kinds: dict[str, list[dict]] = {}
        root = os.path.normpath(self.root)
        for folder in self._measure().own():
            for kind, (row, _) in detect_found(folder).items():
                if kind == "aios" and os.path.normpath(folder) != root:
                    continue
                kinds.setdefault(kind, []).append({"row": row, "folder": folder})
        return kinds

    def find_skill(self, name: str) -> Path | None:
        """The folder of the skill named `name` — by its frontmatter name, its folder's name, or its folder's name
        after a coordinate prefix — anywhere under the AIOS's folder, a folder carrying a devdir included, short of an
        AIOS made inside it (its own manifest), which is checked on its own (`_walk`'s `OTHER`); a skill found
        under a folder carrying a devdir counts among no `skills()` of the AIOS. Every name resolves against the one
        walk of the folder the AIOS keeps (`_measure`), a folder carrying a devdir entered only when no folder before it in
        the walk's order carries the name, each `SKILL.md` read at most once."""
        return self._measure().find(name)

    def _choice_steps(self) -> list[str]:
        folder = self.find_skill(self.main) if self.main else None
        if folder is None or not (folder / "chain.json").is_file():
            return []
        try:
            steps = json.loads((folder / "chain.json").read_text(encoding="utf-8")).get("steps", [])
        except (ValueError, AttributeError):
            return []
        return [s["choice"] for s in steps if isinstance(s, dict) and s.get("choice")]

    # ── the two places ────────────────────────────────────────────────────────
    def place(self, arm: str) -> Path:
        """Where an arm of the bandit works: `exploit` in the workspace, `explore` in the dev space."""
        if arm == "exploit":
            return self.workspace
        if arm == "explore":
            space = self.dev_space
            if space is None:
                raise Refused(f"{self.name} names no dev space: make a worktree of its repository and name it as "
                              f"`dev_space` in its {MANIFEST} — explore is never written in the folder in use")
            if self.case != "gba" and space == self.root.resolve():
                raise Refused(f"{self.name}'s dev space is its own folder: explore is written in a worktree of its "
                              f"repository, never in the folder in use (only a GBA is both places at once)")
            return space
        raise Refused(f"an arm is exploit or explore, not {arm!r}")

    def _path_in(self, arm: str, rel: str | Path) -> Path:
        base = self.place(arm)
        target = (base / rel).resolve()
        if not _within(target, base):
            raise Refused(f"{rel} is outside the {arm} place {base}")
        return target

    def exploit_path(self, rel: str | Path) -> Path:
        """A path for what a run of the main skillchain makes: inside the workspace, or refused."""
        return self._path_in("exploit", rel)

    def explore_path(self, rel: str | Path) -> Path:
        """A path for a change to the AIOS's own program: inside the dev space, or refused."""
        return self._path_in("explore", rel)

    # ── choice points ─────────────────────────────────────────────────────────
    def options(self, node: str) -> list[dict]:
        """The proven options of a choice point, each with its coordinate, found by the one rule the chain compiler
        resolves a choice step by (`sccc.choice_node`): a node of any tree in the folder, else a folder of that name
        holding skill folders — the grades kept in `kb/` never read as one. A choice point is a name the AIOS gives
        in its main skillchain, so it resolves through every folder carrying a devdir by the compiler's rule, which,
        unlike `find_skill`'s walk, leaves out no folder a manifest marks; like every walk of an AIOS it reads no folder
        in `SKIP`; what the AIOS holds as its own is `skills()`."""
        from sccc import choice_node
        hit = choice_node(node, self.root, exclude=(self.kb, *(self.root / p for p in self.leave_out)))
        return hit["options"] if hit else []

    def _note(self, node: str, option: str) -> Path:
        return self.kb / slugify(node) / f"{slugify(option)}.md"

    def grades(self, node: str) -> dict[str, str | None]:
        """Each option's latest grade, read from its own note in `kb/`; None for an option never run."""
        out = {}
        for opt in self.options(node):
            note = self._note(node, opt["name"])
            marks = [l.split(" ", 1)[0] for l in note.read_text(encoding="utf-8").splitlines()
                     if l.split(" ", 1)[0] in _RANK] if note.is_file() else []
            out[opt["name"]] = marks[-1] if marks else None
        return out

    def best(self, node: str) -> list[dict]:
        """The options of a choice point the agent recalls, best-graded first: 🏆, ✅, ⚠️, then those never run;
        an option graded ❌ last is left out."""
        grades = self.grades(node)
        rank = lambda o: _RANK.get(grades.get(o["name"]) or "", len(GRADES) - 1.5)
        return sorted((dict(o, grade=grades.get(o["name"])) for o in self.options(node)
                       if grades.get(o["name"]) != "❌"), key=rank)

    def grade(self, node: str, option: str, mark: str, note: str = "") -> Path:
        """Write a run's graded note against the option it ran — the grade a later choice reads. Refuses an option
        the choice point does not hold, and a mark that is no grade."""
        if mark not in _RANK:
            raise Refused(f"a grade is one of {' '.join(GRADES)}, not {mark!r}")
        if option not in {o["name"] for o in self.options(node)}:
            raise Refused(f"the choice point {node!r} holds no option {option!r}")
        path = self._note(node, option)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(f"{mark} {note}".rstrip() + "\n")
        return path

    def gap(self, node: str, what: str) -> Path:
        """Write down, for the dev space, what no option of a choice point covered. Nothing is built in the run; the
        development skillchain reads this file."""
        path = self.kb / "gaps.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(f"- [{node}] {what.strip()}\n")
        return path

    # ── the check ─────────────────────────────────────────────────────────────
    def check(self) -> dict:
        """Run every installed detector's check on every row it finds in the folder, each skill's own problems
        (SkillTree's gate: a `name` and a `description`), and the manifest's checks — every chain and choice point it
        names exists, and a dev space that is not the folder in use; a GBA is also checked as `gba check` checks it.
        The folder is checked as it is when the check runs: a walk taken before it changed is taken again. Returns the
        findings, each a SkillTree `Problem` naming the folder it is about, and `ok`: no finding is an error."""
        findings: list[tuple[str, Problem]] = []
        if self._measured is not None and not self._measured.current():
            self.refresh()                  # the folder changed since it was measured: check it as it is now
        kinds = self.kinds or self.read_kinds()
        # the detectors read the folders this AIOS's walk already holds as its own, instead of walking it again
        token = _detectors.WALKED.set({os.path.normpath(self.root): self._measure().own()})
        try:
            for kind, rows in kinds.items():
                for r in rows:
                    for p in check_row(kind, r["row"], r["folder"]):
                        findings.append((_rel(r["folder"], self.root), p))
        finally:
            _detectors.WALKED.reset(token)
        for skill in self.skills():
            for why in skill.problems():
                findings.append((_rel(Path(skill.folder), self.root),
                                 Problem(kind="skill-frontmatter", detail=why, file="SKILL.md",
                                         why="Claude Code lists a skill by its name and description",
                                         fix="write the field in its frontmatter", detector="chainaios.aios")))
        here = "."
        own = lambda kind, detail, fix, level="error": findings.append(
            (here, Problem(kind=kind, detail=detail, level=level, file=MANIFEST if self.case != "gba" else None,
                           why="the general AIOS runs its starting skillchain in its workspace and changes its "
                               "program in its dev space", fix=fix, detector="chainaios.aios")))
        for role, named in (("starting", self.main), ("development", self.dev)):
            if not named:
                own(f"no-{role}-skillchain", f"it names no {role} skillchain",
                    f"write a line in its CLAUDE.md holding the words `{role} skillchain` and the skill's name in "
                    f"backticks, then adopt it again", level="warning")
            elif self.find_skill(named) is None and not (self.case == "gba"):
                own(f"missing-{role}-skillchain", f"its {role} skillchain `{named}` is no skill in its folder",
                    f"make the skill `{named}`, or name the one that is")
        for node in self.choices:
            if not self.options(node):
                own("missing-choice-point", f"its choice point `{node}` is no node holding options",
                    f"place the proven options for that step under a node named `{node}`")
        if not self.workspace.is_dir():
            own("no-workspace", f"its workspace `{self.manifest.get('workspace')}` is not a folder",
                f"make the folder `{self.manifest.get('workspace')}`")
        if self.case != "gba":
            space = self.dev_space
            if space is None:
                own("no-dev-space", "it names no dev space",
                    f"make a worktree of its repository and name it as `dev_space` in its {MANIFEST}",
                    level="warning")
            elif space == self.root.resolve():
                own("dev-space-is-in-use", "its dev space is the folder in use",
                    "name a worktree of its repository as its dev space")
        else:
            from .gba import check_gba
            r = check_gba(self.root)
            for key in ("missing_sources", "violations", "unlisted_skills", "unparsed_frontmatter", "edited_bodies"):
                for item in r[key]:
                    own(f"gba-{key.replace('_', '-')}", str(item), "rebuild it through its own doors "
                        "(`chaincompiler gba construct`), never by hand")
            if not r["tree_matches_manifest"]:
                own("gba-tree-not-manifest", "its materialized tree is not its manifest's",
                    "rebuild it through `_apply_tree`")
        return {"root": str(self.root), "case": self.case, "ok": not any(p.level == "error" for _, p in findings),
                "findings": [{"at": at, "kind": p.kind, "level": p.level, "detail": p.detail, "file": p.file,
                              "why": p.why, "fix": p.fix, "detector": p.detector} for at, p in findings]}
