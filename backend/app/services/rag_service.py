from sqlalchemy.orm import Session

from backend.app.services.rag_answer_service import RAGAnswerService
from backend.app.services.retrieval_service import RetrievalService
from backend.app.models.document import Document

class RAGService:
    def __init__(self):
        self.retrieval_service = RetrievalService()
        self.answer_service = RAGAnswerService()

    def ask(
        self,
        db: Session,
        question: str,
        limit: int = 5,
        document_id: str | None = None,
    ) -> dict:
        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if document_id is not None:
            document = db.get(Document, document_id)

            if document is None:
                raise ValueError(
                    f"Document with ID '{document_id}' was not found."
                )

        chunks = self.retrieval_service.search_similar_chunks(
            db=db,
            query=question,
            limit=limit,
            document_id=document_id,
        )

        answer = self.answer_service.generate_answer(
            question=question,
            chunks=chunks,
        )

        sources = [
            {
                "document_id": chunk.document_id,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
            }
            for chunk in chunks
        ]

        return {
            "question": question,
            "answer": answer,
            "sources": sources,
        }
