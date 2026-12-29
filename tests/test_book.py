from bookc.book import Chapter, Front, Part, compile_book
from bookc.project import load_book_project
from bookc.text import Paragraph, Span

SCENE = (Paragraph((Span("Once upon a time."),)),)


def test_numbers_the_chapters_across_parts(book_directory, write_contents):
    write_contents(
        "  - {front: Prologue, path: 00-front/*}\n"
        "  - {part: One}\n"
        "  - {chapter: A, path: 01-chapters/ch-02/sc-001-river.md}\n"
        "  - {part: Two}\n"
        "  - {chapter: , path: 01-chapters/ch-04/*}"
    )

    book = compile_book(load_book_project(book_directory))

    assert book.title == "My Book"
    assert book.sections == (
        Front("Prologue", (SCENE,)),
        Part("One"),
        Chapter(1, "A", (SCENE,)),
        Part("Two"),
        Chapter(2, "", (SCENE,)),
    )


def test_leaves_out_headings_and_empty_scenes(book_directory, write_contents):
    chapter_directory = book_directory / "manuscript" / "01-chapters" / "ch-01"
    (chapter_directory / "sc-001-town.md").write_text("# Town\n\nOnce upon a time.")
    (chapter_directory / "sc-002-market.md").write_text("# To do\n<!-- write it -->")
    write_contents("  - {chapter: A, path: 01-chapters/ch-01/*}")

    book = compile_book(load_book_project(book_directory))

    assert book.sections == (Chapter(1, "A", (SCENE, SCENE)),)


def test_curls_the_quotation_marks_of_titles(book_directory, write_config):
    write_config(
        "title: Nora's Book\n"
        "contents:\n"
        "  - {part: 'The \"End\"'}\n"
        "  - {chapter: The Keeper's Door, path: 01-chapters/ch-04/*}"
    )

    book = compile_book(load_book_project(book_directory))

    assert book.title == "Nora’s Book"
    assert [section.title for section in book.sections] == [
        "The “End”",
        "The Keeper’s Door",
    ]
