"""chaincompiler.skillpack — the skill-packager of the base.

The text of a skill is rendered by APE (`prompt_engineering.skillpack`: `slugify`, `skill_markdown`, which writes every
frontmatter value so YAML reads it back unchanged); the file is written through SkillTree's skill type, the one type
every package here reads and writes a `SKILL.md` through (DESIGN.md §10). `from chaincompiler import write_skill,
slugify, skill_markdown` is the door every chain compiler, the agent tier and the self-interpreter use.
"""
from __future__ import annotations

from pathlib import Path
import re
import tempfile
from typing import Callable, Mapping

from prompt_engineering.skillpack import slugify, skill_markdown as _rendered
from skilltree import Skill, SkillTree, materialize

from .standing import WROTE, after_writing, changed, keep_beside, leave, left, refuse_changed, refuse_others


# What Claude Code acts on by itself as a skill's page loads, before a model reads a word and without asking where the command is
# allowed: it runs a command in backquotes after `!`, and a fence opened with `!`; it hands over the file named after `@`. The first and
# the last only at the start of a line or after white space, and each inside a fence of code too.
_ACTS = re.compile(r"(?P<run>(?:^|(?<=[\s\ufeff]))!`|```!)|(?P<file>(?:^|(?<=[\s\ufeff]))@(?=\S))", re.M)


def acts(text: str) -> list[tuple[int, str]]:
    """What in a text Claude Code would act on by itself in a skill's page: the number of each line, and what it would do."""
    does = {"run": "Claude Code would run a command there as the page loads, before anybody reads it, inside a code fence too. Write no "
                   "backquote after the `!`, and none in threes before it",
            "file": "an `@` begins a line or stands after a space. Claude Code takes what follows for a file's name, whoever is meant, and "
                    "hands that file over as the page loads, inside a code fence too. Write it without the `@`, or with a mark before it, "
                    "`(@name)`"}
    lines = text.split("\n")
    return [(n, f"{line.strip()[:120]!r}: {does[found.lastgroup]}")
            for n, line in enumerate(lines, 1) for found in [_ACTS.search(line)] if found]


def refuse_acts(text: str) -> None:
    """Refuse a page that holds what Claude Code would act on by itself: the words in it may be anybody's. The description is asked by
    itself: on the page a quote may stand before its first word, and in a tree a coordinate and a space do."""
    found = [f"the description, {why}" for _, why in acts(Skill.parse(text).description or "")]
    found += [f"line {n} of the page, {why}" for n, why in acts(text)] if not found else []
    if found:
        raise ValueError("nothing was written:\n  " + "\n  ".join(found[:6]))


def skill_markdown(name: str, description: str, body: str, *, extra: dict[str, str] | None = None) -> str:
    """A skill's page as text, its frontmatter written so that YAML reads every value back. Refused where Claude Code would act on
    a word of it by itself (`refuse_acts`)."""
    text = _rendered(name, description, body, extra=extra)
    refuse_acts(text)
    return text


def refuse_page(folder: str | Path, extra: dict[str, str] | None = None) -> None:
    """Refuse to write a skill's page over one this did not make. A page made here has its sum beside it, or says so in its
    frontmatter: its `kind` is the one about to be written, or, where a writer marks its pages otherwise, it holds the same key."""
    def mine(file: Path) -> bool:
        if "SKILL.md" in left(file.parent / WROTE).get("files", {}) and "kind" not in (extra or {}):
            return True
        held = Skill.read(file.parent, errors="replace")
        return any(held.get(key) == value if key == "kind" else key in held.keys() for key, value in list((extra or {}).items())[:1])
    refuse_others([Path(folder) / "SKILL.md"], mine, instead="Give the skill another name, or name another folder")


def _without(text: str) -> str:
    """A page's text with its description left out: what a person may change of it and keep."""
    skill = Skill.parse(text)
    skill.description = ""
    return skill.text()


def place_page(folder: str | Path, text: str, also: Callable[[str], dict[str, str]] = lambda description: {}) -> Path:
    """Write a page of ours, and the files that go with it (`also`, by name, from the page's description), into `folder`, over what
    this wrote there before and nothing else. A description a person changed on the page is taken in, and stays at every making
    after. Any other change by hand is refused before anything is written, and so is a page an earlier version made, which left no
    sum, where it differs from the new one in more than its description: nobody can tell whether a person changed it."""
    refuse_acts(text)
    folder, new = Path(folder), Skill.parse(text)
    page, ledger = folder / "SKILL.md", folder / WROTE
    said = None
    if page.is_file():
        stood, before = page.read_text(encoding="utf-8", errors="replace"), left(ledger)
        theirs = [name for name in changed(ledger, folder) if name != "SKILL.md"]
        if not before:
            if _without(stood) != _without(text):
                raise FileExistsError(f"{page} was made by an earlier version, which left no sign by which to tell whether you changed "
                                      f"it, so nothing was written. Move it away if you changed nothing or want your words beside "
                                      f"the new page, or give the new one another name")
            said = Skill.parse(stood).description if stood != text else None
        elif "SKILL.md" in changed(ledger, folder):
            if _without(stood) == before.get("without_description"):
                said = Skill.parse(stood).description
            else:
                theirs.insert(0, "SKILL.md")
        else:
            said = before.get("description_by_hand")
        if theirs:
            raise FileExistsError(f"{', '.join(str(folder / name) for name in theirs)} changed since it was made here, so nothing was "
                                  f"written over it. A page is made from its chain: put your words into the chain or its moves, or "
                                  f"into the page's `description`, which stays. To make it anew, move this one away first")
    if said is not None:
        new.description = said
    new.write(folder)
    more = also(new.description)
    for name, held in more.items():
        (folder / name).write_text(held, encoding="utf-8")
    leave(ledger, folder, ["SKILL.md", *more], without_description=_without(new.text()),
          **({"description_by_hand": said} if said is not None else {}))
    return page


