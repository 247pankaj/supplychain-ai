from unittest.mock import patch

from types import SimpleNamespace


def test_retrieval_search_returns_chunks(client):
    fake_chunks = [
        SimpleNamespace(
            document_id="doc-123",
            chunk_index=0,
            content="Payment is due within 30 days.",
        ),
        SimpleNamespace(
            document_id="doc-456",
            chunk_index=2,
            content="Invoices must reference the purchase order.",
        ),
    ]

    with patch(
        "backend.app.api.retrieval.RetrievalService.search_similar_chunks",
        return_value=fake_chunks,
    ):
        response = client.post(
            "/retrieval/search",
            json={
                "query": "What are the payment terms?",
                "limit": 2,
            },
        )

    assert response.status_code == 200

    result = response.json()

    assert result["query"] == "What are the payment terms?"
    assert len(result["results"]) == 2
    assert result["results"][0]["document_id"] == "doc-123"
    assert result["results"][0]["content"] == (
        "Payment is due within 30 days."
    )


def test_retrieval_search_rejects_empty_query(client):
    response = client.post(
        "/retrieval/search",
        json={"query": "", "limit": 5},
    )

    assert response.status_code == 422


def test_retrieval_search_rejects_invalid_limit(client):
    response = client.post(
        "/retrieval/search",
        json={"query": "Payment terms", "limit": 0},
    )

    assert response.status_code == 422
