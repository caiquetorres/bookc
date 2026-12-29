import docx
import pytest
from docx.enum.text import WD_ALIGN_PARAGRAPH

from bookc.book import Book, Chapter, Front, Part
from bookc.outputs.docx import write_docx
from bookc.text import Paragraph, Quote, SceneBreak, Span


def paragraph(text: str) -> Paragraph:
    return Paragraph((Span(text),))


@pytest.fixture
def write_and_open(tmp_path):
    def write(book: Book):
        output_path = tmp_path / "book.docx"
        write_docx(book, output_path)
        return docx.Document(str(output_path))

    return write


def read_styled_text(document) -> list[tuple[str, str]]:
    return [(block.style.name, block.text) for block in document.paragraphs]


def test_writes_each_part_of_the_book_in_its_style(write_and_open):
    book = Book(
        "My Book",
        (
            Front("Prologue", ((paragraph("Before."),),)),
            Part("Part I"),
            Chapter(
                1,
                "In town",
                (
                    (
                        paragraph("Day."),
                        paragraph("Noon."),
                        Quote((paragraph("Dear Nora"), paragraph("Tom"))),
                        SceneBreak(),
                        paragraph("Night."),
                    ),
                    (paragraph("Next scene."),),
                ),
            ),
            Chapter(2, "", ()),
        ),
    )

    assert read_styled_text(write_and_open(book)) == [
        ("Title", "My Book"),
        ("Heading 2", "Prologue"),
        ("First Paragraph", "Before."),
        ("Heading 1", "Part I"),
        ("Heading 2", "1. In town"),
        ("First Paragraph", "Day."),
        ("Body Text", "Noon."),
        ("Quote", "Dear Nora"),
        ("Quote", "Tom"),
        ("Scene Break", "* * *"),
        ("First Paragraph", "Night."),
        ("Scene Break", "* * *"),
        ("First Paragraph", "Next scene."),
        ("Heading 2", "2"),
    ]


def test_uses_main_headings_for_chapters_without_parts(write_and_open):
    document = write_and_open(Book("My Book", (Chapter(1, "In town", ()),)))

    assert read_styled_text(document)[1] == ("Heading 1", "1. In town")


def test_writes_emphasis_and_strong(write_and_open):
    spans = (
        Span("A b "),
        Span("c", is_emphasized=True),
        Span("d", is_strong=True),
    )
    document = write_and_open(
        Book("My Book", (Chapter(1, "", ((Paragraph(spans),),)),))
    )

    runs = document.paragraphs[-1].runs
    assert [(run.text, run.italic, run.bold) for run in runs] == [
        ("A b ", None, None),
        ("c", True, None),
        ("d", None, True),
    ]


def test_leaves_out_characters_that_word_does_not_accept(write_and_open):
    book = Book("My\x0b Book", (Chapter(1, "", ((paragraph("One\x0c two."),),)),))

    document = write_and_open(book)

    assert document.paragraphs[0].text == "My Book"
    assert document.paragraphs[-1].text == "One two."


def test_sets_the_document_properties(write_and_open):
    properties = write_and_open(Book("My Book", ())).core_properties

    assert properties.title == "My Book"
    assert properties.author == ""
    assert properties.comments == ""


def test_writes_each_line_as_a_justified_paragraph(write_and_open):
    lines = Paragraph((Span("– Hello.\n– "), Span("Hi", is_emphasized=True), Span(".")))

    document = write_and_open(
        Book("My Book", (Chapter(1, "", ((paragraph("They said:"), lines),)),))
    )

    assert read_styled_text(document)[-2:] == [
        ("Body Text", "– Hello."),
        ("Body Text", "– Hi."),
    ]


@pytest.mark.parametrize("style_name", ["First Paragraph", "Body Text", "Quote"])
def test_text_is_justified_eb_garamond(write_and_open, style_name):
    style = write_and_open(Book("My Book", ())).styles[style_name]

    assert style.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY
    assert style.font.name == "EB Garamond"


def test_starts_parts_and_chapters_on_a_new_page(write_and_open):
    styles = write_and_open(Book("My Book", ())).styles

    assert styles["Heading 1"].paragraph_format.page_break_before
    assert styles["Heading 2"].paragraph_format.page_break_before


def test_uses_the_page_of_a_printed_book(write_and_open):
    (page_layout,) = write_and_open(Book("My Book", ())).sections

    assert round(page_layout.page_width.cm, 1) == 16
    assert round(page_layout.page_height.cm, 1) == 23


def test_numbers_every_page_but_the_first(write_and_open):
    (page_layout,) = write_and_open(Book("My Book", ())).sections

    assert page_layout.different_first_page_header_footer
    assert 'w:instr="PAGE"' in page_layout.footer._element.xml
    assert "PAGE" not in page_layout.first_page_footer._element.xml


@pytest.mark.parametrize(
    ("language", "expected_languages"), [("pt-BR", ["pt-BR"]), ("", [])]
)
def test_tells_word_the_language_of_the_book(
    write_and_open, language, expected_languages
):
    document = write_and_open(Book("My Book", (), language=language))

    languages = document.styles.element.xpath(".//w:lang/@w:val")
    assert languages == expected_languages
    assert document.core_properties.language == language