def write_skill(name: str, description: str, body: str, *, out_dir: str | Path, extra: dict[str, str] | None = None,
                coordinate: bool = False, over: bool = False, as_given: bool = False,
                also: Callable[[str], dict[str, str]] = lambda description: {}) -> Path:
    """Write `<out_dir>/<slug>/SKILL.md` — or `<out_dir>/.claude/skills/<slug>/SKILL.md` with `coordinate`, the layout
    SkillTree addresses — from the text APE renders, through SkillTree's skill type; return its path. A page that stands there and was not made
    here is refused (`refuse_page`), and so is one changed by hand but in its description (`place_page`); `over` writes over it
    all the same, what was changed kept beside (`keep_beside`). A name is written as a slug, so `tea_notes` becomes `tea-notes`; with
    `as_given` the page and its folder keep the name to the letter, and one that is no skill's name is refused: small letters, digits,
    `-` and `_`, a letter or a digit first."""
    if as_given and not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
        raise ValueError(f"{name!r} is no name a skill can have: small letters, digits, `-` and `_`, a letter or a digit first. Nothing was written")
    parent = Path(out_dir) / ".claude" / "skills" if coordinate else Path(out_dir)
    folder = parent / (name if as_given else slugify(name))
    text = skill_markdown(name, description, body, extra=extra)
    if as_given and slugify(name) != name:
        page = Skill.parse(text)
        page.name = name
        text = page.text()
    if over:
        theirs = changed(folder / WROTE, folder) if left(folder / WROTE) else ["SKILL.md"] if (folder / "SKILL.md").is_file() else []
        keep_beside(folder / name for name in theirs)
        for held in (folder / "SKILL.md", folder / WROTE):
            held.unlink(missing_ok=True)
    refuse_page(folder, extra)
    return place_page(folder, text, also)


MANIFEST = "skilltree.json"


def _held_to_its_manifest(folder: Path, **how) -> tuple[list[str], list[str]]:
    """What of a tree that stands is not as it was left, and what is known to be ours without a sum: its pages, one the
    next tree no longer holds among them, since SkillTree takes that one away, and its manifest. A tree of an earlier version left no
    sums: its pages are held to what its own manifest materializes to, and where one differs, either of the two may be the one
    somebody changed, so both are named."""
    if left(folder / WROTE):
        return changed(folder / WROTE, folder), []
    if not (folder / MANIFEST).is_file():
        return [], []
    with tempfile.TemporaryDirectory() as aside:
        fresh = Path(aside) / folder.name
        try:
            materialize(SkillTree.load(folder / MANIFEST), fresh, **how)
        except (OSError, ValueError):                         # it no longer reads, or a source of it is gone: nobody can tell
            return [MANIFEST], []
        stood = {name: (folder / name).read_bytes() == page.read_bytes() for page in sorted(fresh.rglob("SKILL.md"))
                 if (folder / (name := page.relative_to(fresh).as_posix())).is_file()}
    differ = [name for name, same in stood.items() if not same]
    return [MANIFEST, *differ] if differ else [], [name for name, same in stood.items() if same]


def place_tree(tree, folder: str | Path, texts: Mapping[str, str] | None = None, **how) -> None:
    """Materialize a tree of skills into `folder`, in place, and write the `texts` that go with it, by their names there: over what
    this wrote before and nothing else, asked for before the first write (`refuse_changed`). `how` goes to SkillTree's own call."""
    folder, texts = Path(folder), dict(texts or {})
    with tempfile.TemporaryDirectory() as aside:
        fresh = Path(aside) / folder.name
        materialize(tree, fresh, **how)
        pages = {p.relative_to(fresh).as_posix(): p.read_bytes().decode("utf-8") for p in sorted(fresh.rglob("SKILL.md"))}
    theirs, ours = _held_to_its_manifest(folder, **how)
    refuse_changed(folder, {name: text for name, text in {**pages, **texts}.items() if name not in ours}, also=theirs)
    materialize(tree, folder, in_place=True, **how)
    for name, text in texts.items():
        (folder / name).write_text(text, encoding="utf-8")
    after_writing(folder, [*pages, *texts, MANIFEST])


__all__ = ["acts", "place_page", "refuse_acts", "place_tree", "refuse_page", "slugify", "skill_markdown", "write_skill"]
