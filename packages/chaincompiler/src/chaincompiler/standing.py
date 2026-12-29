"""chaincompiler.standing — does anything stand here that is not mine? (DESIGN.md §4)

Whatever writes into a folder it is given asks this before its first write, and refuses with a `FileExistsError` that names what
stands there and says what to do instead. It asks after everything and keeps no list of what a person might have, so a kind of file
nobody thought of is safe as well. What a program made itself it knows by a mark it left, and writes again.

A file is a writer's own only as long as it is still what it wrote. So whoever writes leaves the sum of each file (`leave`) in
`.chaincompiler-wrote.json` beside them, and asks by it before it writes again (`changed`): what a person changed since is named and
never written over without a word.

A program of any layer asks by these calls, for one page or a folder of many. `not_as_left` decides nothing and gives the paths;
`before_writing` refuses by it, before the first write; `take_away` removes what the writer left there; `after_writing` leaves the
sums, after the last:

    before_writing(folder, files, by="my-program")
    take_away(folder, by="my-program")                # only to make it anew: what it wrote last time, file by file
    ...                                               # write
    after_writing(folder, files, by="my-program")

A FOLDER IS NEVER TAKEN AWAY BY A PROGRAM, only the files it wrote, one by one, each still as it left it, and a folder once it is
empty. So what the question passes by stays where it is all the same: a repository somebody made there (`.git`), an empty folder,
`.DS_Store`, the writer's own record (`.<by>-wrote.json`), and what a pattern of `pass_over` names. What cannot be read is an error.
"""
from __future__ import annotations

from fnmatch import fnmatch
import hashlib
import itertools
import json
import os
from pathlib import Path
from typing import Callable, Iterable, Mapping

NOTHING = frozenset({".git", ".DS_Store"})
"""What a folder may hold and still be free: what git and macOS lay down by themselves."""


WROTE = ".chaincompiler-wrote.json"
"""Where a writer leaves the sums of what it wrote: a file of this name beside it, or one a caller names."""


def sum_of(held: str | bytes) -> str:
    return hashlib.sha256(held.encode("utf-8") if isinstance(held, str) else held).hexdigest()[:16]


