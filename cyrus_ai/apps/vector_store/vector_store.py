"""FAISS-based vector store for high dimensional similarity search.

This module wraps a FAISS index and provides methods to add vectors
with integer identifiers and perform nearest neighbour search. The
index is stored on disk so that it persists between runs. For large
datasets you can switch to more advanced FAISS indices (e.g. HNSW or
IVF) by modifying the construction of the underlying index.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable, List, Tuple

try:
    import faiss  # type: ignore
except ImportError:  # pragma: no cover
    faiss = None  # type: ignore

import numpy as np


class VectorStore:
    """Manage a FAISS index for vector similarity search."""

    def __init__(self, dimension: int, index_path: str | Path) -> None:
        if faiss is None:
            raise ImportError(
                'faiss library is not installed. Install faiss-cpu to use the vector store.'
            )
        self.dimension = dimension
        self.index_path = Path(index_path)
        if self.index_path.exists():
            self.index = faiss.read_index(str(self.index_path))
        else:
            # Use a flat (exact) index by default. For large data consider HNSW or IVF.
            self.index = faiss.IndexFlatL2(dimension)

    def save(self) -> None:
        """Persist the current index to disk."""
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(self.index_path))

    def add(self, embeddings: Iterable[np.ndarray], ids: Iterable[int]) -> None:
        """Add a batch of embeddings to the index.

        Parameters
        ----------
        embeddings: Iterable[np.ndarray]
            An iterable of 1‑D numpy arrays of dtype ``float32``. All
            embeddings must have the same dimensionality as the index.
        ids: Iterable[int]
            Integer identifiers corresponding to each embedding.
        """
        vectors = np.vstack([emb.reshape(1, -1) for emb in embeddings]).astype('float32')
        id_array = np.array(list(ids), dtype=np.int64)
        self.index.add_with_ids(vectors, id_array)
        self.save()

    def search(self, embedding: np.ndarray, top_k: int = 5) -> Tuple[List[int], List[float]]:
        """Return the ids and distances of the nearest neighbours.

        Parameters
        ----------
        embedding: np.ndarray
            A 1‑D numpy array representing the query vector.
        top_k: int
            The number of nearest neighbours to retrieve.

        Returns
        -------
        Tuple[List[int], List[float]]
            A tuple of two lists: the ids and the squared L2 distances of the
            nearest neighbours.
        """
        if embedding.ndim == 1:
            query = embedding.reshape(1, -1).astype('float32')
        else:
            query = embedding.astype('float32')
        distances, indices = self.index.search(query, top_k)
        return indices[0].tolist(), distances[0].tolist()
