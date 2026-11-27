from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.app.models.document_chunk import DocumentChunk
from backend.app.services.document_chunking_service import (
    split_text_into_chunks,
)


def save_document_chunks(
    db: Session,
    document_id: str,
    text: str,
) -> int:
    """
    Split extracted document text and save its chunks.

    Existing chunks for the document are replaced.
    Returns the number of chunks saved.
    """

    chunks = split_text_into_chunks(text)

    db.execute(
        delete(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )
    )

    for index, content in enumerate(chunks):
        db.add(
            DocumentChunk(
                document_id=document_id,
                chunk_index=index,
                content=content,
            )
        )

    db.flush()

    return len(chunks)
