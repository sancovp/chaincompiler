# GRADE-LADDER — correspondence grading as a glyphsteer vocabulary

Every correspondence claim (`X ↔ Y`, "X is Y", "X maps to Y") carries a grade.
The glyph is the **dense** marker (steers an embedding); the tag is the **lexical**
facet (rare, max-IDF). Both are **stripped from the returned text** — they steer
retrieval/display, the reader never sees them. **Never round up.**

Bands: **G0–G3 proven** · **G4–G7 mapped-under-R (state R + the promoting check)** · **G8–G9 salience only (inspiration, never evidence)**.

| Grade | glyph | tag | meaning |
|---|---|---|---|
| **G0** | 🟰 | `gsxg0` | Identity — literally the same object |
| **G1** | 🔗 | `gsxg1` | Isomorphism — same up to renaming (+ inverse) |
| **G2** | 🟢 | `gsxg2` | Equivalence — same behavior/category |
| **G3** | 🔄 | `gsxg3` | Automorphism — same object, internal transform |
| **G4** | 🧩 | `gsxg4` | Homomorphism — some operations preserved |
| **G5** | 🔀 | `gsxg5` | Functor/interp — system-to-system translation |
| **G6** | 🟡 | `gsxg6` | Simulation — one system models another |
| **G7** | 🟠 | `gsxg7` | Rule-mediated — under R, this maps to that |
| **G8** | 🔴 | `gsxg8` | Aesthetic — looks structurally similar (salience) |
| **G9** | 🌫️ | `gsxg9` | Vibe — associative cloud, nothing guaranteed |

Usage (glyphsteer): annotate a chain corpus so search can facet by grade and
display the badge, body stays clean.

**Run its Python** in the installed plugin with `python3 "<this skill's folder>/../../run.py" --with glyphsteer python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with glyphsteer python3`.

```python
from glyphsteer import Axis, Chunk, Vocabulary, build_index, search
GRADES = Vocabulary([Axis('g2', '🟢', 'Equivalence', 'gsxg2'), Axis('g8', '🔴', 'Aesthetic', 'gsxg8')])   # the rows you use
claims = [Chunk('c1', 'a correspondence that keeps the behavior', code='🟢'),      # each claim with its grade glyph
          Chunk('c2', 'a correspondence that only looks alike', code='🔴')]
con = build_index(claims, GRADES)
hits = search(con, 'correspondence', facet='🔴', vocab=GRADES)   # audit: show only salience-grade claims
assert [hit['id'] for hit in hits] == ['c2']
```
