from backend.app.services.extraction_service import extract_document_text
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_db
from backend.app.models.document import Document
from backend.app.services.document_service import save_document
from backend.app.services.document_chunk_service import save_document_chunks

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    content = await file.read(10 * 1024 * 1024 + 1)

    try:
        document = save_document(
            db=db,
            filename=file.filename or "unknown",
            content=content,
        )

        return {
            "id": document.id,
            "filename": document.original_filename,
            "file_hash": document.file_hash,
            "mime_type": document.mime_type,
            "file_size": document.file_size,
            "processing_status": document.processing_status,
            "message": "Document uploaded successfully.",
        }

    finally:
        await file.close()


@router.get("")
def list_documents(db: Session = Depends(get_db)):
    documents = db.scalars(
        select(Document).order_by(Document.created_at.desc())
    ).all()

    return [
        {
            "id": document.id,
            "filename": document.original_filename,
            "document_type": document.document_type,
            "supplier_name": document.supplier_name,
            "file_size": document.file_size,
            "processing_status": document.processing_status,
            "created_at": document.created_at,
        }
        for document in documents
    ]


@router.get("/{document_id}")
def get_document(
    document_id: str,
    db: Session = Depends(get_db),
):
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return {
        "id": document.id,
        "filename": document.original_filename,
        "file_hash": document.file_hash,
        "document_type": document.document_type,
        "supplier_name": document.supplier_name,
        "mime_type": document.mime_type,
        "file_size": document.file_size,
        "processing_status": document.processing_status,
        "created_at": document.created_at,
    }


@router.post("/{document_id}/extract")
def extract_document(
    document_id: str,
    db: Session = Depends(get_db),
):
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    try:
        document.processing_status = "processing"
        db.commit()

        extracted_text = extract_document_text(document)

        chunk_count = save_document_chunks(
            db=db,
            document_id=document.id,
            text=extracted_text,
        )

        document.processing_status = "extracted"
        db.commit()

        truncated = len(extracted_text) > 20000
        returned_text = extracted_text[:20000]

        return {
            "document_id": document.id,
            "filename": document.original_filename,
            "mime_type": document.mime_type,
            "extraction_status": "completed",
            "character_count": len(extracted_text),
            "extracted_text": returned_text,
            "chunk_count": chunk_count,
            "truncated": truncated,
        }

    except FileNotFoundError as exc:
        db.rollback()
        document.processing_status = "extraction_failed"
        db.commit()

        raise HTTPException(
            status_code=404,
            detail="Stored document file was not found.",
        ) from exc

    except Exception as exc:
        db.rollback()
        document.processing_status = "extraction_failed"
        db.commit()

        raise HTTPException(
            status_code=422,
            detail="Could not extract text from this document.",
        ) from exc

