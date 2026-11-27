from pathlib import Path

from openpyxl import load_workbook

from backend.app.models.document import Document
from backend.app.services.pdf_extractor import extract_text_from_pdf


EXCEL_MIME_TYPE = (
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)


def extract_excel_text(file_path: str) -> str:
    """Extract text from all worksheets in an Excel workbook."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Excel file was not found.")

    workbook = load_workbook(
        path,
        read_only=True,
        data_only=True,
    )

    try:
        output = []

        for worksheet in workbook.worksheets:
            output.append(f"--- Sheet: {worksheet.title} ---")

            for row in worksheet.iter_rows(values_only=True):
                values = [
                    str(value) if value is not None else ""
                    for value in row
                ]

                if any(values):
                    output.append(" | ".join(values))

        return "\n".join(output)

    finally:
        workbook.close()


def extract_document_text(document: Document) -> str:
    """
    Extract text from a stored document based on its MIME type.
    """

    path = Path(document.storage_path)

    if not path.exists():
        raise FileNotFoundError("Stored document file was not found.")

    if document.mime_type == "application/pdf":
        return extract_text_from_pdf(str(path))

    if document.mime_type == EXCEL_MIME_TYPE:
        return extract_excel_text(str(path))

    raise ValueError(
        f"Unsupported document format: {document.mime_type}"
    )
