"""Plain text output."""

from collections.abc import Iterable
from pathlib import Path
from textwrap import indent

from bookc.book import Book, BookSection, Chapter, Front, Part, Scene
from bookc.text import Block, Paragraph, Quote, SceneBreak, Span

BLOCK_SEPARATOR = "\n\n"
SECTION_SEPARATOR = "\n\n\n"
SCENE_BREAK = "* * *"
QUOTE_INDENTATION = "    "
MAIN_TITLE_UNDERLINE = "="
SECTION_TITLE_UNDERLINE = "-"


def write_txt(book: Book, output_path: Path) -> None:
    output_path.write_text(render_book(book), encoding="utf-8")


def render_book(book: Book) -> str:
    title = underline(book.title, MAIN_TITLE_UNDERLINE)
    sections = (render_section(section) for section in book.sections)
    return SECTION_SEPARATOR.join([title, *sections]) + "\n"


def render_section(section: BookSection) -> str:
    match section:
        case Part(title):
            return underline(title, MAIN_TITLE_UNDERLINE)
        case Front(title, scenes):
            return render_section_with_scenes(title, scenes)
        case Chapter(number, title, scenes):
            return render_section_with_scenes(
                render_chapter_title(number, title), scenes
            )


def render_section_with_scenes(title: str, scenes: tuple[Scene, ...]) -> str:
    underlined_title = underline(title, SECTION_TITLE_UNDERLINE)
    if not scenes:
        return underlined_title
    return underlined_title + BLOCK_SEPARATOR + render_scenes(scenes)


def render_chapter_title(number: int, title: str) -> str:
    return f"{number}. {title}" if title else str(number)


def render_scenes(scenes: Iterable[Scene]) -> str:
    scene_separator = BLOCK_SEPARATOR + SCENE_BREAK + BLOCK_SEPARATOR
    return scene_separator.join(render_blocks(scene) for scene in scenes)


def render_blocks(blocks: Iterable[Block]) -> str:
    return BLOCK_SEPARATOR.join(render_block(block) for block in blocks)


def render_block(block: Block) -> str:
    match block:
        case Paragraph(spans):
            return render_spans(spans)
        case Quote(blocks):
            return indent(render_blocks(blocks), QUOTE_INDENTATION)
        case SceneBreak():
            return SCENE_BREAK


def render_spans(spans: Iterable[Span]) -> str:
    return "".join(span.text for span in spans)


def underline(title: str, character: str) -> str:
    return f"{title}\n{character * len(title)}"
