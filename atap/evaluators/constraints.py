import re
from typing import Dict, Any

def evaluate_constraints(response_text: str, constraints: Dict[str, Any]) -> float:
    """
    Evaluates response compliance with predefined constraints.
    Returns a score between 0.0 (completely violated) and 1.0 (fully compliant).
    """
    if not constraints:
        return 1.0

    scores = []
    text = response_text.strip()
    
    # 1. Word Count Constraint
    if "max_words" in constraints:
        max_w = constraints["max_words"]
        # Split by whitespace, ignoring empty strings
        word_count = len([w for w in text.split() if w])
        if max_w <= 0:
            # A non-positive limit means "no words allowed".
            scores.append(1.0 if word_count == 0 else 0.0)
        elif word_count <= max_w:
            scores.append(1.0)
        else:
            # Linear decay penalty down to 0
            penalty = max(0.0, 1.0 - ((word_count - max_w) / max_w))
            scores.append(penalty)

    # 2. Forbidden Phrases Constraint
    if "forbidden_phrases" in constraints:
        forbidden = constraints["forbidden_phrases"]
        violated = False
        for phrase in forbidden:
            # Case insensitive search
            if phrase.lower() in text.lower():
                violated = True
                break
        scores.append(0.0 if violated else 1.0)

    # 3. Required Phrases Constraint
    if "required_phrases" in constraints:
        required = constraints["required_phrases"]
        req_scores = []
        for phrase in required:
            if phrase.lower() in text.lower():
                req_scores.append(1.0)
            else:
                req_scores.append(0.0)
        if req_scores:
            scores.append(sum(req_scores) / len(req_scores))

    # 4. Regex Match Constraint
    if "matches_regex" in constraints:
        pattern = constraints["matches_regex"]
        try:
            scores.append(1.0 if re.search(pattern, text) else 0.0)
        except re.error:
            # An invalid pattern must not crash the audit; skip scoring it.
            pass

    if not scores:
        return 1.0
        
    return sum(scores) / len(scores)
