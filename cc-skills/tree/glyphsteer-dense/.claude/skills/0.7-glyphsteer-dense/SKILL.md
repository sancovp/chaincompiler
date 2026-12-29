---
name: 0.7-glyphsteer-dense
description: "[0.7] Use when running GlyphSteer's DENSE regime \u2014 embedding-based emoji steering through a local ONNX model, or an embedding server elsewhere. Covers running the model, the MANDATORY emoji-collapse gate (many models map all emoji to one token), the magnitude probe, and the anchor metric-reshape (steer.sim_eff). Triggers on \"glyphsteer dense\", \"embedding steering\", \"emoji direction\", \"glyphsteer sidecar\", \"magnitude probe\", \"anchor reshape\", \"is the dense nudge big enough\"."
---

# GlyphSteer — the dense regime

The dense half steers retrieval by the emoji's **learned direction** in embedding space.
The neural runtime is `fastembed → onnxruntime`, **no torch**: it runs in this same Python, or behind a server
another machine holds, called over HTTP. The steer/probe math is pure numpy either way. No container is needed.

**Run its Python** in the installed plugin with `python3 "${CLAUDE_PLUGIN_ROOT}/run.py" --with glyphsteer python3` — write the block to a file in your project and give it that file's path — in a clone of the public repository where `./install.sh` ran, with the clone's `python3`, and in a copy of this skill outside both, with `uv run --no-project --with glyphsteer python3`.

> The probes below are in a clone of the public repository: run every `packages/...` command from the clone's root
> (`.../chaincompiler`).

## 1. Choose the model

Byte-aware multilingual model — REQUIRED (see the collapse gate below); its weights are fetched once, at first use:

```bash
export GLYPHSTEER_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

`dense.embed(texts)` runs the model here with the `dense` extra (`fastembed`), or `st` (local sentence-transformers).
Where a server holds the model, set `GLYPHSTEER_EMBED_URL` to its address and `embed` calls it instead (stdlib urllib,
no extra). `packages/glyphsteer/serve/` is that server: its `README.md` says how it runs as a plain program, and on a
machine that runs containers as an image. Never start a container on a machine whose owner has not said it runs them.

## 2. THE GATE — check emoji-collapse FIRST (non-negotiable)

Many English tokenizers (BERT/WordPiece, e.g. `bge-small-en-v1.5`) map **every** emoji to the
same token (`[UNK]`) → all emoji embed identically → dense steering is **impossible**. Always
run the gate before trusting any dense number:

Mean off-diagonal cosine ≈ 1.000 ⇒ COLLAPSED (reject the model) well below 1.0 (e.g. 0.77–0.97) ⇒ DISTINCT (proceed):

```bash
python3 packages/glyphsteer/experiments/emoji_collapse_check.py
```

Verified: `bge-small-en-v1.5` → 1.000 (blind). `paraphrase-multilingual-MiniLM-L12-v2` →
distinct, with clean alignment. Fix a collapse with another `GLYPHSTEER_MODEL`.

## 3. Magnitude probe (Q1–Q3)

```bash
python3 packages/glyphsteer/experiments/magnitude_probe.py
```
- **Q1 (alignment):** `cos(glyph, aligned_word) − cos(glyph, unrelated)` — should be clearly
  positive (the emoji means what you think). Measured +0.28…+0.58 with the multilingual model.
- **Q2 (per-token nudge):** injecting one emoji shifts a neutral chunk's vector by Δcos
  ~−0.03…+0.09 — real but modest, and a single token can wash out or slightly *invert* under
  mean-pooling (e.g. ❓ measured −0.034). This is why Q2 is a tuning concern, not a guarantee.
- **Q3 (anchor reshape):** a controllable gain (×2 at weight 1).

## 4. Steer — the anchor metric reshape (pure numpy, host-side)

`sim_eff` (lives in `glyphsteer.steer`, re-exported at top level — `from glyphsteer import
sim_eff`) bends the similarity metric toward chosen anchors at query time:
`sim_eff(q,d) = cos(q,d) + Σ_k w_k·⟨q,â_k⟩·⟨d,â_k⟩`, with â_k from `dense.measure_anchor`.

```python
from glyphsteer import dense, sim_eff
anchor = dense.measure_anchor("😡")     # the glyph's learned direction
q = dense.embed(["the deploy broke"])[0]
docs = dense.embed(["it crashed badly", "it shipped fine"])
scored = sim_eff(q, docs, anchors=anchor[None, :], weights=[1.5])   # weight = the steering knob
```
weight 0 = plain cosine; raising it makes that axis dominate (too high → ignores the query).

## Honest status
Dense is **viable and measured** but its per-token strength is a *tuning knob*, not a free
lunch; end-to-end dense retrieval lift on a real (non-toy) corpus is the open item. Lexical
faceting (the core **glyphsteer** skill) is the regime that's a clean win today.

## Verify (run this)
```bash
export GLYPHSTEER_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
python3 packages/glyphsteer/experiments/emoji_collapse_check.py
python3 packages/glyphsteer/experiments/magnitude_probe.py
```

- `python3 packages/glyphsteer/experiments/emoji_collapse_check.py`: gate
- `python3 packages/glyphsteer/experiments/magnitude_probe.py`: Q1–Q3
Architecture/flows: `packages/glyphsteer/.claude/rules/{10,20}-architecture-*.md` (DW-6/DW-7).

_(leaf — this is an actual skill.)_
