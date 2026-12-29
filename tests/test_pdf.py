import pytest
from pypdf import PdfReader

from bookc.book import Book, Chapter, Front, Part
from bookc.outputs.pdf import split_language, write_pdf
from bookc.text import Paragraph, Quote, SceneBreak, Span

POINTS_PER_CENTIMETER = 72 / 2.54


def paragraph(text: str) -> Paragraph:
    return Paragraph((Span(text),))


BOOK = Book(
    "My Book",
    (
        Front("Prologue", ((paragraph("Before."),),)),
        Part("Part I"),
        Chapter(
            1,
            "In town",
            (
                (
                    Paragraph((Span("A "), Span("warm", True, True), Span(" day."))),
                    paragraph("– Hello.\n– Hi."),
                    Quote((paragraph("Dear Nora"),)),
                    SceneBreak(),
                    paragraph("Night."),
                ),
                (paragraph("Next scene."),),
            ),
        ),
        Chapter(2, "", ()),
    ),
    author="Jane Doe",
    language="en",
)


@pytest.fixture
def write_and_open(tmp_path):
    def write(book: Book) -> PdfReader:
        output_path = tmp_path / "book.pdf"
        write_pdf(book, output_path)
        return PdfReader(output_path)

    return write


def read_lines(pdf: PdfReader) -> list[list[str]]:
    return [page.extract_text().split("\n") for page in pdf.pages]


def test_starts_each_section_on_a_numbered_page(write_and_open):
    assert read_lines(write_and_open(BOOK)) == [
        ["My Book", "Jane Doe"],
        ["Prologue", "Before.", "2"],
        ["Part I", "3"],
        [
            "1. In town",
            "A warm day.",
            "– Hello.",
            "– Hi.",
            "Dear Nora",
            "* * *",
            "Night.",
            "* * *",
            "Next scene.",
            "4",
        ],
        ["2", "5"],
    ]


def test_uses_the_page_of_a_printed_book(write_and_open):
    page = write_and_open(BOOK).pages[0]

    assert round(float(page.mediabox.width) / POINTS_PER_CENTIMETER, 1) == 16
    assert round(float(page.mediabox.height) / POINTS_PER_CENTIMETER, 1) == 23


def test_has_metadata_and_nested_bookmarks(write_and_open):
    pdf = write_and_open(BOOK)

    assert pdf.metadata.title == "My Book"
    assert pdf.metadata.author == "Jane Doe"
    assert str(pdf.outline).count("/Title") == 4


def test_author_language_and_sections_are_optional(write_and_open):
    assert read_lines(write_and_open(Book("My Book", ()))) == [["My Book"]]


def test_does_not_take_the_text_for_markup(write_and_open):
    text = "#let x = 1 $y$ @z *a* _b_ \\ `c` // d"

    pdf = write_and_open(Book("#Title", (Chapter(1, "", ((paragraph(text),),)),)))

    assert read_lines(pdf) == [["#Title"], ["1", text, "2"]]


@pytest.mark.parametrize(
    ("language_code", "language", "region"),
    [
        ("", None, None),
        ("en", "en", None),
        ("pt-br", "pt", "BR"),
        ("zh-Hant-TW", "zh", "TW"),
        ("es-419", "es", None),
    ],
)
def test_splits_the_language(language_code, language, region):
    assert split_language(language_code) == (language, region)


def test_uses_only_the_font_that_comes_with_bookc(write_and_open):
    font_names = {
        font.get_object()["/BaseFont"]
        for page in write_and_open(BOOK).pages
        for font in page["/Resources"]["/Font"].values()
    }

    assert font_names
    assert all("EBGaramond" in font_name for font_name in font_names)
