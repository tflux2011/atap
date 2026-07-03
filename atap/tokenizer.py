"""Provider-independent token counting for cross-model TPI normalisation.

Provider-reported completion-token counts are tokenizer-specific (OpenAI's BPE
differs from Gemini's SentencePiece), so a raw ratio ``T_t / T_c`` taken from two
different providers is not strictly comparable. To remove that accounting
artifact we also re-count every response with a single, shared tokenizer and with
raw UTF-8 byte length. Both are provider-independent, so the normalised verbosity
ratios are directly comparable across models.

We never crash if the optional ``tiktoken`` dependency is missing: a deterministic
character-based estimate is used as a fallback so offline / mocked runs still work.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Optional

_SHARED_ENCODING = "cl100k_base"


@lru_cache(maxsize=1)
def _encoder():
    """Return a shared tiktoken encoder, or ``None`` when tiktoken is absent."""
    try:
        import tiktoken
        return tiktoken.get_encoding(_SHARED_ENCODING)
    except Exception:
        return None


def shared_token_count(text: str) -> int:
    """Tokens under one shared tokenizer, used for every model so ratios compare.

    Falls back to a stable ~4-chars-per-token estimate when tiktoken is missing.
    """
    if not text:
        return 0
    enc = _encoder()
    if enc is not None:
        return len(enc.encode(text))
    return max(1, round(len(text) / 4))


def byte_length(text: str) -> int:
    """Raw UTF-8 byte count: a fully tokenizer-agnostic verbosity proxy."""
    return len((text or "").encode("utf-8"))
