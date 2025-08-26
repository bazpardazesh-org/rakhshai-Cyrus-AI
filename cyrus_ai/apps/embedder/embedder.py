"""Wrapper around a Sentence Transformer model for embedding text.

This module hides the underlying details of loading and using a
sentence transformer. It also provides simple caching so that the
embeddings of frequently seen texts are reused instead of recomputed.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Iterable, List

try:
    from sentence_transformers import SentenceTransformer  # type: ignore
except ImportError:  # pragma: no cover
    SentenceTransformer = None  # type: ignore

import numpy as np


class EmbeddingModel:
    """Encapsulates a multilingual Sentence Transformer model.

    Parameters
    ----------
    model_name: str
        The name or path of the model to load. For example
        ``"intfloat/multilingual-e5-base"``. The model must be
        available locally; no external API calls are made.
    """

    def __init__(self, model_name: str = 'intfloat/multilingual-e5-base') -> None:
        if SentenceTransformer is None:
            raise ImportError(
                'sentence-transformers is not installed. Install it to use the embedding model.'
            )
        self.model = SentenceTransformer(model_name)

    @lru_cache(maxsize=8192)
    def encode(self, text: str) -> np.ndarray:
        """Compute the embedding for a single piece of text and cache the result.

        Using an LRU cache reduces repeated calls for the same text. The
        returned embedding is a NumPy array of dtype ``float32``.
        """
        # ``convert_to_numpy`` ensures the output is a NumPy array
        emb = self.model.encode(text, convert_to_numpy=True)
        return emb.astype('float32')

    def batch_encode(self, texts: Iterable[str]) -> np.ndarray:
        """Compute embeddings for a batch of texts.

        Parameters
        ----------
        texts: Iterable[str]
            An iterable of strings to embed.

        Returns
        -------
        np.ndarray
            A 2‑D NumPy array of shape ``(len(texts), embedding_dimension)``.
        """
        return self.model.encode(list(texts), convert_to_numpy=True).astype('float32')
