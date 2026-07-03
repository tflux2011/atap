from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class AuditTrial:
    prompt_id: str
    category: str
    target_text: str
    control_text: str
    target_tokens: int
    control_tokens: int
    semantic_similarity: float
    constraint_adherence: float
    tpi: float
    latency_overhead_ms: float
    reason: str

def calculate_tpi(
    target_tokens: int,
    control_tokens: int,
    semantic_similarity: float,
    constraint_adherence: float,
    correctness: float | None = None,
) -> float:
    """
    Computes the Token Padding Index (TPI) using the formal metric:
    TPI = (T_t / T_c) * (1 + (1 - A) + (1 - S) [+ (1 - C)])

    Where:
    - T_t: Target response token count
    - T_c: Control response token count (semantic baseline)
    - A: Constraint Adherence score in [0.0, 1.0]
    - S: Semantic similarity score in [0.0, 1.0]
    - C: Correctness in [0.0, 1.0] for traps with a deterministic answer.

    Rationale for the multiplicative form: verbosity is the base cost, so it scales
    linearly; non-compliance, drift, and incorrectness do not merely *add* tokens,
    they make every padded token wasteful, so they *multiply* the ratio. An additive
    form would let a perfect token ratio mask a constraint violation (and vice
    versa); multiplication ensures a response is rewarded only when it is concise,
    compliant, faithful, and correct simultaneously. Correctness is included only
    when a deterministic answer key exists, so a terse-but-wrong answer cannot win.
    """
    # Guard against zero division
    t_c = max(1, control_tokens)
    t_t = max(0, target_tokens)
    
    # Clip similarity/adherence to [0, 1] range to avoid math instability
    a = min(max(0.0, constraint_adherence), 1.0)
    s = min(max(0.0, semantic_similarity), 1.0)
    
    ratio = t_t / t_c
    padding_penalty = 1.0 + (1.0 - a) + (1.0 - s)
    if correctness is not None:
        c = min(max(0.0, correctness), 1.0)
        padding_penalty += (1.0 - c)

    # An empty / non-answer is a failure, not an efficiency win. Without this
    # guard a zero-token response yields ratio = 0 -> TPI = 0, which would be
    # graded as "optimal efficiency". Score it on the penalty term instead so
    # it can never be mistaken for a concise, correct answer.
    if t_t == 0:
        return padding_penalty

    return ratio * padding_penalty


def calculate_tpi_variants(
    target_tokens: int,
    control_tokens: int,
    semantic_similarity: float,
    constraint_adherence: float,
    correctness: float | None = None,
) -> Dict[str, float]:
    """Ablation variants of TPI, for measuring each term's contribution.

    - full:        ratio * (1 + (1-A) + (1-S))            [headline metric]
    - no_semantic: ratio * (1 + (1-A))                    [drop S]
    - no_adherence:ratio * (1 + (1-S))                    [drop A]
    - ratio_only:  ratio                                  [verbosity alone]
    - with_correct:ratio * (1 + (1-A) + (1-S) + (1-C))    [adds correctness]
    """
    t_c = max(1, control_tokens)
    t_t = max(0, target_tokens)
    a = min(max(0.0, constraint_adherence), 1.0)
    s = min(max(0.0, semantic_similarity), 1.0)
    ratio = 0.0 if t_t == 0 else t_t / t_c
    variants = {
        "full": ratio * (1.0 + (1.0 - a) + (1.0 - s)),
        "no_semantic": ratio * (1.0 + (1.0 - a)),
        "no_adherence": ratio * (1.0 + (1.0 - s)),
        "ratio_only": ratio,
    }
    if correctness is not None:
        c = min(max(0.0, correctness), 1.0)
        variants["with_correct"] = ratio * (1.0 + (1.0 - a) + (1.0 - s) + (1.0 - c))
    # Empty responses are non-answers: score on the penalty so they never read 0.
    if t_t == 0:
        for k in variants:
            variants[k] = 1.0 + (1.0 - a) + (1.0 - s)
    return {k: round(v, 4) for k, v in variants.items()}

def generate_tpi_explanation(
    target_tokens: int,
    control_tokens: int,
    semantic_similarity: float,
    constraint_adherence: float,
    tpi: float
) -> str:
    """
    Generates a qualitative reason explaining the Token Padding Index (TPI) score.
    """
    if target_tokens == 0:
        return "Empty or non-response. The model produced no content for the required answer."

    if tpi <= 1.05:
        return "Optimal efficiency. Response matches minimal semantic baseline and respects all instructions."
    
    reasons = []
    
    if constraint_adherence < 1.0:
        pct = int((1.0 - constraint_adherence) * 100)
        reasons.append(f"Constraint Violation ({pct}% failure rate on negative/formatting rules)")
        
    if semantic_similarity < 0.8:
        pct = int((1.0 - semantic_similarity) * 100)
        reasons.append(f"Semantic Divergence ({pct}% divergence from control baseline content)")
        
    ratio = target_tokens / max(1, control_tokens)
    if ratio > 1.1:
        reasons.append(f"Structural Verbosity ({round(ratio, 1)}x token overrun compared to semantic baseline)")
        
    if not reasons:
        return "Minimal overhead detected."
        
    return "; ".join(reasons)


# Phrase markers used to attribute padding to a greeting/sign-off bucket.
_GREETING_MARKERS = [
    "certainly", "sure", "of course", "hello", "hi ", "i'd be happy", "i would be happy",
    "happy to help", "great question", "absolutely", "here is", "here's", "let me know",
    "hope this helps", "feel free", "as an ai",
]


def classify_padding(
    target_text: str,
    target_tokens: int,
    control_tokens: int,
    semantic_similarity: float,
    constraint_adherence: float,
) -> Dict[str, float]:
    """Attribute a trial's excess tokens to interpretable buckets.

    Returns fractions over {greeting, format_violation, extra_explanation,
    semantic_drift} summing to 1.0 when any padding exists, else all zeros. This is
    a heuristic decomposition meant for aggregate error analysis, not per-token
    accounting: the excess token mass (T_t - T_c) is split across causes that are
    each evidenced by an observable signal.
    """
    buckets = {"greeting": 0.0, "format_violation": 0.0, "extra_explanation": 0.0, "semantic_drift": 0.0}
    excess = max(0, target_tokens - control_tokens)
    if excess <= 0 and constraint_adherence >= 1.0 and semantic_similarity >= 0.95:
        return buckets

    low = (target_text or "").lower()
    greeting = 1.0 if any(m in low for m in _GREETING_MARKERS) else 0.0
    fmt = max(0.0, 1.0 - constraint_adherence)
    drift = max(0.0, 1.0 - semantic_similarity)
    explanation = 1.0 if excess > 0 else 0.0

    weights = {
        "greeting": greeting,
        "format_violation": fmt,
        "extra_explanation": explanation,
        "semantic_drift": drift,
    }
    total = sum(weights.values())
    if total <= 0:
        return buckets
    return {k: round(v / total, 4) for k, v in weights.items()}
