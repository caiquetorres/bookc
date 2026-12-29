"""The formats a book can be written in."""

import re
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path

from bookc.book import Book
from bookc.outputs.docx import write_docx
from bookc.outputs.epub import write_epub
from bookc.outputs.pdf import write_pdf
from bookc.outputs.txt import write_txt

FALLBACK_FILE_NAME = "book"


class OutputFormat(StrEnum):
    """The value is both the name used in the command line and the file extension."""

    TXT = "txt"
    DOCX = "docx"
    EPUB = "epub"
    PDF = "pdf"


type WriteBook = Callable[[Book, Path], None]

WRITERS: dict[OutputFormat, WriteBook] = {
    OutputFormat.TXT: write_txt,
    OutputFormat.DOCX: write_docx,
    OutputFormat.EPUB: write_epub,
    OutputFormat.PDF: write_pdf,
}


def write_book(book: Book, output_format: OutputFormat, output_directory: Path) -> Path:
    """Write the book in the given format, and return the path of the new file."""
    output_directory.mkdir(parents=True, exist_ok=True)
    output_path = output_directory / f"{create_file_name(book.title)}.{output_format}"
    WRITERS[output_format](book, output_path)
    return output_path


def create_file_name(title: str) -> str:
    words = re.findall(r"\w+", title.lower())
    return "-".join(words) or FALLBACK_FILE_NAME
