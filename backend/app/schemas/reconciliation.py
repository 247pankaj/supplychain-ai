from typing import Literal

from pydantic import BaseModel, Field


class ReconciliationDiscrepancy(BaseModel):
    field: str
    description: str

    invoice_value: str | None = None
    purchase_order_value: str | None = None


class ReconciliationResult(BaseModel):
    invoice_id: str
    purchase_order_id: str

    status: Literal["matched", "mismatched"]

    discrepancies: list[ReconciliationDiscrepancy] = Field(
        default_factory=list
    )
