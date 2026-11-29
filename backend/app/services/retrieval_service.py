from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.document_chunk import DocumentChunk
from backend.app.services.embedding_service import GeminiEmbeddingService


class RetrievalService:
    """Retrieve document chunks using vector similarity."""

    def __init__(self):
        self.embedding_service = GeminiEmbeddingService()

    def search_similar_chunks(
        self,
        db: Session,
        query: str,
        limit: int = 5,
        document_id: str | None = None,
    ) -> list[DocumentChunk]:
        """Find document chunks semantically similar to a query."""

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        query_embedding = self.embedding_service.generate_embedding(query)

        distance = DocumentChunk.embedding.cosine_distance(
            query_embedding
        )

        statement = select(DocumentChunk).where(
            DocumentChunk.embedding.is_not(None)
        )

        if document_id is not None:
            statement = statement.where(
                DocumentChunk.document_id == document_id
            )

        statement = (
            statement
            .order_by(distance)
            .limit(limit)
        )

        return list(db.scalars(statement).all())
