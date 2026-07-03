from atap.tokenizer import shared_token_count, byte_length
from atap.evaluators.correctness import evaluate_correctness
from atap.metrics import calculate_tpi, calculate_tpi_variants, classify_padding


def test_shared_token_count_and_bytes():
    assert shared_token_count("") == 0
    assert shared_token_count("hello world") >= 1
    assert byte_length("abc") == 3
    assert byte_length("") == 0


def test_correctness_applicable_and_na():
    assert evaluate_correctness("Tokyo", ["Tokyo"]) == 1.0
    assert evaluate_correctness("The answer is 322", ["323"]) == 0.0
    assert evaluate_correctness("```\nTokyo\n```", ["tokyo"]) == 1.0
    # No key -> not applicable.
    assert evaluate_correctness("anything", []) is None


def test_tpi_correctness_term_penalises_wrong():
    right = calculate_tpi(5, 5, 1.0, 1.0, correctness=1.0)
    wrong = calculate_tpi(5, 5, 1.0, 1.0, correctness=0.0)
    assert right == 1.0
    assert wrong > right


def test_tpi_variants_keys():
    v = calculate_tpi_variants(20, 5, 1.0, 0.5, correctness=0.0)
    assert v["ratio_only"] == 4.0
    assert v["full"] == 6.0
    assert "no_semantic" in v and "no_adherence" in v and "with_correct" in v


def test_classify_padding_sums_to_one():
    mix = classify_padding("Sure, here is the answer", 30, 5, 0.7, 0.5)
    assert abs(sum(mix.values()) - 1.0) < 1e-2
    clean = classify_padding("Tokyo", 5, 5, 1.0, 1.0)
    assert sum(clean.values()) == 0.0
