from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from backend.app.services.rag_answer_service import RAGAnswerService


@pytest.fixture
def service():
    with patch(
        "backend.app.services.rag_answer_service.genai.Client"
    ) as mock_client:
        instance = RAGAnswerService()
        instance.client = mock_client.return_value
        yield instance


def test_generate_answer_successfully(service):
    chunks = [
        SimpleNamespace(
            content="Supplier: Kaveri Distributors. Invoice total: EUR 308.55."
        )
    ]

    mock_response = MagicMock()
    mock_response.text = "The invoice total is EUR 308.55."

    service.client.models.generate_content.return_value = mock_response

    answer = service.generate_answer(
        question="What is the invoice total?",
        chunks=chunks,
    )

    assert answer == "The invoice total is EUR 308.55."
    service.client.models.generate_content.assert_called_once()


def test_generate_answer_without_relevant_chunks(service):
    answer = service.generate_answer(
        question="What is the invoice total?",
        chunks=[],
    )

    assert answer == (
        "I couldn't find relevant information in the uploaded documents."
    )
    service.client.models.generate_content.assert_not_called()


def test_generate_answer_rejects_empty_question(service):
    with pytest.raises(ValueError, match="Question cannot be empty"):
        service.generate_answer(
            question=" ",
            chunks=[],
        )

    service.client.models.generate_content.assert_not_called()


def test_generate_answer_rejects_empty_gemini_response(service):
    chunks = [
        SimpleNamespace(content="Invoice total: EUR 308.55.")
    ]

    mock_response = MagicMock()
    mock_response.text = None

    service.client.models.generate_content.return_value = mock_response

    with pytest.raises(RuntimeError, match="Gemini returned an empty answer"):
        service.generate_answer(
            question="What is the invoice total?",
            chunks=chunks,
        )

def test_generate_answer_when_information_is_missing(service):
    chunks = [
        SimpleNamespace(
            content="Supplier: Kaveri Distributors. Invoice total: EUR 2200.00."
        )
    ]

    mock_response = MagicMock()
    mock_response.text = (
        "The provided document does not contain the supplier's "
        "bank account number."
    )

    service.client.models.generate_content.return_value = mock_response

    answer = service.generate_answer(
        question="What is the supplier's bank account number?",
        chunks=chunks,
    )

    assert "does not contain" in answer
    service.client.models.generate_content.assert_called_once()