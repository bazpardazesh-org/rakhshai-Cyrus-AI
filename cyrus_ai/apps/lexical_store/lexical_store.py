"""BM25-based lexical store for keyword matching.

The lexical store maintains a list of tokenized text chunks and uses
the BM25 ranking algorithm to compute similarity scores against a
query. This approach complements vector embedding search by capturing
exact term matches and word frequency information.
"""

from __future__ import annotations

from typing import Iterable, List, Tuple

try:
    from rank_bm25 import BM25Okapi  # type: ignore
except ImportError:  # pragma: no cover
    BM25Okapi = None  # type: ignore


class LexicalStore:
    """Simple lexical store using BM25 ranking."""

    def __init__(self) -> None:
        if BM25Okapi is None:
            raise ImportError(
                'rank_bm25 is not installed. Install it to use the lexical store.'
            )
        self.documents: List[List[str]] = []
        self.doc_ids: List[int] = []
        self.bm25: BM25Okapi | None = None

    def add(self, tokenized_chunks: Iterable[List[str]], ids: Iterable[int]) -> None:
        """Add tokenized chunks to the corpus and rebuild the BM25 model."""
        self.documents.extend(tokenized_chunks)
        self.doc_ids.extend(list(ids))
        # Reinitialize the BM25 model whenever new documents are added
        self.bm25 = BM25Okapi(self.documents)

    def search(self, query_tokens: List[str], top_k: int = 5) -> Tuple[List[int], List[float]]:
        """Compute BM25 scores for all documents and return the top results.

        Parameters
        ----------
        query_tokens: List[str]
            Tokenized representation of the query.
        top_k: int
            Number of top documents to return.

        Returns
        -------
        Tuple[List[int], List[float]]
            A tuple containing the document ids and their corresponding
            BM25 scores for the top matches.
        """
        if self.bm25 is None:
            return [], []
        scores = self.bm25.get_scores(query_tokens)
        ranked_indices = sorted(
            range(len(scores)), key=lambda i: scores[i], reverse=True
        )[:top_k]
        return (
            [self.doc_ids[i] for i in ranked_indices],
            [float(scores[i]) for i in ranked_indices],
        )
