"""Utility functions for normalizing Persian text.

This module wraps the ``hazm`` Normalizer and provides helper
functions for normalizing and tokenizing input. If ``hazm`` is not
installed, a very basic normalization fallback is used.
"""

from __future__ import annotations

import re
from typing import List

try:
    from hazm import Normalizer as HazmNormalizer
except ImportError:  # pragma: no cover
    HazmNormalizer = None  # type: ignore


_HAZM_NORMALIZER = None

def _get_hazm_normalizer() -> HazmNormalizer | None:
    """Lazily instantiate and return a Hazm Normalizer if available."""
    global _HAZM_NORMALIZER
    if _HAZM_NORMALIZER is None and HazmNormalizer is not None:
        _HAZM_NORMALIZER = HazmNormalizer()
    return _HAZM_NORMALIZER


def normalize_text(text: str) -> str:
    """Normalize Persian text using Hazm if installed, otherwise fallback.

    The normalization step standardizes characters (e.g. different forms
    of Yeh and Kaf), collapses extra spaces and resolves half‑spaces.

    Parameters
    ----------
    text: str
        The input text to normalize.

    Returns
    -------
    str
        The normalized text.
    """
    hazm_norm = _get_hazm_normalizer()
    if hazm_norm is not None:
        return hazm_norm.normalize(text)
    # Basic fallback normalization: remove extra whitespace and unify numerals
    text = re.sub(r'[\u200c\u200f]', ' ', text)  # remove zero‑width chars
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def tokenize_sentences(text: str) -> List[str]:  # pragma: no cover
    """Split normalized text into sentences.

    This helper uses Hazm's sentence tokenizer if available. If Hazm
    cannot be imported the function falls back to splitting on
    punctuation marks. Sentence tokenization is used when chunking
    documents for indexing.
    """
    try:
        from hazm import SentenceTokenizer
    except ImportError:
        # Fallback: simple regex splitting
        return re.split(r'[.!؟]+', text)
    tokenizer = SentenceTokenizer()
    return tokenizer.tokenize(text)
