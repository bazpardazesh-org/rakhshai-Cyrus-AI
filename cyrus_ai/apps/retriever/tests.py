from django.test import TestCase
from unittest.mock import MagicMock, patch

from cyrus_ai.apps.storage.models import Document, Chunk
from cyrus_ai.apps.retriever.core import Retriever


class RetrieverQueryTests(TestCase):
    @patch("cyrus_ai.apps.retriever.core.LexicalStore")
    @patch("cyrus_ai.apps.retriever.core.VectorStore")
    @patch("cyrus_ai.apps.retriever.core.EmbeddingModel")
    def test_retrieve_uses_single_query(
        self, MockEmbedding, MockVector, MockLexical
    ) -> None:
        # Set up mocks for external components
        mock_embedder = MockEmbedding.return_value
        mock_embedder.encode.return_value = [0.0]
        mock_vector = MockVector.return_value
        mock_vector.search.return_value = ([], [])
        mock_lexical = MockLexical.return_value
        mock_lexical.search.return_value = ([], [])

        doc = Document.objects.create(url_or_local_id="doc1")
        chunks = [
            Chunk.objects.create(doc=doc, chunk_idx=0, text_norm="a"),
            Chunk.objects.create(doc=doc, chunk_idx=1, text_norm="b"),
            Chunk.objects.create(doc=doc, chunk_idx=2, text_norm="c"),
        ]

        fused_scores = {chunks[0].id: 0.9, chunks[1].id: 0.8, chunks[2].id: 0.1}

        retriever = Retriever(top_k=2)
        retriever._fuse_scores = MagicMock(return_value=fused_scores)

        with self.assertNumQueries(1):
            result = retriever.retrieve("question")

        self.assertEqual(
            [c.id for c, _ in result.evidence],
            [chunks[0].id, chunks[1].id],
        )
