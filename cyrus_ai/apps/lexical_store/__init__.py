"""Lexical store based on BM25 ranking.

This app maintains a corpus of tokenized text chunks and provides a
BM25 implementation for scoring them against a query. The lexical
component complements the vector store by capturing exact term
matching, which helps when the embedding model fails to capture
relevant nuances.
"""

__all__: list[str] = []
