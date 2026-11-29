from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from backend.app.services.rag_service import RAGService


@pytest.fixture
def service():
    with (
        patch("backend.app.services.rag_service.RetrievalService"),
        patch("backend.app.services.rag_service.RAGAnswerService"),
    ):
        instance = RAGService()
        yield instance


def test_ask_returns_answer_and_sources(service):
    chunks = [
        SimpleNamespace(
            document_id="doc-123",
            chunk_index=0,
            content="Invoice total: EUR 308.55.",
        )
    ]

    service.retrieval_service.search_similar_chunks.return_value = chunks
    service.answer_service.generate_answer.return_value = (
        "The invoice total is EUR 308.55."
    )

    db = MagicMock()

    result = service.ask(
        db=db,
        question="What is the invoice total?",
        limit=3,
        document_id=None,
    )

    assert result["question"] == "What is the invoice total?"
    assert result["answer"] == "The invoice total is EUR 308.55."
    assert len(result["sources"]) == 1
    assert result["sources"][0]["document_id"] == "doc-123"
    assert result["sources"][0]["content"] == "Invoice total: EUR 308.55."

    service.retrieval_service.search_similar_chunks.assert_called_once_with(
        db=db,
        query="What is the invoice total?",
        limit=3,
        document_id=None,
    )

    service.answer_service.generate_answer.assert_called_once_with(
        question="What is the invoice total?",
        chunks=chunks,
    )


def test_ask_returns_empty_sources_when_nothing_is_retrieved(service):
    service.retrieval_service.search_similar_chunks.return_value = []
    service.answer_service.generate_answer.return_value = (
        "I couldn't find relevant information in the uploaded documents."
    )

    result = service.ask(
        db=MagicMock(),
        question="What is the invoice total?",
    )

    assert result["answer"] == (
        "I couldn't find relevant information in the uploaded documents."
    )
    assert result["sources"] == []


def test_ask_rejects_empty_question(service):
    with pytest.raises(ValueError, match="Question cannot be empty"):
        service.ask(
            db=MagicMock(),
            question=" ",
        )

    service.retrieval_service.search_similar_chunks.assert_not_called()
    service.answer_service.generate_answer.assert_not_called()

def test_ask_accepts_existing_document_id(service):
    db = MagicMock()
    db.get.return_value = SimpleNamespace(id="doc-123")

    service.retrieval_service.search_similar_chunks.return_value = []
    service.answer_service.generate_answer.return_value = "Answer"

    service.ask(
        db=db,
        question="What is the invoice total?",
        document_id="doc-123",
    )

    db.get.assert_called_once()
    service.retrieval_service.search_similar_chunks.assert_called_once_with(
        db=db,
        query="What is the invoice total?",
        limit=5,
        document_id="doc-123",
    )

def test_ask_rejects_nonexistent_document_id(service):
    db = MagicMock()
    db.get.return_value = None

    with pytest.raises(ValueError, match="was not found"):
        service.ask(
            db=db,
            question="What is the invoice total?",
            document_id="missing-doc",
        )

    service.retrieval_service.search_similar_chunks.assert_not_called()
    service.answer_service.generate_answer.assert_not_called()