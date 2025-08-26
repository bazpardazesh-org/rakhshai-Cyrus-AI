"""Core retrieval logic for the assistant.

This module defines the ``Retriever`` class responsible for executing a
hybrid search over the vector and lexical indices, fusing the
rankings and returning the top evidence chunks along with a confidence
score and source indication. If the retrieved evidence is deemed
insufficient the retriever may trigger the crawler to fetch new
documents and re‑index them before repeating the search.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple, Optional

import numpy as np

from django.conf import settings

from cyrus_ai.apps.embedder.embedder import EmbeddingModel
from cyrus_ai.apps.vector_store.vector_store import VectorStore
from cyrus_ai.apps.lexical_store.lexical_store import LexicalStore
from cyrus_ai.apps.storage.models import Chunk


@dataclass
class RetrievalResult:
    """Container for retrieval output."""

    evidence: List[Tuple[Chunk, float]]  # list of (chunk, score)
    source: str  # 'internal' or 'web'
    confidence: float


class Retriever:
    """Hybrid retriever combining vector and lexical search."""

    def __init__(
        self,
        alpha: float = 0.7,
        top_k: int = 5,
        indexer: Optional["Indexer"] = None,
    ) -> None:
        """Initialize the retriever and load the necessary stores.

        Parameters
        ----------
        alpha: float
            Weighting factor for vector vs lexical scores (0 <= alpha <= 1).
        top_k: int
            Number of top evidence chunks to return.
        """
        self.alpha = alpha
        self.top_k = top_k
        # Instantiate shared components. In a real application these should be
        # singletons or loaded from dependency injection.
        self.embedder = EmbeddingModel()
        dummy_emb = self.embedder.encode('dummy')
        self.vector_store = VectorStore(
            dimension=len(dummy_emb), index_path=settings.FAISS_INDEX_PATH
        )
        self.lexical_store = LexicalStore()
        # Optional indexer can be injected to enable concurrent indexing.
        self.indexer = indexer

    def set_indexer(self, indexer: "Indexer") -> None:
        """Inject an indexer instance after initialization.

        This allows the retriever to perform indexing operations without
        tightly coupling to the Indexer implementation.
        """
        self.indexer = indexer

    def _scale_vector_scores(self, distances: List[float]) -> List[float]:
        """Convert distances returned by FAISS into similarity scores."""
        # Avoid division by zero; convert squared L2 distances to similarity
        return [1.0 / (1.0 + d) for d in distances]

    def _scale_lexical_scores(self, scores: List[float]) -> List[float]:
        """Normalize lexical BM25 scores to the range [0, 1]."""
        if not scores:
            return []
        max_score = max(scores)
        if max_score == 0:
            return [0.0 for _ in scores]
        return [s / max_score for s in scores]

    def _fuse_scores(
        self,
        vector_results: Tuple[List[int], List[float]],
        lexical_results: Tuple[List[int], List[float]],
    ) -> Dict[int, float]:
        """Combine vector and lexical scores into a single ranking.

        Parameters
        ----------
        vector_results: Tuple[List[int], List[float]]
            Tuple of (ids, distances) from the vector store. Distances will
            be converted into similarity scores.
        lexical_results: Tuple[List[int], List[float]]
            Tuple of (ids, scores) from the lexical store. Scores will be
            normalized to [0, 1].

        Returns
        -------
        Dict[int, float]
            Mapping from chunk id to fused score.
        """
        v_ids, v_distances = vector_results
        l_ids, l_scores = lexical_results
        v_scores = self._scale_vector_scores(v_distances)
        l_scores_norm = self._scale_lexical_scores(l_scores)
        fused: Dict[int, float] = {}
        # Combine scores for vector hits
        for cid, v_score in zip(v_ids, v_scores):
            if cid < 0:
                continue
            fused[cid] = self.alpha * v_score
        # Add lexical scores
        for cid, l_score in zip(l_ids, l_scores_norm):
            if cid < 0:
                continue
            fused[cid] = fused.get(cid, 0.0) + (1.0 - self.alpha) * l_score
        return fused

    def retrieve(self, question: str) -> RetrievalResult:
        """Retrieve top evidence chunks for a question.

        Steps:

        1. Normalize and embed the question.
        2. Query the vector and lexical stores.
        3. Fuse the results and select the top‑k chunks.
        4. Compute a confidence score based on the fused scores.
        5. If insufficient evidence, return a low confidence and mark
           source as 'web' (crawling not yet implemented).
        """
        # Compute embedding and lexical tokens for the query
        query_emb = self.embedder.encode(question)
        query_tokens = question.split()  # simple tokenization; could use Hazm
        # Perform vector and lexical searches
        v_results = self.vector_store.search(query_emb, top_k=self.top_k)
        l_results = self.lexical_store.search(query_tokens, top_k=self.top_k)
        # Fuse scores
        fused_scores = self._fuse_scores(v_results, l_results)
        # Sort by fused score descending
        sorted_ids = sorted(fused_scores.keys(), key=lambda cid: fused_scores[cid], reverse=True)
        # Fetch chunk objects from DB in bulk to minimize queries
        chunk_map = {
            c.id: c for c in Chunk.objects.filter(id__in=sorted_ids[: self.top_k])
        }
        evidence = [
            (chunk_map[cid], fused_scores[cid])
            for cid in sorted_ids[: self.top_k]
            if cid in chunk_map
        ]
        # Compute confidence as mean of fused scores (or 0 if none)
        confidence = float(np.mean(list(fused_scores.values()))) if fused_scores else 0.0
        # Determine source: internal if we had any evidence; otherwise web
        source = 'internal' if evidence else 'web'
        return RetrievalResult(evidence=evidence, source=source, confidence=confidence)
