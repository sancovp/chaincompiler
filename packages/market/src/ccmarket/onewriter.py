"""A JSON file several programs write at once: held by one writer from its read to its end, and written whole.

The reports queue and a registry are each read, added to and written back, and so is chainaios's record of made agents,
which takes both functions from here. Without a lock, two programs that read at the same moment each write back a file
that lacks the other's row; written in place, a file can be read half-written.

    with one_writer(path):          # from the read to the end of the write
        data = json.loads(path.read_text())
        ...
        write_whole(path, data)
"""
from __future__ import annotations

from contextlib import contextmanager
import errno
import json
import os
from pathlib import Path
import shutil
import time
from typing import Any
import uuid

try:
    import fcntl                     # POSIX only
except ImportError:                  # where there is none a write still lands whole; two at once may lose a row
    fcntl = None

WAIT = 60.0          # seconds a write waits for its turn: each holds the file for moments, so longer is another program's lock
NO_LOCKS = (errno.ENOLCK, errno.ENOTSUP, errno.EOPNOTSUPP, errno.EINVAL)


@contextmanager
def one_writer(path: Path):
    """The file held by one writer, by a lock on its folder, so no lock file is left beside it — a registry lies in a
    repository, and an agent's in its own folder. A file behind a link is held where it lies. A name that is no file on
    disk (`/dev/null`) is not held, nor is one on a disk that has no locks. One whose turn does not come within `WAIT`
    seconds is refused with a `TimeoutError`, nothing written: entered twice for one folder by one program, or a folder
    another program keeps locked."""
    path = Path(os.path.realpath(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    if fcntl is None or (path.exists() and not path.is_file()):
        yield
        return
    folder = os.open(path.parent, os.O_RDONLY)
    try:
        until = time.monotonic() + WAIT
        while True:
            try:
                fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() > until:
                    raise TimeoutError(f"{path} was not written: another program has held {path.parent} locked for "
                                       f"{WAIT:.0f} seconds") from None
                time.sleep(0.01)
            except OSError as e:
                if e.errno not in NO_LOCKS:
                    raise
                break
        yield
    finally:
        os.close(folder)


def write_whole(path: Path, value: Any) -> None:
    """Write `value` as JSON, whole or not at all (`write_text_whole`)."""
    write_text_whole(path, json.dumps(value, indent=2) + "\n")


def write_text_whole(path: str | Path, text: str) -> None:
    """Write `text` so that a reader finds the file as it was or as it is now, never a part of it, also where the writer is broken
    off — save where there is no putting a new file in its place: a name that is no file on disk, a folder that takes none."""
    path = Path(os.path.realpath(path))
    if path.exists() and (not path.is_file() or not os.access(path.parent, os.W_OK)):
        path.write_text(text, encoding="utf-8")
        return
    new = path.with_name(f".{path.name}.{uuid.uuid4().hex}")
    try:
        new.write_text(text, encoding="utf-8")
        if path.exists():
            shutil.copymode(path, new)
        os.replace(new, path)
    finally:
        new.unlink(missing_ok=True)
