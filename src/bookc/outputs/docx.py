"""Word output."""

from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path

import docx
from docx.document import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.styles.style import ParagraphStyle

from bookc.book import Book, BookSection, Chapter, Front, Part, Scene
from bookc.outputs.xml_text import remove_invalid_characters
from bookc.text import Block, Paragraph, Quote, SceneBreak, Span, split_lines

TITLE_STYLE = "Title"
MAIN_HEADING_STYLE = "Heading 1"
SECONDARY_HEADING_STYLE = "Heading 2"
FIRST_PARAGRAPH_STYLE = "First Paragraph"
BODY_STYLE = "Body Text"
QUOTE_STYLE = "Quote"
SCENE_BREAK_STYLE = "Scene Break"
FOOTER_STYLE = "Footer"

SCENE_BREAK = "* * *"
FONT_NAME = "EB Garamond"
BLACK = RGBColor(0, 0, 0)
BODY_FONT_SIZE = Pt(12)
PAGE_NUMBER_FONT_SIZE = Pt(9)
BODY_LINE_SPACING = 1.15
BODY_INDENTATION = Cm(0.5)
PAGE_WIDTH = Cm(16)
PAGE_HEIGHT = Cm(23)
PAGE_MARGIN = Cm(2)
FOOTER_DISTANCE = Cm(1)


def write_docx(book: Book, output_path: Path) -> None:
    document = create_document(book)
    document.add_paragraph(remove_invalid_characters(book.title), TITLE_STYLE)
    heading_style = choose_section_heading_style(book)
    for section in book.sections:
        add_section(document, section, heading_style)
    document.save(str(output_path))


def create_document(book: Book) -> Document:
    document = docx.Document()
    set_properties(document, book)
    set_language(document, book.language)
    set_page_layout(document)
    define_styles(document)
    add_page_numbers(document)
    return document


def set_properties(document: Document, book: Book) -> None:
    """Replace the properties that come with the template of the library."""
    properties = document.core_properties
    properties.title = remove_invalid_characters(book.title)
    properties.author = remove_invalid_characters(book.author)
    properties.language = book.language
    properties.comments = ""
    properties.created = properties.modified = datetime.now(UTC)


def set_language(document: Document, language: str) -> None:
    """Set the language that Word uses to check the spelling.

    The template of the library is in American English. A book without a language has
    none here either, so that Word does not take its text for English.
    """
    (default_language,) = document.styles.element.iterfind(
        f"{qn('w:docDefaults')}//{qn('w:lang')}"
    )
    if language:
        default_language.set(qn("w:val"), language)
    else:
        default_language.getparent().remove(default_language)


def set_page_layout(document: Document) -> None:
    (page_layout,) = document.sections
    page_layout.page_width = PAGE_WIDTH
    page_layout.page_height = PAGE_HEIGHT
    page_layout.left_margin = page_layout.right_margin = PAGE_MARGIN
    page_layout.top_margin = page_layout.bottom_margin = PAGE_MARGIN
    page_layout.footer_distance = FOOTER_DISTANCE


def add_page_numbers(document: Document) -> None:
    """Number every page but the first, which has only the title of the book."""
    (page_layout,) = document.sections
    page_layout.different_first_page_header_footer = True

    page_number = OxmlElement("w:fldSimple")
    page_number.set(qn("w:instr"), "PAGE")
    (footer_paragraph,) = page_layout.footer.paragraphs
    footer_paragraph._p.append(page_number)


def define_styles(document: Document) -> None:
    define_title_style(document.styles[TITLE_STYLE])
    define_heading_style(document.styles[MAIN_HEADING_STYLE], Pt(20))
    define_heading_style(document.styles[SECONDARY_HEADING_STYLE], Pt(16))
    define_text_styles(document)
    define_footer_style(document.styles[FOOTER_STYLE])
    define_scene_break_style(add_style(document, SCENE_BREAK_STYLE))


def define_title_style(style: ParagraphStyle) -> None:
    set_font(style, Pt(28))
    remove_border(style)
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    style.paragraph_format.space_before = Pt(150)


def define_heading_style(style: ParagraphStyle, font_size: Pt) -> None:
    set_font(style, font_size)
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    style.paragraph_format.page_break_before = True
    style.paragraph_format.space_before = Pt(60)
    style.paragraph_format.space_after = Pt(30)


