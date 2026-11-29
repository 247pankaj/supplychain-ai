from unittest.mock import patch


def test_ask_documents_successfully(client):
    mock_result = {
        "question": "What is the invoice total?",
        "answer": "The invoice total is EUR 308.55.",
        "sources": [
            {
                "document_id": "doc-123",
                "chunk_index": 0,
                "content": "Invoice total: EUR 308.55.",
            }
        ],
    }

    with patch(
        "backend.app.api.rag.RAGService"
    ) as mock_service:
        mock_service.return_value.ask.return_value = mock_result

        response = client.post(
            "/rag/ask",
            json={
                "question": "What is the invoice total?",
                "limit": 5,
            },
        )

    assert response.status_code == 200
    assert response.json()["answer"] == (
        "The invoice total is EUR 308.55."
    )
    assert len(response.json()["sources"]) == 1


def test_ask_documents_rejects_empty_question(client):
    response = client.post(
        "/rag/ask",
        json={
            "question": " ",
            "limit": 5,
        },
    )

    assert response.status_code == 422


def test_ask_documents_rejects_invalid_limit(client):
    response = client.post(
        "/rag/ask",
        json={
            "question": "Find invoice details",
            "limit": 25,
        },
    )

    assert response.status_code == 422


def test_ask_documents_handles_service_error(client):
    with patch(
        "backend.app.api.rag.RAGService"
    ) as mock_service:
        mock_service.return_value.ask.side_effect = RuntimeError(
            "Gemini service unavailable"
        )

        response = client.post(
            "/rag/ask",
            json={
                "question": "What is the invoice total?",
            },
        )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "RAG answer generation failed."
    )
