"""The compiled book: its content in reading order, ready for any output format."""

from dataclasses import dataclass
from pathlib import Path

from bookc.project import BookProject
from bookc.quotation import curl_quotation_marks
from bookc.scenes import read_scene
from bookc.sections import Section, SectionKind
from bookc.text import Block

type Scene = tuple[Block, ...]


@dataclass(frozen=True)
class Front:
    title: str
    scenes: tuple[Scene, ...]


@dataclass(frozen=True)
class Part:
    title: str


@dataclass(frozen=True)
class Chapter:
    number: int
    title: str
    scenes: tuple[Scene, ...]

    @property
    def numbered_title(self) -> str:
        return f"{self.number}. {self.title}" if self.title else str(self.number)


type BookSection = Front | Part | Chapter


@dataclass(frozen=True)
class Book:
    title: str
    sections: tuple[BookSection, ...]
    author: str = ""
    language: str = ""


def compile_book(project: BookProject) -> Book:
    sections: list[BookSection] = []
    chapter_count = 0
    for section in project.sections:
        if section.kind is SectionKind.CHAPTER:
            chapter_count += 1
        sections.append(compile_section(section, chapter_count))
    return Book(
        curl_quotation_marks(project.title),
        tuple(sections),
        project.author,
        project.language,
    )


def compile_section(section: Section, chapter_number: int) -> BookSection:
    title = curl_quotation_marks(section.title)
    match section.kind:
        case SectionKind.FRONT:
            return Front(title, compile_scenes(section.scenes))
        case SectionKind.PART:
            return Part(title)
        case SectionKind.CHAPTER:
            return Chapter(chapter_number, title, compile_scenes(section.scenes))


def compile_scenes(scene_paths: tuple[Path, ...]) -> tuple[Scene, ...]:
    scenes = (read_scene(path) for path in scene_paths)
    return tuple(scene for scene in scenes if scene)
