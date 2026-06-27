"""
text_extractor.py
------------------
Extracts raw text from resume files (PDF, DOCX, TXT).
Keeps this module isolated so the parsing pipeline doesn't care
about the original file format.
"""

import os
import pdfplumber
from docx import Document


class TextExtractionError(Exception):
    """Raised when a file's text cannot be extracted."""
    pass


def extract_text(file_path: str) -> str:
    """
    Detects file type by extension and extracts plain text.

    Args:
        file_path: absolute or relative path to the resume file.

    Returns:
        Extracted text as a single string (pages/paragraphs joined
        by newlines, original line breaks preserved as much as possible).
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return _extract_from_pdf(file_path)
    elif ext == ".docx":
        return _extract_from_docx(file_path)
    elif ext == ".txt":
        return _extract_from_txt(file_path)
    else:
        raise TextExtractionError(f"Unsupported file type: {ext}")


def _extract_from_pdf(file_path: str) -> str:
    text_chunks = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text_chunks.append(page_text)
    except Exception as e:
        raise TextExtractionError(f"Failed to read PDF '{file_path}': {e}")

    text = "\n".join(text_chunks).strip()
    if not text:
        raise TextExtractionError(
            f"No extractable text found in PDF '{file_path}' "
            "(it may be a scanned/image-based resume)."
        )
    return text


def _extract_from_docx(file_path: str) -> str:
    try:
        doc = Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs]

        # Also pull text out of tables (some resumes use table layouts)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text)

        text = "\n".join(paragraphs).strip()
    except Exception as e:
        raise TextExtractionError(f"Failed to read DOCX '{file_path}': {e}")

    if not text:
        raise TextExtractionError(f"No extractable text found in DOCX '{file_path}'.")
    return text


def _extract_from_txt(file_path: str) -> str:
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read().strip()
    except Exception as e:
        raise TextExtractionError(f"Failed to read TXT '{file_path}': {e}")

    if not text:
        raise TextExtractionError(f"No extractable text found in TXT '{file_path}'.")
    return text
