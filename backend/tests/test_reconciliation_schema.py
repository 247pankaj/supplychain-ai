from pydantic import ValidationError
import pytest

from backend.app.schemas.reconciliation import (
    ReconciliationDiscrepancy,
    ReconciliationResult,
)


def test_matched_reconciliation_result():
    result = ReconciliationResult(
        invoice_id="invoice-123",
        purchase_order_id="po-123",
        status="matched",
    )

    assert result.status == "matched"
    assert result.discrepancies == []


def test_mismatched_reconciliation_result():
    discrepancy = ReconciliationDiscrepancy(
        field="quantity",
        description="Quantity does not match.",
        invoice_value="120",
        purchase_order_value="100",
    )

    result = ReconciliationResult(
        invoice_id="invoice-123",
        purchase_order_id="po-123",
        status="mismatched",
        discrepancies=[discrepancy],
    )

    assert result.status == "mismatched"
    assert len(result.discrepancies) == 1
    assert result.discrepancies[0].invoice_value == "120"


def test_invalid_reconciliation_status():
    with pytest.raises(ValidationError):
        ReconciliationResult(
            invoice_id="invoice-123",
            purchase_order_id="po-123",
            status="invalid",
        )
