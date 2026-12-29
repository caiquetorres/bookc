"""Word counts of a book project."""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from bookc.book import BookSection, Chapter, Part, Scene, compile_book
from bookc.errors import InvalidBookProjectError
from bookc.project import BookProject
from bookc.scenes import read_scene
from bookc.text import Block, Paragraph, Quote, SceneBreak

# Text between spaces with a letter or a digit in it: a lone dash is not a word.
WORD_PATTERN = re.compile(r"\S*\w\S*")


@dataclass(frozen=True)
class SectionStatistics:
    title: str
    word_count: int
    draft_word_count: int
    has_text: bool = True


@dataclass(frozen=True)
class BookStatistics:
    sections: tuple[SectionStatistics, ...]
    unreadable_drafts: tuple[Path, ...]

    @property
    def word_count(self) -> int:
        return sum(section.word_count for section in self.sections)

    @property
    def draft_word_count(self) -> int:
        return sum(section.draft_word_count for section in self.sections)


def measure_book(project: BookProject) -> BookStatistics:
    drafts = {scene: read_draft(scene) for scene in project.draft_scenes}
    book = compile_book(project)
    sections = tuple(
        measure_section(
            book_section, [drafts[scene] or () for scene in section.draft_scenes]
        )
        for section, book_section in zip(project.sections, book.sections, strict=True)
    )
    unreadable_drafts = tuple(scene for scene, text in drafts.items() if text is None)
    return BookStatistics(sections, unreadable_drafts)


def read_draft(scene: Path) -> Scene | None:
    """Read a draft, or return `None` when it has errors: drafts are not checked."""
    try:
        return read_scene(scene)
    except InvalidBookProjectError:
        return None


def measure_section(section: BookSection, drafts: Iterable[Scene]) -> SectionStatistics:
    if isinstance(section, Part):
        return SectionStatistics(section.title, 0, 0, has_text=False)
    title = section.numbered_title if isinstance(section, Chapter) else section.title
    return SectionStatistics(
        title, count_scene_words(section.scenes), count_scene_words(drafts)
    )


def count_scene_words(scenes: Iterable[Scene]) -> int:
    return sum(count_words(block) for scene in scenes for block in scene)


def count_words(block: Block) -> int:
    match block:
        case Paragraph(spans):
            return len(WORD_PATTERN.findall("".join(span.text for span in spans)))
        case Quote(blocks):
            return sum(count_words(quoted_block) for quoted_block in blocks)
        case SceneBreak():
            return 0
