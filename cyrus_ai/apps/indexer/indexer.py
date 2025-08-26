"""Document indexer for the assistant.

The indexer transforms raw documents into normalized, chunked,
embedded representations and stores them in both the vector and
lexical indices. It also records metadata about documents and
individual chunks in the database via the storage app. Duplicate
content is filtered using SimHash to avoid indexing near-identical
chunks.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Tuple

try:
    from simhash import Simhash  # type: ignore
except ImportError:  # pragma: no cover
    Simhash = None  # type: ignore

from django.conf import settings
from django.db import transaction

from cyrus_ai.apps.normalize.utils import normalize_text, tokenize_sentences
from cyrus_ai.apps.embedder.embedder import EmbeddingModel
from cyrus_ai.apps.vector_store.vector_store import VectorStore
from cyrus_ai.apps.lexical_store.lexical_store import LexicalStore
from cyrus_ai.apps.storage.models import Chunk, Document


@dataclass
class IndexedChunk:
    id: int
    chunk_obj: Chunk
    embedding: list[float]
    tokens: list[str]


class Indexer:
    """Convert documents into searchable chunks and update indices."""

    def __init__(self) -> None:
        # Instantiate the embedding model lazily. This may be expensive, so
        # consider reusing the same instance across indexer invocations.
        self.embedder = EmbeddingModel()
        # Determine the embedding dimension on first use
        dummy_emb = self.embedder.encode('dummy')
        self.vector_store = VectorStore(
            dimension=len(dummy_emb), index_path=settings.FAISS_INDEX_PATH
        )
        self.lexical_store = LexicalStore()

    def _compute_simhash(self, text: str) -> int:
        """Compute the SimHash of a piece of text for deduplication."""
        if Simhash is None:
            # If simhash is unavailable, return a naive hash of the text
            return hash(text)
        return Simhash(text).value  # type: ignore

    def _chunk_document(self, text: str, sentences_per_chunk: int = 3) -> List[str]:
        """Split text into chunks of roughly equal size.

        The default strategy groups every ``sentences_per_chunk`` sentences
        into one chunk. For longer sentences, alternative strategies may
        be more appropriate (e.g. based on token count).
        """
        sentences = tokenize_sentences(text)
        chunks = []
        for i in range(0, len(sentences), sentences_per_chunk):
            chunk = ' '.join(sentences[i:i + sentences_per_chunk]).strip()
            if chunk:
                chunks.append(chunk)
        return chunks

    @transaction.atomic
    def index_document(self, url: str, text: str) -> List[IndexedChunk]:
        """Index a document and return the indexed chunks.

        This method creates or updates the ``Document`` record in the
        database, chunks and embeds the text, adds the entries to the
        vector and lexical stores, and returns a list of ``IndexedChunk``
        objects containing references to the stored chunks and their
        embeddings.
        """
        # Normalize the raw text
        normalized_text = normalize_text(text)
        # Compute a SimHash of the document to avoid re-indexing near-duplicates
        simhash_val = self._compute_simhash(normalized_text)
        doc_obj, created = Document.objects.get_or_create(
            url_or_local_id=url,
            defaults={'title': url, 'lang': 'fa', 'simhash': simhash_val},
        )
        # If document exists and simhash matches, skip indexing
        if not created and doc_obj.simhash == simhash_val:
            return []
        doc_obj.simhash = simhash_val
        doc_obj.save()
        # Chunk the document
        chunks = self._chunk_document(normalized_text)
        # Compute embeddings and tokens
        embeddings = [self.embedder.encode(chunk) for chunk in chunks]
        tokens_list = [chunk.split() for chunk in chunks]
        # Create Chunk records in the database
        chunk_objs: List[Chunk] = []
        for idx, (chunk_text, tokens) in enumerate(zip(chunks, tokens_list)):
            chunk_obj = Chunk.objects.create(
                doc=doc_obj,
                chunk_idx=idx,
                text_norm=chunk_text,
            )
            chunk_objs.append(chunk_obj)
        # Add to vector and lexical stores
        ids = [chunk_obj.id for chunk_obj in chunk_objs]
        self.vector_store.add(embeddings, ids)
        self.lexical_store.add(tokens_list, ids)
        # Return indexed chunks for further processing (e.g. evidence linking)
        return [
            IndexedChunk(id=chunk_obj.id, chunk_obj=chunk_obj, embedding=emb.tolist(), tokens=tokens)
            for chunk_obj, emb, tokens in zip(chunk_objs, embeddings, tokens_list)
        ]
