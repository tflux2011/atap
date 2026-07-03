from atap.evaluators.semantic import evaluate_semantic_similarity, _word_overlap_similarity


def test_exact_match_short_circuits_to_one():
    assert evaluate_semantic_similarity("Paris", "paris") == 1.0


def test_empty_inputs_return_zero():
    assert evaluate_semantic_similarity("", "Paris") == 0.0
    assert evaluate_semantic_similarity("Paris", "   ") == 0.0


def test_use_embeddings_false_uses_local_fallback():
    # With embeddings disabled the function must never hit a network API and
    # should return the deterministic word-overlap similarity.
    result = evaluate_semantic_similarity(
        "Paris is the capital", "Paris capital", use_embeddings=False
    )
    expected = _word_overlap_similarity("Paris is the capital", "Paris capital")
    assert result == expected
    assert 0.0 < result <= 1.0


def test_word_overlap_disjoint_is_zero():
    assert _word_overlap_similarity("apple", "orange") == 0.0
