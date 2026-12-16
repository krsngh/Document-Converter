import importlib.util
from pathlib import Path

import pdfplumber
from docx import Document
from reportlab.lib.pagesizes import letter

MODULE_PATH = Path(__file__).resolve().parent.parent / "document coverter.py"
spec = importlib.util.spec_from_file_location("document_converter", MODULE_PATH)
converter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(converter)


def test_long_paragraph_stays_on_page(tmp_path):
    words = [f"word{i}" for i in range(400)]
    docx_path = tmp_path / "long.docx"
    pdf_path = tmp_path / "long.pdf"
    doc = Document()
    doc.add_paragraph(" ".join(words))
    doc.save(docx_path)

    converter.word_to_pdf(str(docx_path), str(pdf_path))

    page_width, _ = letter
    with pdfplumber.open(pdf_path) as pdf:
        chars = [c for page in pdf.pages for c in page.chars]
        text = " ".join(page.extract_text() or "" for page in pdf.pages)

    assert chars
    assert max(c["x1"] for c in chars) <= page_width - 50
    assert text.split() == words
