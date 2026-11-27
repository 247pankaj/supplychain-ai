from io import BytesIO
from pathlib import Path

import pymupdf
from openpyxl import load_workbook

from backend.app.models.document import Document


def extract_document_text(document: Document) -> str:
    path = Path(document.storage_path)

    if not path.exists():
        raise FileNotFoundError("Stored document file was not found.")

    if document.mime_type == "application/pdf":
        with pymupdf.open(path) as pdf:
            pages = []

            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text")
                pages.append(
                    f"--- Page {page_number} ---\n{text}"
                )

            return "\n\n".join(pages)

    if document.mime_type == (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    ):
        workbook = load_workbook(
            path,
            read_only=True,
            data_only=True,
        )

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

        workbook.close()
        return "\n".join(output)

    raise ValueError("Unsupported document format.")
