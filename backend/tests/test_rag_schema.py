import pytest
from pydantic import ValidationError

from backend.app.schemas.rag import (
    RAGRequest,
    RAGResponse,
    RAGSource,
)


def test_rag_request_valid_data():
    request = RAGRequest(
        question="What is the invoice total?",
        limit=5,
    )

    assert request.question == "What is the invoice total?"
    assert request.limit == 5


def test_rag_request_uses_default_limit():
    request = RAGRequest(question="Find the supplier name")

    assert request.limit == 5


def test_rag_request_rejects_empty_question():
    with pytest.raises(ValidationError):
        RAGRequest(question=" ")


@pytest.mark.parametrize("limit", [0, 21, -1])
def test_rag_request_rejects_invalid_limit(limit):
    with pytest.raises(ValidationError):
        RAGRequest(
            question="Find invoice details",
            limit=limit,
        )


def test_rag_response_valid_data():
    response = RAGResponse(
        question="What is the invoice total?",
        answer="EUR 308.55",
        sources=[
            RAGSource(
                document_id="doc-123",
                chunk_index=0,
                content="Invoice total: EUR 308.55.",
            )
        ],
    )

    assert response.answer == "EUR 308.55"
    assert len(response.sources) == 1
    assert response.sources[0].document_id == "doc-123"
