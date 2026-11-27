from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_db
from backend.app.models.document import Document
from backend.app.models.purchase_order import PurchaseOrder
from backend.app.schemas.purchase_order import (
    PurchaseOrderProcessResponse,
    PurchaseOrderResponse,
)
from backend.app.services.purchase_order_extraction_service import (
    PurchaseOrderExtractionError,
    extract_purchase_order,
)
from backend.app.services.purchase_order_persistence_service import (
    save_purchase_order,
)
from backend.app.services.purchase_order_validation_service import (
    PurchaseOrderValidationError,
)


router = APIRouter(
    prefix="/purchase-orders",
    tags=["Purchase Orders"],
)


@router.post(
    "/documents/{document_id}/process-purchase-order",
    response_model=PurchaseOrderProcessResponse,
)
def process_purchase_order(
    document_id: str,
    db: Session = Depends(get_db),
):
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    if document.mime_type != (
        "application/vnd.openxmlformats-officedocument."
        "spreadsheetml.sheet"
    ):
        raise HTTPException(
            status_code=400,
            detail="Document is not a supported Excel workbook.",
        )

    # Prevent processing a document twice.
    existing = db.scalar(
        select(PurchaseOrder).where(
            PurchaseOrder.document_id == document_id
        )
    )

    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="A purchase order has already been processed for this document.",
        )

    try:
        document.processing_status = "processing"
        db.commit()

        extracted_data = extract_purchase_order(
            document.storage_path
        )

        purchase_order = save_purchase_order(
            db=db,
            document_id=document.id,
            extracted_data=extracted_data,
        )

        document.processing_status = "processed"
        db.commit()

        return PurchaseOrderProcessResponse(
            purchase_order=purchase_order,
            message="Purchase order processed successfully.",
        )

    except FileNotFoundError as exc:
        db.rollback()
        document.processing_status = "extraction_failed"
        db.commit()

        raise HTTPException(
            status_code=404,
            detail="Stored purchase order file was not found.",
        ) from exc

    except (
        PurchaseOrderExtractionError,
        PurchaseOrderValidationError,
    ) as exc:
        db.rollback()
        document.processing_status = "extraction_failed"
        db.commit()

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except IntegrityError as exc:
        db.rollback()
        document.processing_status = "processing_failed"
        db.commit()

        raise HTTPException(
            status_code=409,
            detail="Purchase order could not be saved because of a database constraint.",
        ) from exc

    except Exception as exc:
        db.rollback()
        document.processing_status = "processing_failed"
        db.commit()

        raise HTTPException(
            status_code=500,
            detail="Unexpected error while processing purchase order.",
        ) from exc
