"""Tests for reading documents. These run without internet or an API key."""

import pytest

from src import document_loader
from src.document_loader import DocumentError, clean_text, load_document, validate_text


def test_reads_plain_text_file():
    assert load_document("notes.txt", b"Hello world") == "Hello world"


def test_reads_markdown_file():
    assert load_document("README.MD", b"# Title\nBody") == "# Title\nBody"


def test_clean_text_collapses_blank_lines_and_spaces():
    messy = "  First line  \n\n\n\n   Second line   \n"
    assert clean_text(messy) == "First line\n\nSecond line"


def test_rejects_unsupported_file_type():
    with pytest.raises(DocumentError, match="isn't supported"):
        load_document("photo.jpg", b"...")


def test_rejects_empty_text():
    with pytest.raises(DocumentError, match="No text found"):
        validate_text("   \n\n  ")


def test_rejects_text_that_is_too_long(monkeypatch):
    monkeypatch.setattr(document_loader, "MAX_CHARACTERS", 10)
    with pytest.raises(DocumentError, match="the limit is"):
        validate_text("This sentence is longer than ten characters.")


def test_reads_pdf_using_pdf_reader(monkeypatch):
    # Pretend the PDF has two pages, without needing a real PDF file.
    monkeypatch.setattr(document_loader, "read_pdf", lambda data: "Page one\n\nPage two")
    assert load_document("paper.pdf", b"%PDF-fake") == "Page one\n\nPage two"


def test_broken_pdf_gives_friendly_error():
    with pytest.raises(DocumentError, match="Couldn't read"):
        load_document("broken.pdf", b"this is not really a pdf")
