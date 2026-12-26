import importlib.util
from pathlib import Path

import pytest
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

MODULE_PATH = Path(__file__).resolve().parent.parent / "document coverter.py"
spec = importlib.util.spec_from_file_location("document_converter", MODULE_PATH)
converter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(converter)


def make_pdf(path, pages):
    """Write a PDF with one page per item; None draws a shape and no text, like a scan."""
    pdf = canvas.Canvas(str(path), pagesize=letter)
    for text in pages:
        if text is None:
            pdf.rect(100, 100, 200, 200, fill=1)
        else:
            pdf.drawString(50, 700, text)
        pdf.showPage()
    pdf.save()


def test_pdf_without_text_raises_and_writes_nothing(tmp_path):
    pdf_path = tmp_path / "scan.pdf"
    docx_path = tmp_path / "scan.docx"
    make_pdf(pdf_path, [None, None])

    with pytest.raises(ValueError, match="No text found"):
        converter.pdf_to_word(str(pdf_path), str(docx_path))

    assert not docx_path.exists()


def test_text_pages_are_kept_when_some_pages_have_no_text(tmp_path):
    pdf_path = tmp_path / "mixed.pdf"
    docx_path = tmp_path / "mixed.docx"
    make_pdf(pdf_path, ["First page", None, "Last page"])

    converter.pdf_to_word(str(pdf_path), str(docx_path))

    paragraphs = [p.text for p in Document(str(docx_path)).paragraphs]
    assert paragraphs == ["First page", "Last page"]
