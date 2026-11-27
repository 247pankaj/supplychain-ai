from pathlib import Path

import pymupdf


class PDFExtractionError(Exception):
    """Raised when text cannot be extracted from a PDF."""


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from every page of a PDF.

    Returns the combined text from all pages.
    """
    path = Path(file_path)

    if not path.exists():
        raise PDFExtractionError(f"PDF file not found: {path}")

    if path.suffix.lower() != ".pdf":
        raise PDFExtractionError("Only PDF files are supported.")

    try:
        with pymupdf.open(path) as pdf:
            if pdf.is_encrypted:
                raise PDFExtractionError("Encrypted PDFs are not supported.")

            pages = []

            for page_number, page in enumerate(pdf, start=1):
                page_text = page.get_text("text").strip()

                if page_text:
                    pages.append(
                        f"--- Page {page_number} ---\n{page_text}"
                    )

            extracted_text = "\n\n".join(pages)

            if not extracted_text.strip():
                raise PDFExtractionError(
                    "No extractable text found. "
                    "The PDF may contain scanned images."
                )

            return extracted_text

    except PDFExtractionError:
        raise
    except Exception as exc:
        raise PDFExtractionError(
            f"Failed to extract PDF text: {exc}"
        ) from exc
