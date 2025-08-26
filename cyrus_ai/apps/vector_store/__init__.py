"""Vector index store based on FAISS.

This app manages a FAISS index for efficient vector similarity search.
Embeddings computed by ``apps.embedder`` are stored and queried using
this component. The index is persisted to disk between runs.
"""

__all__: list[str] = []
