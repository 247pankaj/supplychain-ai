from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_db
from backend.app.schemas.reconciliation import ReconciliationResult
from backend.app.services.reconciliation_workflow_service import (
    reconcile_invoice,
    InvoiceNotFoundError,
    PurchaseOrderNotFoundError,
)

router = APIRouter(
    prefix="/reconciliation",
    tags=["Reconciliation"],
)


@router.post(
    "/invoices/{invoice_id}",
    response_model=ReconciliationResult,
)
def reconcile_invoice_endpoint(
    invoice_id: str,
    db: Session = Depends(get_db),
):
    try:
        return reconcile_invoice(db, invoice_id)

    except InvoiceNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except PurchaseOrderNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc
