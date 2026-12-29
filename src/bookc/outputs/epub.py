"""EPUB 3 output.

An EPUB is a ZIP file with web pages, a package file that lists them, and a navigation
page with the table of contents.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from bookc.book import Book, BookSection, Chapter, Front, Part, Scene
from bookc.outputs.xml_text import escape_xml
from bookc.text import Block, Paragraph, Quote, SceneBreak, Span, split_lines

MEDIA_TYPE = "application/epub+zip"
UNDETERMINED_LANGUAGE = "und"
SCENE_BREAK = "* * *"

CONTENT_DIRECTORY = "EPUB"
PACKAGE_FILE_NAME = "package.opf"
NAVIGATION_FILE_NAME = "nav.xhtml"
STYLESHEET_FILE_NAME = "style.css"
TITLE_PAGE_FILE_NAME = "title.xhtml"

CONTAINER = f"""\
<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="{CONTENT_DIRECTORY}/{PACKAGE_FILE_NAME}"
      media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""

STYLESHEET = """\
body {
  font-family: Garamond, "EB Garamond", serif;
  line-height: 1.4;
}

h1 {
  margin: 3em 0 2em;
  text-align: center;
}

p {
  margin: 0;
  text-align: justify;
  text-indent: 1.2em;
  -webkit-hyphens: auto;
  hyphens: auto;
}

p.first, blockquote p {
  text-indent: 0;
}

blockquote {
  margin: 0.8em 2em;
}

p.scene-break {
  margin: 1.2em 0;
  text-align: center;
  text-indent: 0;
}

.title-page, .part {
  margin-top: 30%;
  text-align: center;
}

p.author {
  text-align: center;
  text-indent: 0;
}
"""


@dataclass(frozen=True)
class Page:
    file_name: str
    title: str
    body: str
    is_part: bool = False

    @property
    def identifier(self) -> str:
        return Path(self.file_name).stem


def write_epub(book: Book, output_path: Path) -> None:
    title_page = Page(TITLE_PAGE_FILE_NAME, book.title, render_title_page(book))
    section_pages = [
        create_section_page(position, section)
        for position, section in enumerate(book.sections, start=1)
    ]
    pages = [title_page, *section_pages]
    language = book.language or UNDETERMINED_LANGUAGE

    content_files = {
        PACKAGE_FILE_NAME: render_package(book, language, pages),
        NAVIGATION_FILE_NAME: render_navigation(book, language, section_pages),
        STYLESHEET_FILE_NAME: STYLESHEET,
    }
    for page in pages:
        content_files[page.file_name] = render_document(page.title, language, page.body)
    write_archive(content_files, output_path)


def write_archive(content_files: dict[str, str], output_path: Path) -> None:
    with ZipFile(output_path, "w", ZIP_DEFLATED) as archive:
        # Readers recognize an EPUB by this file: it must be the first, uncompressed.
        archive.writestr("mimetype", MEDIA_TYPE, ZIP_STORED)
        archive.writestr("META-INF/container.xml", CONTAINER)
        for file_name, content in content_files.items():
            archive.writestr(f"{CONTENT_DIRECTORY}/{file_name}", content)


def create_section_page(position: int, section: BookSection) -> Page:
    file_name = f"section-{position:03}.xhtml"
    match section:
        case Part(title):
            return Page(file_name, title, render_part(title), is_part=True)
        case Front(title, scenes):
            return Page(file_name, title, render_section(title, scenes))
        case Chapter():
            title = section.numbered_title
            return Page(file_name, title, render_section(title, section.scenes))


def render_document(title: str, language: str, body: str) -> str:
    return f"""\
<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"
  lang="{language}" xml:lang="{language}">
<head>
<title>{escape_xml(title)}</title>
<link rel="stylesheet" type="text/css" href="{STYLESHEET_FILE_NAME}"/>
</head>
<body>
{body}
</body>
</html>
"""


def render_title_page(book: Book) -> str:
    author = f'<p class="author">{escape_xml(book.author)}</p>\n' if book.author else ""
    return (
        f'<section class="title-page" epub:type="titlepage">\n'
        f"<h1>{escape_xml(book.title)}</h1>\n{author}</section>"
    )


def render_part(title: str) -> str:
    return (
        f'<section class="part" epub:type="part">\n'
        f"<h1>{escape_xml(title)}</h1>\n</section>"
    )


def render_section(title: str, scenes: Iterable[Scene]) -> str:
    scene_break = f"\n{render_scene_break()}\n"
    text = scene_break.join(render_scene(scene) for scene in scenes)
    return f"<section>\n<h1>{escape_xml(title)}</h1>\n{text}\n</section>"


def render_scene(scene: Scene) -> str:
    rendered_blocks: list[str] = []
    is_first_paragraph = True
    for block in scene:
        rendered_blocks.append(render_block(block, is_first_paragraph))
        is_first_paragraph = isinstance(block, SceneBreak)
    return "\n".join(rendered_blocks)


def render_block(block: Block, is_first_paragraph: bool = False) -> str:
    match block:
        case Paragraph(spans):
            return render_paragraph(spans, is_first_paragraph)
        case Quote(blocks):
            quoted_blocks = "\n".join(render_block(quoted) for quoted in blocks)
            return f"<blockquote>\n{quoted_blocks}\n</blockquote>"
        case SceneBreak():
            return render_scene_break()


def render_paragraph(spans: Iterable[Span], is_first_paragraph: bool) -> str:
    """Render each line as a paragraph, so that every line of dialogue is indented."""
    opening_tag = '<p class="first">' if is_first_paragraph else "<p>"
    return "\n".join(
        f"{opening_tag}{render_spans(line)}</p>" for line in split_lines(spans)
    )


def render_spans(spans: Iterable[Span]) -> str:
    return "".join(render_span(span) for span in spans)


def render_span(span: Span) -> str:
    text = escape_xml(span.text)
    if span.is_strong:
        text = f"<strong>{text}</strong>"
    if span.is_emphasized:
        text = f"<em>{text}</em>"
    return text


def render_scene_break() -> str:
    return f'<p class="scene-break">{SCENE_BREAK}</p>'


def render_navigation(book: Book, language: str, pages: Iterable[Page]) -> str:
    body = (
        f'<nav epub:type="toc">\n<h1>{escape_xml(book.title)}</h1>\n'
        f"<ol>\n{render_navigation_items(pages)}\n</ol>\n</nav>"
    )
    return render_document(book.title, language, body)


def render_navigation_items(pages: Iterable[Page]) -> str:
    """Render the pages below a part as a list inside the item of that part."""
    top_level_items: list[tuple[Page, list[Page]]] = []
    current_part_pages: list[Page] | None = None
    for page in pages:
        if page.is_part or current_part_pages is None:
            nested_pages: list[Page] = []
            top_level_items.append((page, nested_pages))
            current_part_pages = nested_pages if page.is_part else None
        else:
            current_part_pages.append(page)
    return "\n".join(
        render_navigation_item(page, nested_pages)
        for page, nested_pages in top_level_items
    )


def render_navigation_item(page: Page, nested_pages: Iterable[Page] = ()) -> str:
    link = f'<a href="{page.file_name}">{escape_xml(page.title)}</a>'
    nested_items = "\n".join(render_navigation_item(nested) for nested in nested_pages)
    nested_list = f"\n<ol>\n{nested_items}\n</ol>\n" if nested_items else ""
    return f"<li>{link}{nested_list}</li>"


def render_package(book: Book, language: str, pages: Iterable[Page]) -> str:
    pages = tuple(pages)
    author = (
        f"\n    <dc:creator>{escape_xml(book.author)}</dc:creator>"
        if book.author
        else ""
    )
    manifest_items = "\n".join(
        f'    <item id="{page.identifier}" href="{page.file_name}"'
        ' media-type="application/xhtml+xml"/>'
        for page in pages
    )
    reading_order = "\n".join(
        f'    <itemref idref="{page.identifier}"/>' for page in pages
    )
    return f"""\
<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0"
  unique-identifier="book-id" xml:lang="{language}">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="book-id">{create_identifier(book)}</dc:identifier>
    <dc:title>{escape_xml(book.title)}</dc:title>
    <dc:language>{language}</dc:language>{author}
    <meta property="dcterms:modified">{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}</meta>
  </metadata>
  <manifest>
    <item id="nav" href="{NAVIGATION_FILE_NAME}"
      media-type="application/xhtml+xml" properties="nav"/>
    <item id="style" href="{STYLESHEET_FILE_NAME}" media-type="text/css"/>
{manifest_items}
  </manifest>
  <spine>
{reading_order}
  </spine>
</package>
"""


def create_identifier(book: Book) -> str:
    """Create an identifier that stays the same in every build of the same book."""
    return f"urn:uuid:{uuid5(NAMESPACE_URL, f'bookc:{book.author}:{book.title}')}"