def left(ledger: str | Path) -> dict:
    """What a ledger holds; nothing where there is none, or one that does not read."""
    try:
        held = json.loads(Path(ledger).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return held if isinstance(held, dict) and isinstance(held.get("files"), dict) else {}


def leave(ledger: str | Path, base: str | Path, files: Iterable[str], **more) -> None:
    """Leave the sums of `files`, paths from `base`, as they stand there now, and `more` beside them."""
    sums = {name: sum_of((Path(base) / name).read_bytes()) for name in sorted(files) if (Path(base) / name).is_file()}
    Path(ledger).write_text(json.dumps({"files": sums, **more}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def changed(ledger: str | Path, base: str | Path) -> list[str]:
    """The files a ledger holds that stand there and are no longer what was written."""
    return [name for name, told in left(ledger).get("files", {}).items()
            if (Path(base) / name).is_file() and sum_of((Path(base) / name).read_bytes()) != told]


def stands(folder: str | Path) -> list[str]:
    """The names of what a folder holds, `NOTHING` left out: empty when it is free or not there. A file, or a link that leads
    nowhere, standing in the folder's place is named itself."""
    folder = Path(folder)
    if not os.path.lexists(folder):
        return []
    if not folder.is_dir():
        return [folder.name]
    return sorted(entry.name for entry in folder.iterdir() if entry.name not in NOTHING)


def _said(names: list[str]) -> str:
    return ", ".join(names[:6]) + (f" and {len(names) - 6} more" if len(names) > 6 else "")


def refuse_taken(folder: str | Path, instead: str = "Name another folder") -> None:
    """Refuse a folder that is to be made anew and holds anything."""
    held = stands(folder)
    if held:
        raise FileExistsError(f"{folder} holds {_said(held)} already, and nothing was written. {instead}")


def refuse_others(files: Iterable[str | Path], mine: Callable[[Path], bool] = lambda file: False, *, instead: str) -> None:
    """Refuse to write the files of which one stands there and is not `mine`, each such file named."""
    others = [str(file) for file in map(Path, files) if os.path.lexists(file) and not (file.is_file() and mine(file))]
    if others:
        raise FileExistsError(f"{_said(others)} {'stands' if len(others) == 1 else 'stand'} there already and "
                              f"{'was' if len(others) == 1 else 'were'} not made by this, so nothing was written. {instead}")


def _record(folder: Path, by: str) -> Path:
    if not by or any(ch in by for ch in "/\\") or by.startswith("."):
        raise ValueError(f"a writer is called by a plain name, not {by!r}")
    return folder / f".{by}-wrote.json"


def _files(folder: Path, pass_over: Iterable[str], by: str) -> list[str]:
    """Every file and link below a folder, by its path from there, in order. None of it are `NOTHING` at its top, the record `by` left
    there (another writer's is a file like any other, and goes with what it was left for), and whatever a pattern of `pass_over` names, a folder with all it holds. Raises `OSError` for a folder it cannot read."""
    def fails(error: OSError) -> None:
        raise error
    over, found = tuple(pass_over), []
    for at, folders, names in os.walk(folder, onerror=fails):
        top = Path(at) == folder
        def counts(name: str) -> bool:
            return not (top and name in NOTHING or name == ".DS_Store" or any(fnmatch(name, pattern) for pattern in over))
        folders[:] = [f for f in folders if counts(f)]
        links = [f for f in folders if os.path.islink(os.path.join(at, f))]
        found += [Path(os.path.relpath(os.path.join(at, n), folder)).as_posix() for n in [*names, *links]
                  if counts(n) and not (top and n == _record(folder, by).name)]
    return sorted(found)


def wrote(folder: str | Path, *, by: str) -> list[str]:
    """The paths the writer `by` left in a folder last time, by which it knows what it may take away."""
    return sorted(left(_record(Path(folder), by)).get("files", {}))


def not_as_left(folder: str | Path, files: Iterable[str] | None = None, *, by: str, pass_over: Iterable[str] = ()) -> list[str]:
    """What stands in `folder` and is not as the writer `by` left it: a file it did not write, and one changed since. `files` are
    the paths asked for, those about to be written or taken away; without them it is every file there, for a writer
    whose folder it is alone. `pass_over` are patterns of names that count for nothing (`build`, `*.egg-info`, `__pycache__`). A folder that is
    not there gives nothing, and a file in its place gives its own name. Decides nothing and changes nothing."""
    folder = Path(folder)
    if os.path.lexists(folder) and not folder.is_dir():
        return [folder.name]
    told = left(_record(folder, by)).get("files", {})
    asked = (_files(folder, pass_over, by) if folder.is_dir() else []) if files is None else [Path(f).as_posix() for f in files]
    return [f for f in asked if os.path.lexists(folder / f)
            and (f not in told or not (folder / f).is_file() or sum_of((folder / f).read_bytes()) != told[f])]


def before_writing(folder: str | Path, files: Iterable[str] | None = None, *, by: str, pass_over: Iterable[str] = (),
                   instead: str = "Name another folder") -> None:
    """Is this free, or as I left it? Asked before the first write: raises `FileExistsError` where `not_as_left` gives anything,
    with the first of it named and `instead`, what to do."""
    others = not_as_left(folder, files, by=by, pass_over=pass_over)
    if others:
        told = set(wrote(folder, by=by)) if Path(folder).is_dir() else set()
        strange, edited = [f for f in others if f not in told], [f for f in others if f in told]
        said = [f"{_said(strange)} there {'was' if len(strange) == 1 else 'were'} not made by this"] if strange else []
        said += [f"{_said(edited)} changed since it was made" if len(edited) == 1 else f"{_said(edited)} changed since they were made"] if edited else []
        raise FileExistsError(f"{folder}: {', and '.join(said)}, so nothing was written. {instead}")


def take_away(folder: str | Path, files: Iterable[str] | None = None, *, by: str) -> list[str]:
    """Remove what the writer `by` left in a folder, or those of `files` it left there: each file by itself, and only while it is
    still as it was left; then each folder that is empty after. Everything else stays. Returns the paths removed."""
    folder = Path(folder)
    told, gone = left(_record(folder, by)).get("files", {}), []
    for name in (sorted(told) if files is None else [Path(f).as_posix() for f in files]):
        file = folder / name
        if name in told and ".." not in Path(name).parts and file.is_file() and sum_of(file.read_bytes()) == told[name]:
            file.unlink()
            gone.append(name)
    if not any(os.path.lexists(folder / name) for name in told):
        _record(folder, by).unlink(missing_ok=True)                            # nothing of it is left to tell of
    for at in sorted({p for name in gone for p in Path(name).parents if p != Path(".")}, key=lambda p: -len(p.parts)):
        if (folder / at).is_dir() and not (folder / at).is_symlink() and not any((folder / at).iterdir()):
            (folder / at).rmdir()
    return gone


def refuse_changed(folder: str | Path, texts: Mapping[str, str], *, by: str = "chaincompiler", also: Iterable[str] = ()) -> None:
    """Refuse to write files whose texts are known where one of them was changed since `by` wrote it, or stands there with another
    text and no sum to tell whose it is. One that already holds the very text is as good as written. `also` are files known to be
    somebody's words, or about to be taken away, named with them."""
    folder = Path(folder)
    theirs = [f for f in dict.fromkeys(also) if f not in texts] + [f for f in not_as_left(folder, texts, by=by)
              if not (folder / f).is_file() or (folder / f).read_bytes() != texts[f].encode("utf-8")]
    if theirs:
        raise FileExistsError(f"{_said([str(folder / f) for f in theirs])} changed since it was made here, or left no sign by which to "
                              f"tell, so nothing was written over it. To make it anew, move it away first, with your words in it")


def place_texts(folder: str | Path, texts: Mapping[str, str], *, by: str = "chaincompiler") -> None:
    """Write files whose texts are known, by their names in `folder`, over what `by` wrote there before and nothing else, asked for
    before the first write (`refuse_changed`)."""
    folder = Path(folder)
    refuse_changed(folder, texts, by=by)
    for name, text in texts.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")
    after_writing(folder, texts, by=by)


def keep_beside(files: Iterable[str | Path]) -> list[Path]:
    """Copy each file beside itself, as `<its name>.mine`, `.mine-2` and so on, a name nothing has yet: the way on for whoever wants
    a file written anew that they changed. Returns the copies."""
    copies = []
    for file in map(Path, files):
        copy = next(c for n in itertools.count(1) if not os.path.lexists(c := file.with_name(f"{file.name}.mine{'' if n == 1 else f'-{n}'}")))
        copy.write_bytes(file.read_bytes())
        copies.append(copy)
    return copies


def after_writing(folder: str | Path, files: Iterable[str] | None = None, *, by: str = "chaincompiler", pass_over: Iterable[str] = ()) -> None:
    """This is what I wrote. Called after the last write: leaves the sum of each of `files`, or of every file that stands in the
    folder, in `.<by>-wrote.json` there, in place of what `by` left before. Called on a folder an older version made, which left
    nothing, it takes those files for the writer's own: only whoever has looked at them does that. Name the `files` wherever you know them:
    without them, one somebody laid there while you wrote counts as yours."""
    folder = Path(folder)
    leave(_record(folder, by), folder, _files(folder, pass_over, by) if files is None else [Path(f).as_posix() for f in files])


__all__ = ["NOTHING", "WROTE", "after_writing", "before_writing", "not_as_left", "keep_beside", "place_texts", "refuse_changed", "take_away", "wrote", "changed", "leave", "left", "refuse_others", "refuse_taken", "stands", "sum_of"]
