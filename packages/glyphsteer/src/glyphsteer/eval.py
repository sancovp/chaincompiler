"""The evaluation harness — produces the numbers the claim lives or dies on.

Q1 alignment   : cos(glyph, aligned_word) ≫ cos(glyph, unrelated_word)?
Q2 magnitude   : injecting a glyph into a neutral chunk moves its vector by Δcos toward
                 the axis — big enough to reorder, or a toy?
Q3 projection  : does the steer.py anchor reshape amplify Q2?
Q4 retrieval   : on labeled data, does annotate→steer beat the no-annotation baseline
                 (MRR / recall@k), lexically and densely?

The dense part (Q1–Q3) needs a dense backend — the sidecar, or the `dense` or `st` extra
(`dense.py`); the lexical arm of Q4 runs with zero deps, and its dense arm takes vectors already made.
"""
from __future__ import annotations

import numpy as np

from .encode import Chunk, annotate_chunk
from .index import build_index, search
from .steer import cosine, sim_eff
from .vocab import Vocabulary


# ---- retrieval metrics -------------------------------------------------------
def mrr(ranked_ids: list, relevant: set) -> float:
    for i, rid in enumerate(ranked_ids, 1):
        if rid in relevant:
            return 1.0 / i
    return 0.0


def recall_at_k(ranked_ids: list, relevant: set, k: int) -> float:
    if not relevant:
        return 0.0
    hit = len(set(ranked_ids[:k]) & relevant)
    return hit / len(relevant)


# ---- Q1/Q2/Q3 : the dense probe ---------------------------------------------
def magnitude_probe(vocab: Vocabulary, *, aligned: dict[str, str],
                    unrelated: dict[str, str], neutral: str,
                    model: str | None = None) -> dict:
    """Answer Q1–Q3 for each glyph.

    `aligned`/`unrelated`: {glyph: word}. `neutral`: a sentence to inject into.
    Returns a per-glyph report with cos-alignment, the Δcos injection nudge, and the
    projected (steered) nudge.
    """
    from . import dense  # lazy — needs the extra
    # report the model ACTUALLY serving embeddings (the remote sidecar may differ from
    # any local default), so the results JSON never carries a stale/wrong model label.
    model = dense.active_model() if model is None else model
    rows = []
    nvec = dense.embed([neutral], model=model)[0]
    for a in vocab.axes:
        g = a.glyph
        gvec = dense.measure_anchor(g, model=model)
        aw = aligned.get(g)
        uw = unrelated.get(g)
        cos_aligned = cos_unrelated = None
        if aw:
            cos_aligned = float(cosine(dense.embed([aw], model=model)[0],
                                       gvec[None, :])[0])
        if uw:
            cos_unrelated = float(cosine(dense.embed([uw], model=model)[0],
                                         gvec[None, :])[0])
        injected = dense.embed([f"{neutral} {g}"], model=model)[0]
        # Q2: how much did injecting g move the chunk toward g's own direction?
        delta_cos = float(cosine(gvec, injected[None, :])[0]
                          - cosine(gvec, nvec[None, :])[0])
        # Q3: the steered (projected) view of the same nudge
        steered = float(sim_eff(gvec, injected[None, :], gvec[None, :], [1.0])[0]
                        - sim_eff(gvec, nvec[None, :], gvec[None, :], [1.0])[0])
        rows.append({"glyph": g, "axis": a.name,
                     "cos_aligned": cos_aligned, "cos_unrelated": cos_unrelated,
                     "Q1_separation": (None if cos_aligned is None or cos_unrelated is None
                                       else cos_aligned - cos_unrelated),
                     "Q2_delta_cos": delta_cos, "Q3_steered_delta": steered})
    return {"model": model, "neutral": neutral, "glyphs": rows}


