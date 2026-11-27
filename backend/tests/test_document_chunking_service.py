import pytest

from backend.app.services.document_chunking_service import (
    split_text_into_chunks,
)


def test_split_text_into_chunks():
    result = split_text_into_chunks(
        "Hello world",
        chunk_size=5,
        overlap=1,
    )

    assert result == ["Hello", "world"]


def test_empty_text_returns_empty_list():
    assert split_text_into_chunks("") == []
    assert split_text_into_chunks("   ") == []


def test_text_smaller_than_chunk_size():
    result = split_text_into_chunks(
        "Hello",
        chunk_size=100,
        overlap=10,
    )

    assert result == ["Hello"]


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        split_text_into_chunks("Hello", chunk_size=0)


def test_invalid_overlap():
    with pytest.raises(ValueError):
        split_text_into_chunks("Hello", chunk_size=5, overlap=5)
