from unittest.mock import patch

from backend.app.models.document import Document
from backend.app.models.document_chunk import DocumentChunk
from backend.app.services.document_chunk_service import save_document_chunks

class FakeEmbeddingService:
    def generate_embedding(self, text: str) -> list[float]:
        return [0.1] * 768


def test_save_document_chunks(db_session):
    document = Document(
        original_filename="test_invoice.txt",
        file_hash="a" * 64,
        storage_path="/tmp/test_invoice.txt",
        mime_type="text/plain",
        file_size=100,
        processing_status="uploaded",
    )

    db_session.add(document)
    db_session.flush()

    document_id = document.id

    text = (
        "Invoice Number: INV-001\n\n"
        "Supplier: ABC Supplies\n\n"
        "Total Amount: EUR 1500.00"
    )

    with patch(
        "backend.app.services.document_chunk_service.GeminiEmbeddingService",
        FakeEmbeddingService,
    ):
        chunk_count = save_document_chunks(
            db=db_session,
            document_id=document_id,
            text=text,
        )

    saved_chunks = (
        db_session.query(DocumentChunk)
        .filter(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.chunk_index)
        .all()
    )

    assert chunk_count == len(saved_chunks)
    assert chunk_count > 0
    assert saved_chunks[0].chunk_index == 0
    assert "Invoice Number" in saved_chunks[0].content

    # Verify embeddings are stored correctly.
    assert all(chunk.embedding is not None for chunk in saved_chunks)
    assert all(len(chunk.embedding) == 768 for chunk in saved_chunks)
    assert all(
        chunk.embedding == [0.1] * 768
        for chunk in saved_chunks
    )


def test_save_document_chunks_replaces_existing_chunks(db_session):
    document = Document(
        original_filename="test_invoice.txt",
        file_hash="b" * 64,
        storage_path="/tmp/test_invoice.txt",
        mime_type="text/plain",
        file_size=100,
        processing_status="uploaded",
    )

    db_session.add(document)
    db_session.flush()

    with patch(
        "backend.app.services.document_chunk_service.GeminiEmbeddingService",
        FakeEmbeddingService,
    ):
        first_count = save_document_chunks(
            db=db_session,
            document_id=document.id,
            text="Original invoice content.",
        )

        second_count = save_document_chunks(
            db=db_session,
            document_id=document.id,
            text="Updated invoice content.",
        )

    saved_chunks = (
        db_session.query(DocumentChunk)
        .filter(DocumentChunk.document_id == document.id)
        .all()
    )

    assert first_count == 1
    assert second_count == 1
    assert len(saved_chunks) == 1
    assert saved_chunks[0].content == "Updated invoice content."
    assert saved_chunks[0].embedding == [0.1] * 768
