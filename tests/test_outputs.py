import pytest

from bookc.book import Book, Chapter, Front, Part
from bookc.outputs import WRITERS, OutputFormat, create_file_name, write_book
from bookc.outputs.txt import render_book
from bookc.text import Paragraph, Quote, SceneBreak, Span


def paragraph(text: str) -> Paragraph:
    return Paragraph((Span(text),))


BOOK = Book(
    "The Café",
    (
        Front("Prologue", ((paragraph("Before."),),)),
        Part("Part I"),
        Chapter(
            1,
            "In town",
            (
                (
                    Paragraph(
                        (Span("A "), Span("warm", is_strong=True), Span(" day."))
                    ),
                    Quote((paragraph("Dear Nora,\ncome home."), paragraph("Tom"))),
                    SceneBreak(),
                    paragraph("Night."),
                ),
                (paragraph("Next scene."),),
            ),
        ),
        Chapter(2, "", ()),
    ),
)

BOOK_AS_TXT = """\
The Café
========


Prologue
--------

Before.


Part I
======


1. In town
----------

A warm day.

    Dear Nora,
    come home.

    Tom

* * *

Night.

* * *

Next scene.


2
-
"""


def test_renders_a_book_as_txt():
    assert render_book(BOOK) == BOOK_AS_TXT


def test_writes_the_book_named_after_its_title(tmp_path):
    output_path = write_book(BOOK, OutputFormat.TXT, tmp_path / "build")

    assert output_path == tmp_path / "build" / "the-café.txt"
    assert output_path.read_text(encoding="utf-8") == BOOK_AS_TXT


def test_every_format_has_a_writer():
    assert set(WRITERS) == set(OutputFormat)


@pytest.mark.parametrize(
    ("title", "file_name"),
    [
        ("The Lighthouse", "the-lighthouse"),
        ("Part 1: Who/What?", "part-1-who-what"),
        ("../..", "book"),
    ],
)
def test_creates_a_safe_file_name(title, file_name):
    assert create_file_name(title) == file_name
