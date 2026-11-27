
import pytest
from openpyxl import Workbook
from unittest.mock import patch

from backend.app.services.extraction_service import (
    extract_document_text,
    extract_excel_text,
)


EXCEL_MIME_TYPE = (
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)


def create_test_workbook(path):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Purchase Orders"

    worksheet.append(["PO Number", "Product", "Quantity"])
    worksheet.append(["PO-1001", "Product A", 100])
    worksheet.append(["PO-1001", "Product B", 50])

    workbook.save(path)
    workbook.close()


def test_extract_excel_text(tmp_path):
    excel_path = tmp_path / "purchase_order.xlsx"
    create_test_workbook(excel_path)

    result = extract_excel_text(str(excel_path))

    assert "Purchase Orders" in result
    assert "PO Number" in result
    assert "PO-1001" in result
    assert "Product A" in result


def test_excel_file_not_found():
    with pytest.raises(FileNotFoundError):
        extract_excel_text("missing.xlsx")


def test_extract_document_text_from_excel(tmp_path):
    excel_path = tmp_path / "purchase_order.xlsx"
    excel_path.touch()

    document = type(
        "DocumentStub",
        (),
        {
            "storage_path": str(excel_path),
            "mime_type": EXCEL_MIME_TYPE,
        },
    )()

    with patch(
        "backend.app.services.extraction_service.extract_excel_text",
        return_value="PO-1001 | Product A | 100",
    ):
        result = extract_document_text(document)

    assert "PO-1001" in result


def test_unsupported_document_type(tmp_path):
    document_path = tmp_path / "document.txt"
    document_path.touch()

    document = type(
        "DocumentStub",
        (),
        {
            "storage_path": str(document_path),
            "mime_type": "text/plain",
        },
    )()

    with pytest.raises(ValueError, match="Unsupported document format"):
        extract_document_text(document)
