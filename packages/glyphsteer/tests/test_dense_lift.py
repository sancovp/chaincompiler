"""The dense arm of Q4 on vectors made by hand: each arm ranks as its definition says."""
import numpy as np

from glyphsteer.eval import retrieval_lift_dense


def _case():
    # two topics (axes 0 and 1), one sentiment axis (2): four documents
    plain = np.array([[1, 0, 0.0], [1, 0, 0.0], [0, 1, 0.0], [0, 1, 0.0]])
    annotated = plain + np.array([[0, 0, 0.3], [0, 0, -0.3], [0, 0, 0.3], [0, 0, -0.3]])
    anchors = {"+": np.array([0, 0, 1.0]), "-": np.array([0, 0, -1.0])}
    right = np.array([False, True, False, True])            # the documents annotated "-"
    relevant = np.array([False, True, False, False])        # topic 0, annotated "-"
    q = {"plain": np.array([1, 0.2, 0.0]), "word": np.array([1, 0.2, 0.0]), "glyph": np.array([1, 0.2, -0.3]),
         "facet": "-", "relevant": relevant, "right": right, "exclude": None, "group": "g"}
    return plain, annotated, anchors, [q]


def test_the_filter_arm_ranks_only_documents_annotated_with_the_facet():
    plain, annotated, anchors, queries = _case()
    rep = retrieval_lift_dense(plain, annotated, anchors, queries, weights=(2,), k=2)
    assert rep["arms"]["filter"]["g"]["mrr"] == 1.0
    assert rep["arms"]["filter"]["g"]["facet_share@2"] == 1.0
    assert rep["by_construction"] == {"filter": ["facet_share@2"]}       # it ranks no other document, so that is no finding


def test_the_glyph_on_both_sides_puts_the_relevant_document_first():
    plain, annotated, anchors, queries = _case()
    rep = retrieval_lift_dense(plain, annotated, anchors, queries, weights=(2,), k=2)
    assert rep["arms"]["glyph"]["g"]["mrr"] == 1.0
    assert set(rep["arms"]) == {"baseline", "word", "glyph", "reshape w=2", "filter"}
    assert rep["arms"]["baseline"]["all"]["n"] == 1


def test_a_heavy_reshape_ranks_by_the_facet_before_the_topic():
    plain, annotated, anchors, queries = _case()
    rep = retrieval_lift_dense(plain, annotated, anchors, queries, weights=(50,), k=2)
    assert rep["arms"]["reshape w=50"]["g"]["facet_share@2"] == 1.0


def test_an_excluded_document_is_never_ranked():
    plain, annotated, anchors, queries = _case()
    queries[0]["exclude"] = 1
    rep = retrieval_lift_dense(plain, annotated, anchors, queries, weights=(), k=2)
    assert rep["arms"]["filter"]["g"]["mrr"] == 0.0


def test_precision_counts_the_relevant_documents_in_the_top_k():
    plain, annotated, anchors, queries = _case()
    rep = retrieval_lift_dense(plain, annotated, anchors, queries, weights=(), k=2)
    # the filter arm ranks the two documents annotated "-": one of the two is relevant
    assert rep["arms"]["filter"]["g"]["precision@2"] == 0.5
    # with no glyph the two documents of the query's topic lead, whatever their annotation: half carry the facet
    assert rep["arms"]["baseline"]["g"]["facet_share@2"] == 0.5


def test_a_document_without_the_facet_never_enters_the_filter_arms_top_k():
    plain, annotated, anchors, queries = _case()
    rep = retrieval_lift_dense(plain, annotated, anchors, queries, weights=(), k=2)
    assert rep["arms"]["filter"]["g"]["facet_share@2"] == 1.0
    queries[0]["right"] = np.array([False, True, False, False])     # one document carries the facet, k is two
    rep = retrieval_lift_dense(plain, annotated, anchors, queries, weights=(), k=2)
    assert rep["arms"]["filter"]["g"]["facet_share@2"] == 0.5


def test_a_query_with_no_relevant_document_scores_zero():
    plain, annotated, anchors, queries = _case()
    queries[0]["relevant"] = np.array([False, False, False, False])
    rep = retrieval_lift_dense(plain, annotated, anchors, queries, weights=(2,), k=2)
    assert all(arm["g"]["mrr"] == 0.0 and arm["g"]["precision@2"] == 0.0 for arm in rep["arms"].values())


def test_the_glyph_lifts_the_relevant_document_over_the_baseline():
    plain, annotated, anchors, queries = _case()
    queries[0]["plain"] = np.array([1, 0.2, 0.0])
    rep = retrieval_lift_dense(plain, annotated, anchors, queries, weights=(), k=1)
    assert rep["arms"]["glyph"]["g"]["precision@1"] == 1.0
    assert rep["arms"]["baseline"]["g"]["precision@1"] <= rep["arms"]["glyph"]["g"]["precision@1"]
