"""found.py — search over an agent's tree, or any tree, for whoever asks in ordinary words (DESIGN.md §8). SkillTree ranks; what is
added here is that a name written together, `FindTheDeadWood`, is found by its single words too. `gba search` and the navigator's `si_search`
both ask here."""
from __future__ import annotations

from pathlib import Path
import re

from skilltree import build_index, search


def parts(word: str) -> list[str]:
    """The single words of one that is written together: at each capital after a small letter, before the last of capitals in a row that a small
    letter follows, and between letters and digits."""
    cut = [0]
    for n in range(1, len(word)):
        was, now, then = word[n - 1], word[n], word[n + 1:n + 2]
        if (was.islower() and now.isupper()) or (was.isupper() and now.isupper() and then.islower()) or (was.isdigit() != now.isdigit()):
            cut.append(n)
    return [word[a:b] for a, b in zip(cut, [*cut[1:], None])]


def _apart(text: str) -> str:
    """The single words of every name in a text that is written together; nothing where none is."""
    return " ".join(" ".join(p) for p in map(parts, re.findall(r"[^\W_]+", text)) if len(p) > 1)


def find(root: str | Path, query: str, *, scope_coord: str | None = None, limit: int = 5, newest_only: bool = False) -> list[dict]:
    """The skills of the tree at `root` that hold a word of the query, the best first (BM25), in the branch `scope_coord` or everywhere. SkillTree
    is given the query's words alone, in small letters, and a query with no word finds nothing.

    Two questions are asked: the words as they are written, and then the same over the names taken apart as well. Every hit of the first
    is given, in its order; one that only the second finds stands among them where that one ranks it. `limit` holds for each of the two."""
    words = re.findall(r"\w+", query)
    if not words:
        return []
    con = build_index(root, db_path=":memory:")
    how = {"scope_coord": scope_coord, "limit": limit, "newest_only": newest_only}
    written = search(con, " ".join(words).lower(), **how)
    together = [(row, apart) for row, *text in con.execute("SELECT rowid, name, description, body FROM skills").fetchall() if (apart := _apart(" ".join(text)))]
    con.executemany("UPDATE skills SET body = body || ? WHERE rowid = ?", [(f"\n{apart}", row) for row, apart in together])
    both = search(con, " ".join([*words, _apart(query)]).lower(), **how)
    con.close()
    known, ahead, out = {hit["path"] for hit in written}, iter(written), []
    for hit in both:                                          # the places are the second's; the hits both have come in the first's order
        out.append(next(ahead) if hit["path"] in known else hit)
    return [*out, *ahead]


__all__ = ["find", "parts"]
