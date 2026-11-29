from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.app.models.document_chunk import DocumentChunk
from backend.app.services.document_chunking_service import (
    split_text_into_chunks,
)
from backend.app.services.embedding_service import GeminiEmbeddingService


def save_document_chunks(
    db: Session,
    document_id: str,
    text: str,
) -> int:
    """
    Split extracted document text, generate embeddings,
    and save chunks with their embeddings.
    """
    chunks = split_text_into_chunks(text)

    embedding_service = GeminiEmbeddingService()

    db.execute(
        delete(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )
    )

    for index, content in enumerate(chunks):
        embedding = embedding_service.generate_embedding(content)

        db.add(
            DocumentChunk(
                document_id=document_id,
                chunk_index=index,
                content=content,
                embedding=embedding,
            )
        )

    db.flush()
    return len(chunks)