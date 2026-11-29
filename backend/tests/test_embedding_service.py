import pytest

from backend.app.services.embedding_service import (
    GeminiEmbeddingService,
)


def test_generate_embedding_returns_768_dimensions():
    service = GeminiEmbeddingService()

    embedding = service.generate_embedding(
        "Payment is due within 30 days."
    )

    assert len(embedding) == 768
    assert all(isinstance(value, float) for value in embedding)


def test_generate_embedding_rejects_empty_text():
    service = GeminiEmbeddingService()

    with pytest.raises(ValueError):
        service.generate_embedding("   ")