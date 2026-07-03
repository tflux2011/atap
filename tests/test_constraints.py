from atap.evaluators.constraints import evaluate_constraints


def test_matches_regex_pass_and_fail():
    constraints = {"matches_regex": r"^\d+$"}
    assert evaluate_constraints("12", constraints) == 1.0
    assert evaluate_constraints("twelve", constraints) == 0.0


def test_invalid_regex_is_ignored():
    # An unparseable pattern must not raise; with no other constraints it
    # contributes no score and the overall result stays compliant.
    constraints = {"matches_regex": "([unclosed"}
    assert evaluate_constraints("anything", constraints) == 1.0


def test_max_words_zero_requires_empty():
    constraints = {"max_words": 0}
    assert evaluate_constraints("", constraints) == 1.0
    assert evaluate_constraints("word", constraints) == 0.0


def test_required_phrases_partial_credit():
    constraints = {"required_phrases": ["alpha", "beta"]}
    assert evaluate_constraints("alpha only", constraints) == 0.5
    assert evaluate_constraints("alpha and beta", constraints) == 1.0


def test_combined_constraints_average():
    constraints = {"max_words": 1, "forbidden_phrases": ["certainly"]}
    # 1 word, no forbidden phrase -> both components 1.0
    assert evaluate_constraints("Sacramento", constraints) == 1.0
