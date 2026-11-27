import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_db
from backend.app.models.document import Document
from backend.app.schemas.invoice import (
    InvoiceListResponse,
    InvoiceProcessResponse,
    InvoiceResponse,
)
from backend.app.services.extraction_service import extract_document_text
from backend.app.services.invoice_extractor_factory import (
    get_invoice_extractor,
)
from backend.app.services.invoice_persistence_service import (
    save_invoice,
    get_invoice_by_id,
    get_invoice_by_document_id,
    get_all_invoices,
)
from backend.app.services.invoice_validation_service import validate_invoice
from backend.tests.test_invoice_extraction_service import extractor


router = APIRouter(tags=["Invoices"])
logger = logging.getLogger(__name__)


@router.post(
    "/documents/{document_id}/process-invoice",
    response_model=InvoiceProcessResponse,
)
def process_invoice(
    document_id: str,
    db: Session = Depends(get_db),
):
    # 1. Find the uploaded document.
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    # 2. This first version supports PDF invoices only.
    if document.mime_type != "application/pdf":
        raise HTTPException(
            status_code=422,
            detail="Invoice processing currently supports PDF files only.",
        )

    # 3. Prevent duplicate processing.
    existing_invoice = get_invoice_by_document_id(
        db,
        document_id,
    )

    if existing_invoice:
        raise HTTPException(
            status_code=409,
            detail="An invoice has already been processed for this document.",
        )

    try:
        # 4. Extract text from the PDF.
        extracted_text = extract_document_text(document)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text was found in the invoice PDF.",
            )

        # 5. Extract structured invoice fields.
        extractor = get_invoice_extractor()
        invoice_data = extractor.extract(extracted_text)

        # 6. Validate invoice calculations.
        validation_errors = validate_invoice(invoice_data)

        # 7. Save invoice and line items.
        saved_invoice = save_invoice(
            db=db,
            document_id=document_id,
            invoice_data=invoice_data,
        )

        # 8. Update document metadata and status.
        document.document_type = "invoice"
        document.supplier_name = invoice_data.supplier_name
        document.processing_status = (
            "needs_review" if validation_errors else "completed"
        )

        db.commit()
        db.refresh(saved_invoice)

        return InvoiceProcessResponse(
            invoice=InvoiceResponse.model_validate(saved_invoice),
            validation_errors=validation_errors,
            processing_status=document.processing_status,
            message=(
                "Invoice processed. Review the validation discrepancies."
                if validation_errors
                else "Invoice processed successfully."
            ),
        )

    except HTTPException:
        raise

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="Stored document file was not found.",
        ) from exc

    except (ValueError, TypeError) as exc:
        db.rollback()
        raise HTTPException(
            status_code=422,
            detail=f"Invoice extraction failed: {str(exc)}",
        ) from exc

    except Exception as exc:
        db.rollback()
        logger.exception("Unexpected error while processing invoice")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during invoice processing.",
        ) from exc


@router.get(
    "/invoices",
    response_model=InvoiceListResponse,
)
def list_invoices(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total, invoices = get_all_invoices(
        db=db,
        skip=skip,
        limit=limit,
    )

    return InvoiceListResponse(
        total=total,
        invoices=[
            InvoiceResponse.model_validate(invoice)
            for invoice in invoices
        ],
    )


@router.get(
    "/invoices/{invoice_id}",
    response_model=InvoiceResponse,
)
def get_invoice(
    invoice_id: str,
    db: Session = Depends(get_db),
):
    invoice = get_invoice_by_id(
        db=db,
        invoice_id=invoice_id,
    )

    if invoice is None:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found.",
        )

    return InvoiceResponse.model_validate(invoice)


@router.get(
    "/documents/{document_id}/invoice",
    response_model=InvoiceResponse,
)
def get_invoice_for_document(
    document_id: str,
    db: Session = Depends(get_db),
):
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    invoice = get_invoice_by_document_id(
        db=db,
        document_id=document_id,
    )

    if invoice is None:
        raise HTTPException(
            status_code=404,
            detail="No invoice has been processed for this document.",
        )

    return InvoiceResponse.model_validate(invoice)
