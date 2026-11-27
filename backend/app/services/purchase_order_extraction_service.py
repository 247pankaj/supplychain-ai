from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from openpyxl import load_workbook

from backend.app.schemas.purchase_order import (
    PurchaseOrderExtraction,
)
from backend.app.services.purchase_order_validation_service import (
    validate_purchase_order,
)


class PurchaseOrderExtractionError(Exception):
    """Raised when a purchase order cannot be extracted."""


def _to_decimal(value, field_name: str) -> Decimal:
    """Convert an Excel cell value into Decimal."""
    try:
        if value is None:
            raise ValueError(f"Missing {field_name}.")

        # Excel may store numbers as int, float or strings.
        return Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError) as exc:
        raise PurchaseOrderExtractionError(
            f"Invalid or missing value for {field_name}: {value}"
        ) from exc


def _to_date(value) -> date | None:
    """Convert an Excel date value into a Python date."""
    if value is None:
        return None

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if isinstance(value, str):
        try:
            return datetime.strptime(
                value.strip(), "%d %B %Y"
            ).date()
        except ValueError as exc:
            raise PurchaseOrderExtractionError(
                f"Unsupported order date: {value}"
            ) from exc

    raise PurchaseOrderExtractionError(
        f"Unsupported order date value: {value}"
    )


def extract_purchase_order(
    file_path: str,
) -> PurchaseOrderExtraction:
    """Extract structured purchase order data from an Excel workbook."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Purchase order file was not found.")

    if path.suffix.lower() != ".xlsx":
        raise PurchaseOrderExtractionError(
            "Only .xlsx purchase order files are supported."
        )

    workbook = load_workbook(
        path,
        read_only=True,
        data_only=True,
    )

    try:
        worksheet = workbook.active

        # Read all non-empty cells into a simple row structure.
        rows = list(worksheet.iter_rows(values_only=True))

        metadata = {}
        header_row_index = None
        column_indexes = {}

        # Find metadata and the line-item header row.
        for row_index, row in enumerate(rows):
            values = [
                str(value).strip() if value is not None else ""
                for value in row
            ]

            for index in range(len(values) - 1):
                key = values[index].casefold()
                value = values[index + 1]

                if key in {
                    "po number",
                    "supplier",
                    "order date",
                    "currency",
                }:
                    metadata[key] = value

            normalized = [
                value.casefold() for value in values
            ]

            required_headers = {
                "description",
                "quantity",
                "unit price",
                "line total",
            }

            if required_headers.issubset(set(normalized)):
                header_row_index = row_index
                column_indexes = {
                    name: normalized.index(name)
                    for name in required_headers
                }
                break

        if header_row_index is None:
            raise PurchaseOrderExtractionError(
                "Could not find the purchase order line-item headers."
            )

        # Extract line items below the header.
        line_items = []

        for row in rows[header_row_index + 1:]:
            description_index = column_indexes["description"]
            quantity_index = column_indexes["quantity"]
            unit_price_index = column_indexes["unit price"]
            line_total_index = column_indexes["line total"]

            description = row[description_index]

            if description is None:
                continue

            if str(description).strip().casefold() == "total":
                break

            quantity = _to_decimal(
                row[quantity_index], "quantity"
            )
            unit_price = _to_decimal(
                row[unit_price_index], "unit price"
            )
            line_total = _to_decimal(
                row[line_total_index], "line total"
            )

            line_items.append({
                "line_number": len(line_items) + 1,
                "description": str(description).strip(),
                "quantity": quantity,
                "unit_price": unit_price,
                "line_total": line_total,
            })

        # Find the overall total in the row labelled "Total".
        total_amount = None

        for row in rows[header_row_index + 1:]:
            if (
                row[0] is not None
                and str(row[0]).strip().casefold() == "total"
            ):
                total_amount = _to_decimal(
                    row[-1], "total amount"
                )
                break

        if total_amount is None:
            raise PurchaseOrderExtractionError(
                "Purchase order total amount was not found."
            )

        try:
            purchase_order = PurchaseOrderExtraction(
                po_number=metadata.get("po number"),
                supplier_name=metadata.get("supplier"),
                order_date=_to_date(metadata.get("order date")),
                currency=str(metadata.get("currency", "")).strip().upper(),
                total_amount=total_amount,
                line_items=line_items,
            )
        except Exception as exc:
            raise PurchaseOrderExtractionError(
                f"Extracted purchase order data is invalid: {exc}"
            ) from exc

        validate_purchase_order(purchase_order)

        return purchase_order

    finally:
        workbook.close()