# ---- Q4 : retrieval lift -----------------------------------------------------
def retrieval_lift_lexical(corpus: list[Chunk], queries: list[dict],
                           annotator, vocab: Vocabulary, *, k: int = 5) -> dict:
    """Lexical Q4: MRR/recall with vs without the glyph sidecar.

    `queries`: [{"text": str, "facet": glyph|None, "relevant": set[id]}].
    Baseline indexes clean text; steered indexes annotated chunks and faceting on.
    """
    base_chunks = [Chunk(c.id, c.text) for c in corpus]
    ann_chunks = [annotate_chunk(c, annotator, vocab) for c in corpus]
    base_con = build_index(base_chunks, vocab)
    ann_con = build_index(ann_chunks, vocab)

    def run(con, use_facet):
        mrrs, recs = [], []
        for q in queries:
            facet = q.get("facet") if use_facet else None
            hits = search(con, q["text"], facet=facet, vocab=vocab, limit=k)
            ids = [h["id"] for h in hits]
            mrrs.append(mrr(ids, q["relevant"]))
            recs.append(recall_at_k(ids, q["relevant"], k))
        return {"mrr": float(np.mean(mrrs)), f"recall@{k}": float(np.mean(recs))}

    return {"baseline": run(base_con, False), "steered": run(ann_con, True), "k": k}


def retrieval_lift_dense(plain: np.ndarray, annotated: np.ndarray, anchors: dict, queries: list[dict], *,
                         weights: tuple = (1, 2, 4), k: int = 10) -> dict:
    """Dense Q4: what the glyph does to ranking in embedding space, arm by arm, on vectors already made.

    `plain` and `annotated` are the (n, dim) matrices of the documents embedded clean and with their glyph
    appended. `anchors` maps a glyph to its vector. Each query is a dict: `plain` (the query embedded clean),
    `word` (with the facet said in words, or None), `glyph` (with the facet's glyph appended), `facet` (the glyph
    asked for), `relevant` (a bool mask over the documents), `right` (a bool mask of the documents annotated with
    the facet), `exclude` (a document index left out of the ranking, or None) and `group` (a name the report
    splits by, `all` added).

    The arms: `baseline` (clean query, clean documents) · `word` (the facet in words, clean documents) ·
    `glyph` (the glyph on both sides) · `reshape w=<w>` (the glyph on both sides, ranked by `steer.sim_eff` with
    the facet's anchor at weight w) · `filter` (the documents annotated with the facet, ranked by clean cosine —
    what the lexical regime's facet does). Each reports MRR, precision@k and the share of the top k annotated
    with the facet; for `filter` that share is 1 wherever k such documents exist, since it ranks no other, so the
    report names it as fixed by the arm's own making (`by_construction`) and only the arm's MRR and precision measure.
    """
    D, Dg = np.atleast_2d(plain), np.atleast_2d(annotated)
    names = ["baseline", "word", "glyph"] + [f"reshape w={w}" for w in weights] + ["filter"]
    got: dict = {n: {} for n in names}

    def score(name: str, group: str, scores: np.ndarray, q: dict) -> None:
        scores = np.asarray(scores, dtype=float).copy()
        if q.get("exclude") is not None:
            scores[q["exclude"]] = -np.inf
        order = np.argsort(-scores)
        if q.get("exclude") is not None:
            order = order[order != q["exclude"]]
        rel, right = np.asarray(q["relevant"], dtype=bool), np.asarray(q["right"], dtype=bool)
        hits = np.flatnonzero(rel[order])
        row = (1.0 / (hits[0] + 1) if len(hits) else 0.0, float(rel[order[:k]].mean()),
               float(right[order[:k]].mean()))
        for g in (group, "all"):
            got[name].setdefault(g, []).append(row)

    for q in queries:
        g = q.get("group", "all")
        a = np.asarray(anchors[q["facet"]])[None, :]
        score("baseline", g, cosine(q["plain"], D), q)
        if q.get("word") is not None:
            score("word", g, cosine(q["word"], D), q)
        score("glyph", g, cosine(q["glyph"], Dg), q)
        for w in weights:
            score(f"reshape w={w}", g, sim_eff(q["glyph"], Dg, a, [w]), q)
        score("filter", g, np.where(np.asarray(q["right"], dtype=bool), cosine(q["plain"], D), -np.inf), q)
    return {"k": k, "by_construction": {"filter": [f"facet_share@{k}"]}, "arms": {
        n: {g: {"n": len(rows), "mrr": float(np.mean([r[0] for r in rows])),
                f"precision@{k}": float(np.mean([r[1] for r in rows])),
                f"facet_share@{k}": float(np.mean([r[2] for r in rows]))}
            for g, rows in groups.items()}
        for n, groups in got.items() if groups}}
