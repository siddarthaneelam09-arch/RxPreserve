
import os
from pypdf import PdfReader
from io import BytesIO


def extract_text_from_pdf(file_path):
    """Extract text from a PDF file."""

    if not os.path.exists(file_path):
        raise FileNotFoundError("PDF file not found.")

    try:
        reader = PdfReader(file_path)
        pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                pages.append(f"Page {page_number}\n{text}")

        return "\n\n".join(pages)

    except Exception as error:
        raise ValueError(f"PDF extraction failed: {error}")


def extract_text_from_bytes(pdf_bytes):
    """Extract text from uploaded PDF bytes."""

    try:
        reader = PdfReader(BytesIO(pdf_bytes))
        pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                pages.append(f"Page {page_number}\n{text}")

        return "\n\n".join(pages)

    except Exception as error:
        raise ValueError(f"PDF extraction failed: {error}")


def extract_text_from_file(file_path):
    """Extract text based on document extension."""

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return extract_text_from_pdf(file_path)

    raise ValueError("Currently only PDF extraction is supported.")
