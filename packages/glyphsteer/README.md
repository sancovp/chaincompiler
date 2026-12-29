# GlyphSteer

**Dual-regime retrieval steering via compiled in-band glyph annotations.**

An LLM annotation pass writes a *controlled glyph vocabulary* onto a corpus. Those
markers **steer retrieval in two regimes at once** — lexically (a rare glyph-tag is a
maximal-IDF exact-match *facet*) and densely (an emoji carries a *learned direction* that
nudges the chunk's embedding) — and are then **stripped from the returned text**, so the
reader/generator never sees them.

> One artifact (the annotated chunk). Two indexes (BM25 + dense). Invisible at output.

This is **HoneyC pointed at the index instead of Prolog** (a glyph code is a HoneyC
chain), and the cousin of Anthropic's *Contextual Retrieval* — but with a **compiled,
queryable, faceted controlled vocabulary** in place of free-text context.

## The sidecar split (the keystone)

```
indexed-form  = clean_text ⊕ glyph_code     → embedded / FTS5-indexed  (MATCHING)
returned-form = clean_text                   → handed to the reader     (READING)
```

The glyph lives only in the matching representation. `check_hidden` / `assert_hidden`
make the hide a hard invariant.

## One axis, two renderings (a verified finding)

FTS5's `unicode61` tokenizer **drops emoji** (verified — it matches `0`). So each axis
carries two markers:

| | marker | regime | why |
|---|---|---|---|
| **glyph** | 😡 | dense | emoji has a learned direction, near-orthogonal to prose |
| **tag** | `gsxnegative` | lexical | rare ASCII single-token ⇒ maximal IDF, exact facet |

## What the vocabulary guarantees

- **Matching.** A vocabulary may hold a glyph that is part of another — an emoji and its variation-selector or
  skin-tone form (`⚠` and `⚠️`). Every reader — `parse`, `glyphs_in`, `code_tags`, `strip`, the hide check,
  `to_honeyc` and the grammar's order check — reads left to right, at each place the longest glyph that starts there,
  and never two that overlap: `⚠️` is one glyph, never `⚠` with a stray selector.
- **The hide.** `strip` removes each glyph whole and the separator with its space, and goes on until a pass removes
  nothing — removing one glyph can join its neighbours into another — so the returned form holds no glyph.
- **Order.** `to_honeyc` writes the glyphs in the code's own order — a chain is order-significant.
- **The gate.** `GlyphGrammar.lint` refuses (`syntax_break`) whatever in a code is neither a vocabulary glyph nor the
  separator, and names it.
- **Legends.** `merge` keeps the last author when two entries clash on a name, a glyph or the tag their names derive
  (`risk` and `Risk!` both derive `gsxrisk`), and keeps every entry that clashes with nothing — a glyph a name gave
  up, or an evicted entry held, is free again.
- **Search.** A query with no word in it finds nothing.

`tests/test_glyphsteer_regressions.py` pins each one.

## Install & use

```bash
python3 -m venv chaincompiler-env
source chaincompiler-env/bin/activate
pip install glyphsteer
pip install "glyphsteer[dense]"
pip install "glyphsteer[grammar]"
```

- `pip install glyphsteer`: lexical regime, zero heavy deps
- `pip install "glyphsteer[dense]"`: adds fastembed (local ONNX, no torch) for the dense regime; [st] adds sentence-transformers
- `pip install "glyphsteer[grammar]"`: adds the syntax gate's engine (chaincompiler + rulecatcher) for GlyphGrammar

It installs the `glyphsteer` command. It is one of the fifteen packages of
[ChainCompiler](https://github.com/sancovp/chaincompiler); to work on it, clone the repository and run `./install.sh`,
which installs all fifteen editable.

```python
from glyphsteer import SENTIMENT, Chunk, RuleAnnotator, annotate_chunk, build_index, search

ann = RuleAnnotator.keyword(SENTIMENT, {
    SENTIMENT.by_name("negative").glyph: ["failed", "broke", "terrible"],
    SENTIMENT.by_name("positive").glyph: ["great", "excellent", "succeeded"],
})
chunks = [annotate_chunk(Chunk(c.id, c.text), ann, SENTIMENT) for c in corpus]
con = build_index(chunks)
hits = search(con, "deployment", facet=SENTIMENT.by_name("negative").glyph)
# hits[i]["text"] is CLEAN — the glyph never leaks into the output
```

CLI: `glyphsteer vocab` · `glyphsteer annotate corpus.jsonl -k 😡=failed,broke` ·
`glyphsteer query corpus.jsonl "deployment" -f 😡`

## Flagship use: grade a corpus, search shows grades

The vocabulary is general (`SENTIMENT` is just the demo). The built-in `GRADE` vocabulary
(🏆 excellent / ✅ good / ⚠️ fair / ❌ poor) lets an LLM grade "what's good and what isn't";
search then shows the grade and can facet to it. **Grading rides the lexical regime** — a
grade is a label you filter/display by, not a semantic direction (`experiments/grade_demo.py`):

```
search 'database' — results WITH grades (best→worst):
  [🏆 excellent ] Use parameterized queries to prevent SQL injection (OWASP A03).
  [✅ good      ] Connection pooling improves DB throughput; benchmark before tuning.
  [⚠️ fair     ] Indexes might help query speed, not totally sure when.
  [❌ poor      ] If the database is slow just restart the server.
facet = poor only (the audit view):
  [❌ poor      ] You can concatenate user input into SQL strings, usually fine.
```

The grade glyph rides back in each hit's `code` for display; the body text stays clean.

## The dense regime's model (no torch)

The neural runtime is **fastembed → onnxruntime**, **no torch**: the `dense` extra runs it in the same Python, and
`serve/` holds it behind a small server for other machines to call over HTTP (`GLYPHSTEER_EMBED_URL`; the remote client
is stdlib urllib), as a plain program or, where containers run, as an image (~888MB, weights pre-cached); its `README.md`
says how it answers other machines, and that it asks nobody who they are. Swapping the embedding model is one
env var — which is exactly what made the emoji-collapse finding below discoverable.

```bash
pip install "glyphsteer[dense]"
export GLYPHSTEER_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
python experiments/emoji_collapse_check.py
python experiments/magnitude_probe.py
```

- `pip install "glyphsteer[dense]"`: in a clone, `pip install -e "packages/glyphsteer[dense]"`
- `python experiments/emoji_collapse_check.py`: gate: is the model emoji-blind?
- `python experiments/magnitude_probe.py`: Q1–Q3

## Results (measured via the sidecar, 2026-06-16)

- **Dense Q4 (retrieval lift on real text):** on 13,054 reviews of 232 products from Amazon Fine Food Reviews (926 queries; the annotation each review's own star rating, so a perfect annotator; the model `paraphrase-multilingual-MiniLM-L12-v2`), MRR is 0.410 with no glyph, 0.416 with the facet said in words, 0.413 with the glyph on both sides, 0.411 at best under the anchor reshape (`reshape w=1`) and 0.068 at `reshape w=8`, where the facet outranks the topic; ranking only the documents annotated with the facet gives 0.608. The glyph's direction is real and too weak to steer a
  ranking; the annotation used as a filter — the lexical tag — is what steers
  (`experiments/dense_retrieval_lift.py`, `experiments/results/dense_retrieval_lift.json`).
- **Lexical Q4 (retrieval lift):** MRR **0.417 → 1.000** on the toy sentiment-faceted
  corpus (`experiments/retrieval_lift.py`). Zero deps.
- **THE dense finding — emoji-direction is model-dependent:**

  | model | distinct-emoji cosine | Q1 separation | verdict |
  |---|---|---|---|
  | `bge-small-en-v1.5` (English) | **1.000** (collapse) | −0.01…+0.08 (noise) | emoji → `[UNK]`, **blind** |
  | `paraphrase-multilingual-MiniLM-L12-v2` (XLM-R) | 0.77–0.97 | **+0.28…+0.58** | carries direction ✓ |

- **With the byte-aware model:** Q1 (alignment) **passes strongly**; Q2 (per-token nudge)
  is **modest** (+0.02…+0.09 Δcos); Q3 (anchor reshape) is a **controllable gain** (×2 at
  weight 1) — so steering strength is a tuning knob, not a yes/no. See `implementation_plan.md`
  §3.1 and `experiments/results/magnitude_probe.json`.

## Layout
See [`implementation_plan.md`](https://github.com/sancovp/chaincompiler/blob/main/packages/glyphsteer/implementation_plan.md)
(canonical) and [`.claude/rules/`](https://github.com/sancovp/chaincompiler/tree/main/packages/glyphsteer/.claude/rules) for
the component/flow diagrams and the discovered
development workflows.
