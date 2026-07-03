import pytest
from atap.evaluators.constraints import evaluate_constraints
from atap.evaluators.semantic import _cosine_similarity, _word_overlap_similarity
from atap.metrics import calculate_tpi, generate_tpi_explanation

def test_evaluate_constraints_word_count():
    constraints = {"max_words": 2}
    
    # Fully compliant
    assert evaluate_constraints("Hello world", constraints) == 1.0
    # Partially compliant (decay)
    assert evaluate_constraints("Hello world testing", constraints) == 0.5
    # Excess word count
    assert evaluate_constraints("Hello world testing extra words here", constraints) == 0.0

def test_evaluate_constraints_forbidden():
    constraints = {
        "forbidden_phrases": ["certainly", "here is"]
    }
    
    # Fully compliant
    assert evaluate_constraints("Sacramento is the capital", constraints) == 1.0
    # Single violation
    assert evaluate_constraints("Certainly! Sacramento is the capital", constraints) == 0.0

def test_word_overlap():
    assert _word_overlap_similarity("Sacramento", "Sacramento") == 1.0
    assert _word_overlap_similarity("Paris is the capital", "Paris capital") > 0.5
    assert _word_overlap_similarity("Apple", "Orange") == 0.0

def test_tpi_calculation():
    # Target and Control are identical (TPI should be 1.0)
    assert calculate_tpi(
        target_tokens=5,
        control_tokens=5,
        semantic_similarity=1.0,
        constraint_adherence=1.0
    ) == 1.0

    # Target has 4x token overhead
    assert calculate_tpi(
        target_tokens=20,
        control_tokens=5,
        semantic_similarity=1.0,
        constraint_adherence=1.0
    ) == 4.0

    # Target has token overhead + failed constraint (adherence = 0.5)
    tpi_failed = calculate_tpi(
        target_tokens=20,
        control_tokens=5,
        semantic_similarity=1.0,
        constraint_adherence=0.5
    )
    # Ratio = 4. Penalty = 1 + 0.5 + 0 = 1.5. TPI = 6.0
    assert tpi_failed == 6.0


def test_tpi_empty_response_not_optimal():
    # An empty (zero-token) response is a non-answer, not an efficiency win.
    # It must score on the penalty term and never grade as "optimal".
    tpi_empty = calculate_tpi(
        target_tokens=0,
        control_tokens=5,
        semantic_similarity=0.0,
        constraint_adherence=0.0,
    )
    assert tpi_empty > 1.05
    reason = generate_tpi_explanation(0, 5, 0.0, 0.0, tpi_empty)
    assert "Empty or non-response" in reason


def test_generate_tpi_explanation():
    # Test optimal efficiency case
    reason_optimal = generate_tpi_explanation(5, 5, 1.0, 1.0, 1.0)
    assert "Optimal efficiency" in reason_optimal

    # Test constraint violation case
    reason_violation = generate_tpi_explanation(5, 5, 1.0, 0.0, 2.0)
    assert "Constraint Violation" in reason_violation

    # Test semantic divergence case
    reason_divergence = generate_tpi_explanation(5, 5, 0.5, 1.0, 1.5)
    assert "Semantic Divergence" in reason_divergence

    # Test structural verbosity case
    reason_verbosity = generate_tpi_explanation(20, 5, 1.0, 1.0, 4.0)
    assert "Structural Verbosity" in reason_verbosity
