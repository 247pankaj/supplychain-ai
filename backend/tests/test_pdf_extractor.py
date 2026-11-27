import pytest
import pymupdf

from backend.app.services.pdf_extractor import (
    PDFExtractionError,
    extract_text_from_pdf,
)


def create_test_pdf(path, text="SupplyChain AI test document"):
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((72, 72), text)
        pdf.save(path)


def test_extract_text_from_pdf(tmp_path):
    pdf_path = tmp_path / "sample.pdf"
    create_test_pdf(pdf_path, "Invoice INV-1001")

    result = extract_text_from_pdf(str(pdf_path))

    assert "Invoice INV-1001" in result
    assert "Page 1" in result


def test_pdf_file_not_found():
    with pytest.raises(PDFExtractionError, match="not found"):
        extract_text_from_pdf("missing.pdf")


def test_non_pdf_file(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("Not a PDF")

    with pytest.raises(PDFExtractionError, match="Only PDF"):
        extract_text_from_pdf(str(file_path))


def test_pdf_without_extractable_text(tmp_path):
    pdf_path = tmp_path / "empty.pdf"

    with pymupdf.open() as pdf:
        pdf.new_page()
        pdf.save(pdf_path)

    with pytest.raises(PDFExtractionError, match="No extractable text"):
        extract_text_from_pdf(str(pdf_path))
