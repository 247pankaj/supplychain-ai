from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_db
from backend.app.schemas.rag import RAGRequest, RAGResponse
from backend.app.services.rag_service import RAGService


router = APIRouter(prefix="/rag", tags=["RAG"])


@router.post("/ask", response_model=RAGResponse)
def ask_documents(
    request: RAGRequest,
    db: Session = Depends(get_db),
):
    try:
        rag_service = RAGService()

        result = rag_service.ask(
            db=db,
            question=request.question,
            limit=request.limit,
            document_id=request.document_id,
        )

        return RAGResponse(**result)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="RAG answer generation failed.",
        ) from exc
