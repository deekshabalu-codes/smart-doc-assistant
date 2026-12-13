"""Turns an uploaded file (or pasted text) into plain text for the AI."""

import io

from pypdf import PdfReader

SUPPORTED_EXTENSIONS = (".txt", ".md", ".pdf")

# Roughly 50,000 words. Longer documents are refused with a clear message
# instead of being cut off silently, so the user knows what happened.
MAX_CHARACTERS = 300_000


class DocumentError(ValueError):
    """A problem with the document that we can explain to the user."""


def clean_text(text: str) -> str:
    """Remove extra blank lines and spaces so the AI gets tidy input."""
    lines = [line.strip() for line in text.splitlines()]
    cleaned, blank_run = [], 0
    for line in lines:
        blank_run = blank_run + 1 if not line else 0
        if blank_run <= 1:  # keep at most one blank line in a row
            cleaned.append(line)
    return "\n".join(cleaned).strip()


def read_pdf(data: bytes) -> str:
    """Pull the text out of every page of a PDF."""
    reader = PdfReader(io.BytesIO(data))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages)


def load_document(filename: str, data: bytes) -> str:
    """Read an uploaded file and return its cleaned text.

    Raises DocumentError with a friendly message if something is wrong.
    """
    name = filename.lower()
    if not name.endswith(SUPPORTED_EXTENSIONS):
        raise DocumentError(
            f"'{filename}' isn't supported. Please upload a .txt, .md or .pdf file."
        )

    if name.endswith(".pdf"):
        try:
            text = read_pdf(data)
        except Exception as exc:  # pypdf raises several error types
            raise DocumentError(f"Couldn't read '{filename}' as a PDF.") from exc
    else:
        text = data.decode("utf-8", errors="replace")

    return validate_text(text)


def validate_text(text: str) -> str:
    """Clean the text and check it isn't empty or too long."""
    text = clean_text(text)
    if not text:
        raise DocumentError(
            "No text found. Upload a file or paste some text (a scanned PDF may hold only images)."
        )
    if len(text) > MAX_CHARACTERS:
        raise DocumentError(
            f"This document has {len(text):,} characters; the limit is "
            f"{MAX_CHARACTERS:,}. Please split it into smaller parts."
        )
    return text