def define_text_styles(document: Document) -> None:
    first_paragraph_style = add_style(document, FIRST_PARAGRAPH_STYLE)
    body_style = document.styles[BODY_STYLE]
    quote_style = document.styles[QUOTE_STYLE]
    for style in (first_paragraph_style, body_style, quote_style):
        set_font(style, BODY_FONT_SIZE)
        style.font.italic = False
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        style.paragraph_format.line_spacing = BODY_LINE_SPACING
        style.paragraph_format.space_after = Pt(0)

    body_style.paragraph_format.first_line_indent = BODY_INDENTATION
    first_paragraph_style.next_paragraph_style = body_style
    quote_style.paragraph_format.left_indent = Cm(1)
    quote_style.paragraph_format.right_indent = Cm(1)
    quote_style.paragraph_format.space_before = Pt(8)
    quote_style.paragraph_format.space_after = Pt(8)
    ignore_space_between_paragraphs(quote_style)


def define_footer_style(style: ParagraphStyle) -> None:
    set_font(style, PAGE_NUMBER_FONT_SIZE)
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER


def define_scene_break_style(style: ParagraphStyle) -> None:
    set_font(style, BODY_FONT_SIZE)
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    style.paragraph_format.space_before = Pt(12)
    style.paragraph_format.space_after = Pt(12)
    style.paragraph_format.keep_with_next = True


def add_style(document: Document, name: str) -> ParagraphStyle:
    style = document.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    style.base_style = document.styles["Normal"]
    style.quick_style = True
    return style


def set_font(style: ParagraphStyle, size: Pt) -> None:
    style.font.name = FONT_NAME
    style.font.size = size
    style.font.color.rgb = BLACK
    # The fonts of the template theme would win over the name set above.
    fonts = style.element.rPr.rFonts
    for theme_attribute in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        fonts.attrib.pop(qn(f"w:{theme_attribute}"), None)


def remove_border(style: ParagraphStyle) -> None:
    paragraph_properties = style.element.get_or_add_pPr()
    for border in paragraph_properties.findall(qn("w:pBdr")):
        paragraph_properties.remove(border)


def ignore_space_between_paragraphs(style: ParagraphStyle) -> None:
    """Keep the space around a group of paragraphs of this style, but not inside it."""
    paragraph_properties = style.element.get_or_add_pPr()
    if paragraph_properties.find(qn("w:contextualSpacing")) is None:
        # Word requires the properties in a fixed order, with this one before these.
        paragraph_properties.insert_element_before(
            OxmlElement("w:contextualSpacing"), "w:jc", "w:outlineLvl"
        )


def choose_section_heading_style(book: Book) -> str:
    """Chapters go one level below the parts, when there are any."""
    has_parts = any(isinstance(section, Part) for section in book.sections)
    return SECONDARY_HEADING_STYLE if has_parts else MAIN_HEADING_STYLE


def add_section(document: Document, section: BookSection, heading_style: str) -> None:
    match section:
        case Part(title):
            document.add_paragraph(remove_invalid_characters(title), MAIN_HEADING_STYLE)
        case Front(title, scenes):
            document.add_paragraph(remove_invalid_characters(title), heading_style)
            add_scenes(document, scenes)
        case Chapter():
            document.add_paragraph(
                remove_invalid_characters(section.numbered_title), heading_style
            )
            add_scenes(document, section.scenes)


def add_scenes(document: Document, scenes: Iterable[Scene]) -> None:
    for position, scene in enumerate(scenes):
        if position > 0:
            add_scene_break(document)
        add_scene(document, scene)


def add_scene(document: Document, scene: Scene) -> None:
    text_style = FIRST_PARAGRAPH_STYLE
    for block in scene:
        add_block(document, block, text_style)
        is_break = isinstance(block, SceneBreak)
        text_style = FIRST_PARAGRAPH_STYLE if is_break else BODY_STYLE


def add_block(document: Document, block: Block, text_style: str) -> None:
    match block:
        case Paragraph(spans):
            add_lines(document, spans, text_style)
        case Quote(blocks):
            for quoted_block in blocks:
                add_block(document, quoted_block, QUOTE_STYLE)
        case SceneBreak():
            add_scene_break(document)


def add_lines(document: Document, spans: Iterable[Span], text_style: str) -> None:
    """Add each line as a paragraph.

    In justified text, Word stretches a line that ends in a line break.
    """
    for line in split_lines(spans):
        add_text(document, line, text_style)


def add_text(document: Document, spans: Iterable[Span], style: str) -> None:
    paragraph = document.add_paragraph(style=style)
    for span in spans:
        run = paragraph.add_run(remove_invalid_characters(span.text))
        # None, unlike False, lets the style decide.
        run.italic = span.is_emphasized or None
        run.bold = span.is_strong or None


def add_scene_break(document: Document) -> None:
    document.add_paragraph(SCENE_BREAK, SCENE_BREAK_STYLE)
