from unittest.mock import patch

import pytest

from backend.app.models.document import Document
from backend.app.models.document_chunk import DocumentChunk
from backend.app.services.retrieval_service import RetrievalService


class FakeEmbeddingService:
    def generate_embedding(self, text: str) -> list[float]:
        return [0.1] * 768


def test_search_similar_chunks_returns_relevant_chunks(db_session):
    document = Document(
        original_filename="payment_terms.txt",
        file_hash="c" * 64,
        storage_path="/tmp/payment_terms.txt",
        mime_type="text/plain",
        file_size=100,
        processing_status="extracted",
    )

    db_session.add(document)
    db_session.flush()

    chunks = [
        DocumentChunk(
            document_id=document.id,
            chunk_index=0,
            content="Payment is due within 30 days.",
            embedding=[0.1] * 768,
        ),
        DocumentChunk(
            document_id=document.id,
            chunk_index=1,
            content="The supplier delivers goods every Monday.",
            embedding=[0.0] * 767 + [1.0],
        ),
    ]

    db_session.add_all(chunks)
    db_session.flush()

    with patch(
        "backend.app.services.retrieval_service.GeminiEmbeddingService",
        FakeEmbeddingService,
    ):
        service = RetrievalService()

        results = service.search_similar_chunks(
            db=db_session,
            query="When must the supplier be paid?",
            limit=1,
        )

    assert len(results) == 1
    assert results[0].content == "Payment is due within 30 days."


def test_search_similar_chunks_rejects_empty_query(db_session):
    with patch(
        "backend.app.services.retrieval_service.GeminiEmbeddingService",
        FakeEmbeddingService,
    ):
        service = RetrievalService()

        with pytest.raises(ValueError, match="Search query cannot be empty"):
            service.search_similar_chunks(
                db=db_session,
                query="   ",
            )


def test_search_similar_chunks_rejects_invalid_limit(db_session):
    with patch(
        "backend.app.services.retrieval_service.GeminiEmbeddingService",
        FakeEmbeddingService,
    ):
        service = RetrievalService()

        with pytest.raises(ValueError, match="Limit must be greater than zero"):
            service.search_similar_chunks(
                db=db_session,
                query="Payment terms",
                limit=0,
            )
