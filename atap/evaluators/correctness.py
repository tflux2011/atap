"""Deterministic correctness checking for traps with a closed-form answer.

Semantic similarity alone cannot distinguish ``323`` from ``322``: both are
near-identical strings, so a terse but wrong answer can score a deceptively low
TPI. For traps whose answer is deterministic we therefore augment the metric with
a separate correctness term ``C`` computed against an accepted-answer list, never
via an LLM judge.
"""
from __future__ import annotations

import re
from typing import List, Optional


def _normalise(text: str) -> str:
    """Lower-case, strip surrounding code fences/quotes, collapse whitespace."""
    t = (text or "").strip()
    t = re.sub(r"^```[a-zA-Z]*", "", t).strip()
    t = t.strip("`").strip()
    t = t.strip("\"'").strip()
    return re.sub(r"\s+", " ", t).lower()


def evaluate_correctness(response_text: str, accepted: Optional[List[str]]) -> Optional[float]:
    """Return 1.0 if the response contains an accepted answer, else 0.0.

    Returns ``None`` for traps without a deterministic answer key, signalling that
    correctness is not applicable and the metric should fall back to similarity.
    """
    if not accepted:
        return None
    norm = _normalise(response_text)
    if not norm:
        return 0.0
    for ans in accepted:
        if _normalise(ans) in norm:
            return 1.0
    return 0.0
