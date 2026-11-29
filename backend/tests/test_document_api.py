from pathlib import Path
from unittest.mock import patch

from backend.app.models import Document, DocumentChunk
from backend.tests.conftest import TestingSessionLocal


class FakeEmbeddingService:
    def generate_embedding(self, text: str) -> list[float]:
        return [0.1] * 768


def test_upload_and_extract_pdf(client):
    sample_pdf = Path("sample_documents/sample_invoice.pdf")

    with sample_pdf.open("rb") as pdf_file:
        upload_response = client.post(
            "/documents/upload",
            files={
                "file": (
                    "sample_invoice.pdf",
                    pdf_file,
                    "application/pdf",
                )
            },
        )

    assert upload_response.status_code == 201
    document_id = upload_response.json()["id"]

    with patch(
        "backend.app.services.document_chunk_service.GeminiEmbeddingService",
        FakeEmbeddingService,
    ):
        extract_response = client.post(
            f"/documents/{document_id}/extract"
        )

    assert extract_response.status_code == 200

    result = extract_response.json()

    assert result["document_id"] == document_id
    assert result["filename"] == "sample_invoice.pdf"
    assert result["mime_type"] == "application/pdf"
    assert result["extraction_status"] == "completed"
    assert result["character_count"] > 0
    assert "Kaveri Distributors" in result["extracted_text"]
    assert result["truncated"] is False
    assert result["chunk_count"] > 0

    db = TestingSessionLocal()

    try:
        saved_document = db.get(Document, document_id)

        assert saved_document is not None
        assert saved_document.processing_status == "extracted"

        saved_chunks = (
            db.query(DocumentChunk)
            .filter(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
            .all()
        )

        assert len(saved_chunks) > 0
        assert saved_chunks[0].chunk_index == 0

        assert "Kaveri Distributors" in " ".join(
            chunk.content for chunk in saved_chunks
        )

        assert all(
            chunk.embedding is not None
            for chunk in saved_chunks
        )

        assert all(
            len(chunk.embedding) == 768
            for chunk in saved_chunks
        )

        assert all(
            chunk.embedding == [0.1] * 768
            for chunk in saved_chunks
        )

    finally:
        db.close()


def test_extract_missing_stored_file(client):
    sample_pdf = Path("sample_documents/sample_invoice.pdf")

    with sample_pdf.open("rb") as pdf_file:
        upload_response = client.post(
            "/documents/upload",
            files={
                "file": (
                    "sample_invoice.pdf",
                    pdf_file,
                    "application/pdf",
                )
            },
        )

    assert upload_response.status_code == 201
    document_id = upload_response.json()["id"]

    db = TestingSessionLocal()

    try:
        document = db.get(Document, document_id)
        assert document is not None

        stored_file = Path(document.storage_path)
        assert stored_file.exists()

        stored_file.unlink()

    finally:
        db.close()

    extract_response = client.post(
        f"/documents/{document_id}/extract"
    )

    assert extract_response.status_code == 404
    assert extract_response.json()["detail"] == (
        "Stored document file was not found."
    )

    db = TestingSessionLocal()

    try:
        document = db.get(Document, document_id)

        assert document is not None
        assert document.processing_status == "extraction_failed"

    finally:
        db.close()
