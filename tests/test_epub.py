from xml.etree import ElementTree
from zipfile import ZIP_STORED, ZipFile

import pytest

from bookc.book import Book, Chapter, Front, Part
from bookc.outputs.epub import write_epub
from bookc.text import Paragraph, Quote, SceneBreak, Span

XHTML = "{http://www.w3.org/1999/xhtml}"
PACKAGE = "{http://www.idpf.org/2007/opf}"
METADATA = "{http://purl.org/dc/elements/1.1/}"


def paragraph(text: str) -> Paragraph:
    return Paragraph((Span(text),))


BOOK = Book(
    "Salt & <Light>",
    (
        Front("Prologue", ((paragraph("Before."),),)),
        Part("Part I"),
        Chapter(
            1,
            "In town",
            (
                (
                    Paragraph((Span("A & "), Span("b", True, True), Span("\x0c."))),
                    paragraph("– Hello.\n– Hi."),
                    Quote((paragraph("Dear Nora"),)),
                    SceneBreak(),
                    paragraph("Night."),
                ),
                (paragraph("Next scene."),),
            ),
        ),
        Part("Part II"),
        Chapter(2, "", ()),
    ),
    author="Jane Doe",
    language="en",
)


@pytest.fixture
def write_and_open(tmp_path):
    def write(book: Book) -> ZipFile:
        output_path = tmp_path / "book.epub"
        write_epub(book, output_path)
        return ZipFile(output_path)

    return write


def read_xml(epub: ZipFile, file_name: str) -> ElementTree.Element:
    return ElementTree.fromstring(epub.read(f"EPUB/{file_name}"))


def test_starts_with_the_uncompressed_media_type(write_and_open):
    epub = write_and_open(BOOK)
    first_file = epub.infolist()[0]

    assert first_file.filename == "mimetype"
    assert first_file.compress_type == ZIP_STORED
    assert epub.read("mimetype") == b"application/epub+zip"


def test_every_document_is_valid_xml(write_and_open):
    epub = write_and_open(BOOK)

    for file_name in epub.namelist():
        if file_name.endswith((".xml", ".opf", ".xhtml")):
            ElementTree.fromstring(epub.read(file_name))


def test_package_lists_every_file_in_reading_order(write_and_open):
    epub = write_and_open(BOOK)
    package = read_xml(epub, "package.opf")

    files = {
        item.get("id"): item.get("href") for item in package.iter(f"{PACKAGE}item")
    }
    assert {f"EPUB/{file_name}" for file_name in files.values()} == {
        name
        for name in epub.namelist()
        if name.startswith("EPUB/") and name != "EPUB/package.opf"
    }
    assert [files[item.get("idref")] for item in package.iter(f"{PACKAGE}itemref")] == [
        "title.xhtml",
        "section-001.xhtml",
        "section-002.xhtml",
        "section-003.xhtml",
        "section-004.xhtml",
        "section-005.xhtml",
    ]


def test_package_has_the_metadata(write_and_open):
    package = read_xml(write_and_open(BOOK), "package.opf")

    assert package.find(f".//{METADATA}title").text == "Salt & <Light>"
    assert package.find(f".//{METADATA}creator").text == "Jane Doe"
    assert package.find(f".//{METADATA}language").text == "en"


def test_author_and_language_are_optional(write_and_open):
    package = read_xml(write_and_open(Book("My Book", ())), "package.opf")

    assert package.find(f".//{METADATA}creator") is None
    assert package.find(f".//{METADATA}language").text == "und"


def test_keeps_the_identifier_between_builds(write_and_open):
    identifiers = {
        read_xml(write_and_open(BOOK), "package.opf")
        .find(f".//{METADATA}identifier")
        .text
        for _ in range(2)
    }

    assert len(identifiers) == 1


def test_navigation_nests_chapters_in_their_parts(write_and_open):
    navigation = read_xml(write_and_open(BOOK), "nav.xhtml")

    def read_items(items_list) -> list:
        return [
            (
                item.find(f"{XHTML}a").text,
                read_items(item.iterfind(f"{XHTML}ol/{XHTML}li")),
            )
            for item in items_list
        ]

    assert read_items(navigation.iterfind(f".//{XHTML}nav/{XHTML}ol/{XHTML}li")) == [
        ("Prologue", []),
        ("Part I", [("1. In town", [])]),
        ("Part II", [("2", [])]),
    ]


def test_writes_the_text_of_a_chapter(write_and_open):
    chapter = write_and_open(BOOK).read("EPUB/section-003.xhtml").decode()

    assert (
        """\
<section>
<h1>1. In town</h1>
<p class="first">A &amp; <em><strong>b</strong></em>.</p>
<p>– Hello.</p>
<p>– Hi.</p>
<blockquote>
<p>Dear Nora</p>
</blockquote>
<p class="scene-break">* * *</p>
<p class="first">Night.</p>
<p class="scene-break">* * *</p>
<p class="first">Next scene.</p>
</section>"""
        in chapter
    )
