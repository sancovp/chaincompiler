"""Dense Q4 on a real corpus: does the glyph lift retrieval in embedding space?

The corpus is Amazon Fine Food Reviews (public, CC0; the copy `jhan21/amazon-food-reviews-dataset` on Hugging
Face, one parquet file). A document is one review, its title and text, the first 400 characters. Its annotation is
its own star rating — five stars positive, one or two negative — so the annotator is the gold label and the lift
measured is the mechanism's ceiling with a perfect annotator. A query is one review of a product (the probe) with a
facet asked for; the relevant documents are the other reviews of that product whose rating matches the facet. Each
product gives a positive and a negative probe, each asked with both facets (`matched` when the probe's own rating is
the facet, `crossed` when it is the other one): four queries, or two where the collection's repeated reviews, once
dropped, leave a product no review of one kind.

It needs a clone of the repository, `pip install pyarrow`, and the embedding sidecar up
(`serve/docker-compose.yml`) with `GLYPHSTEER_EMBED_URL` naming it.

Run:  python experiments/dense_retrieval_lift.py <the parquet file> [--per 30] [--min 20] [--out results/…json]
"""
from __future__ import annotations

import argparse
import collections
import json
import random

import numpy as np

from glyphsteer import SENTIMENT, dense
from glyphsteer.eval import retrieval_lift_dense

POS = SENTIMENT.by_name("positive").glyph
NEG = SENTIMENT.by_name("negative").glyph
WORD = {POS: " positive review", NEG: " negative review"}
CHARS = 400


def embed(texts: list[str], batch: int = 64) -> np.ndarray:
    return np.vstack([dense.embed(texts[i:i + batch]) for i in range(0, len(texts), batch)])


def load(path: str, per: int, least: int, seed: int) -> list[tuple[str, str, str]]:
    import pyarrow.parquet as pq
    rows = pq.read_table(path, columns=["ProductId", "Score", "Summary", "Text"]).to_pylist()
    by: dict = collections.defaultdict(lambda: {POS: [], NEG: []})
    for r in rows:
        stars = int(r["Score"])
        if stars == 5:
            by[r["ProductId"]][POS].append(r)
        elif stars <= 2:
            by[r["ProductId"]][NEG].append(r)
    rng, seen, docs = random.Random(seed), set(), []
    for pid in sorted(by):
        if len(by[pid][POS]) < least or len(by[pid][NEG]) < least:
            continue
        for sent in (POS, NEG):
            texts = []
            for r in sorted(by[pid][sent], key=lambda r: r["Text"] or ""):
                text = ((r["Summary"] or "") + ". " + (r["Text"] or ""))[:CHARS]
                if text not in seen:        # the collection repeats a review across a product's variants
                    seen.add(text)
                    texts.append(text)
            rng.shuffle(texts)
            docs += [(pid, sent, t) for t in texts[:per]]
    return docs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet")
    ap.add_argument("--per", type=int, default=30)
    ap.add_argument("--min", type=int, default=20, dest="least")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="experiments/results/dense_retrieval_lift.json")
    a = ap.parse_args()
    docs = load(a.parquet, a.per, a.least, a.seed)
    pid = np.array([d[0] for d in docs])
    sent = np.array([d[1] for d in docs])
    texts = [d[2] for d in docs]
    plain = embed(texts)
    annotated = embed([f"{t} {s}" for _, s, t in docs])
    anchors = dict(zip((POS, NEG), dense.measure_anchors([POS, NEG])))
    rng, asked = random.Random(a.seed + 1), []
    for p in sorted(set(pid)):
        for probe_sent in (POS, NEG):
            mine = np.flatnonzero((pid == p) & (sent == probe_sent))
            if len(mine):
                probe = int(rng.choice(list(mine)))
                asked += [(probe, facet) for facet in (POS, NEG)]
    q_word = embed([texts[p] + WORD[f] for p, f in asked])
    q_glyph = embed([f"{texts[p]} {f}" for p, f in asked])
    queries = []
    for i, (probe, facet) in enumerate(asked):
        right = sent == facet
        relevant = right & (pid == pid[probe])
        relevant[probe] = False
        queries.append({"plain": plain[probe], "word": q_word[i], "glyph": q_glyph[i], "facet": facet,
                        "relevant": relevant, "right": right, "exclude": probe,
                        "group": "matched" if sent[probe] == facet else "crossed"})
    report = {"corpus": "Amazon Fine Food Reviews (public, CC0), the copy jhan21/amazon-food-reviews-dataset",
              "model": dense.active_model(), "products": len(set(pid)), "documents": len(docs),
              "queries": len(queries),
              "selection": f"every product with at least {a.least} five-star and {a.least} one-or-two-star reviews; "
                           f"up to {a.per} distinct reviews of each kind per product, seed {a.seed}; title and text, "
                           f"first {CHARS} characters",
              "annotation": "the review's own star rating gives its glyph, so the annotator is the gold label",
              **retrieval_lift_dense(plain, annotated, anchors, queries, weights=(1, 2, 4, 8))}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
        f.write("\n")
    for name, groups in report["arms"].items():
        print(f"{name:14}", {g: round(v["mrr"], 3) for g, v in groups.items()})


if __name__ == "__main__":
    main()
