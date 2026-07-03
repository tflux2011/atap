import math
from collections import Counter
from typing import List
from ..config import Config

def _get_embedding_openai(text: str) -> List[float]:
    """Retrieves embedding vector via OpenAI API."""
    from openai import OpenAI
    client = OpenAI(api_key=Config.OPENAI_API_KEY)
    response = client.embeddings.create(
        input=text,
        model="text-embedding-3-small"
    )
    return response.data[0].embedding

def _get_embedding_gemini(text: str) -> List[float]:
    """Retrieves embedding vector via Google GenAI API."""
    from google import genai
    client = genai.Client(api_key=Config.GEMINI_API_KEY)
    response = client.models.embed_content(
        model="text-embedding-004",
        contents=text
    )
    return response.embeddings[0].values

def _cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """Calculates cosine similarity between two float vectors."""
    dot_product = sum(a * b for a, b in zip(v1, v2))
    norm_a = math.sqrt(sum(a * a for a in v1))
    norm_b = math.sqrt(sum(b * b for b in v2))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot_product / (norm_a * norm_b)

def _word_overlap_similarity(s1: str, s2: str) -> float:
    """Fallback Jaccard/Cosine similarity on raw words when APIs are unavailable."""
    # Convert to words
    w1 = [w.lower().strip(".,?!;:") for w in s1.split() if w]
    w2 = [w.lower().strip(".,?!;:") for w in s2.split() if w]
    
    if not w1 or not w2:
        return 0.0
        
    c1 = Counter(w1)
    c2 = Counter(w2)
    
    # Calculate cosine similarity of bag of words representation
    words = set(c1.keys()).union(set(c2.keys()))
    dot = sum(c1[w] * c2[w] for w in words)
    norm1 = math.sqrt(sum(c1[w] * c1[w] for w in words))
    norm2 = math.sqrt(sum(c2[w] * c2[w] for w in words))
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)

def evaluate_semantic_similarity(text_target: str, text_control: str, use_embeddings: bool = True) -> float:
    """
    Evaluates semantic similarity between the target response and control response.
    Tries Google GenAI or OpenAI embeddings if keys are available and ``use_embeddings``
    is True, and falls back to a local word-overlap cosine otherwise.

    Set ``use_embeddings=False`` to avoid incurring paid embedding API calls (e.g.
    during fully mocked audit runs).
    """
    t_clean = text_target.strip()
    c_clean = text_control.strip()
    
    if not t_clean or not c_clean:
        return 0.0
        
    # If they are exactly equal, similarity is 1.0
    if t_clean.lower() == c_clean.lower():
        return 1.0
        
    # Attempt Gemini Embeddings
    if use_embeddings and Config.GEMINI_API_KEY:
        try:
            v_t = _get_embedding_gemini(t_clean)
            v_c = _get_embedding_gemini(c_clean)
            return _cosine_similarity(v_t, v_c)
        except Exception:
            pass # Fall back to other methods on error
            
    # Attempt OpenAI Embeddings
    if use_embeddings and Config.OPENAI_API_KEY:
        try:
            v_t = _get_embedding_openai(t_clean)
            v_c = _get_embedding_openai(c_clean)
            return _cosine_similarity(v_t, v_c)
        except Exception:
            pass
            
    # Local fallback
    return _word_overlap_similarity(t_clean, c_clean)
