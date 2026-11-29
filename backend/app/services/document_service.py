import hashlib
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.models.document import Document


UPLOAD_DIR = Path("uploads")
MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf": "application/pdf",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def calculate_sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def validate_file(filename: str, content: bytes) -> str:
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload PDF or XLSX files.",
        )

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 10 MB upload limit.",
        )

    if extension == ".pdf" and not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="The file content does not appear to be a valid PDF.",
        )

    if extension == ".xlsx" and not content.startswith(b"PK"):
        raise HTTPException(
            status_code=400,
            detail="The file content does not appear to be a valid XLSX file.",
        )

    return ALLOWED_EXTENSIONS[extension]


def save_document(
    db: Session,
    filename: str,
    content: bytes,
) -> Document:
    mime_type = validate_file(filename, content)
    file_hash = calculate_sha256(content)

    existing = db.scalar(
        select(Document).where(Document.file_hash == file_hash)
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "This document has already been uploaded.",
                "existing_document_id": existing.id,
            },
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    document_id = str(uuid4())
    extension = Path(filename).suffix.lower()
    stored_path = UPLOAD_DIR / f"{document_id}{extension}"

    stored_path.write_bytes(content)

    document = Document(
        id=document_id,
        original_filename=Path(filename).name,
        file_hash=file_hash,
        storage_path=str(stored_path),
        mime_type=mime_type,
        file_size=len(content),
        processing_status="uploaded",
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)
        return document

    except IntegrityError:
        db.rollback()
        stored_path.unlink(missing_ok=True)

        existing = db.scalar(
            select(Document).where(Document.file_hash == file_hash)
        )

        raise HTTPException(
            status_code=409,
            detail={
                "message": "This document has already been uploaded.",
                "existing_document_id": existing.id if existing else None,
            },
        ) from None

    except Exception:
        db.rollback()
        stored_path.unlink(missing_ok=True)
        raise
