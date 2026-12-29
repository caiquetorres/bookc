"""PDF output, typeset by Typst with the layout in `pdf.typ`."""

import json
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

import typst

from bookc.book import Book, BookSection, Chapter, Front, Part, Scene
from bookc.outputs.xml_text import remove_invalid_characters
from bookc.text import Block, Paragraph, Quote, SceneBreak, Span, split_lines

LAYOUT_PATH = Path(__file__).with_name("pdf.typ")
FONTS_DIRECTORY = Path(__file__).parent.parent / "fonts"
MAIN_HEADING_LEVEL = 1
SECONDARY_HEADING_LEVEL = 2
REGION_LENGTH = 2

type JsonObject = dict[str, Any]


def write_pdf(book: Book, output_path: Path) -> None:
    pdf = typst.compile(
        LAYOUT_PATH,
        format="pdf",
        font_paths=[FONTS_DIRECTORY],
        sys_inputs={"book": json.dumps(describe_book(book))},
    )
    output_path.write_bytes(pdf)


def describe_book(book: Book) -> JsonObject:
    """Describe the book in the form that the layout reads."""
    language, region = split_language(book.language)
    has_parts = any(isinstance(section, Part) for section in book.sections)
    section_level = SECONDARY_HEADING_LEVEL if has_parts else MAIN_HEADING_LEVEL
    return {
        "title": remove_invalid_characters(book.title),
        "authors": [remove_invalid_characters(book.author)] if book.author else [],
        "language": language,
        "region": region,
        "sections": [
            describe_section(section, section_level) for section in book.sections
        ],
    }


def split_language(language_code: str) -> tuple[str | None, str | None]:
    """Split a code such as `pt-BR` into its language and its region."""
    language, *subtags = language_code.split("-")
    regions = [
        subtag.upper()
        for subtag in subtags
        if len(subtag) == REGION_LENGTH and subtag.isalpha()
    ]
    return language.lower() or None, regions[0] if regions else None


def describe_section(section: BookSection, section_level: int) -> JsonObject:
    match section:
        case Part(title):
            return describe_titled_blocks(title, MAIN_HEADING_LEVEL, [])
        case Front(title, scenes):
            return describe_titled_blocks(title, section_level, describe_scenes(scenes))
        case Chapter():
            return describe_titled_blocks(
                section.numbered_title, section_level, describe_scenes(section.scenes)
            )


def describe_titled_blocks(
    title: str, level: int, blocks: list[JsonObject]
) -> JsonObject:
    return {"title": remove_invalid_characters(title), "level": level, "blocks": blocks}


def describe_scenes(scenes: Iterable[Scene]) -> list[JsonObject]:
    blocks: list[JsonObject] = []
    for position, scene in enumerate(scenes):
        if position > 0:
            blocks.append(describe_scene_break())
        blocks.extend(describe_scene(scene))
    return blocks


def describe_scene(scene: Scene) -> Iterator[JsonObject]:
    """Describe a scene, with no indentation at its start and after its breaks."""
    is_indented = False
    for block in scene:
        yield from describe_block(block, is_indented)
        is_indented = not isinstance(block, SceneBreak)


def describe_block(block: Block, is_indented: bool) -> Iterator[JsonObject]:
    match block:
        case Paragraph(spans):
            for line in split_lines(spans):
                yield describe_line(line, is_indented)
        case Quote(blocks):
            quoted_blocks = [
                description
                for quoted_block in blocks
                for description in describe_block(quoted_block, is_indented=False)
            ]
            yield {"type": "quote", "blocks": quoted_blocks}
        case SceneBreak():
            yield describe_scene_break()


def describe_line(spans: Iterable[Span], is_indented: bool) -> JsonObject:
    return {
        "type": "paragraph",
        "is_indented": is_indented,
        "spans": [
            {
                "text": remove_invalid_characters(span.text),
                "is_emphasized": span.is_emphasized,
                "is_strong": span.is_strong,
            }
            for span in spans
        ],
    }


def describe_scene_break() -> JsonObject:
    return {"type": "scene_break"}
