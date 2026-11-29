
import pymupdf
from pathlib import Path


def load_pdf(file_path: str):
    """Extract text from every page of a PDF."""

    pdf = pymupdf.open(file_path)

    documents = []

    for page_number, page in enumerate(pdf):
        text = page.get_text()

        if text.strip():
            documents.append({
                "page": page_number + 1,
                "text": text
            })

    pdf.close()

    return documents
