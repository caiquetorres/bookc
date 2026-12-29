"""Loading and validation of a book project."""

from dataclasses import dataclass
from pathlib import Path

from bookc.config import read_config
from bookc.errors import InvalidBookProjectError
from bookc.scenes import find_unused_scenes, read_scene
from bookc.sections import Section, SectionKind, build_sections


@dataclass(frozen=True)
class BookProject:
    title: str
    root: Path
    sections: tuple[Section, ...]

    @property
    def chapters(self) -> tuple[Section, ...]:
        return tuple(
            section for section in self.sections if section.kind is SectionKind.CHAPTER
        )

    @property
    def scenes(self) -> tuple[Path, ...]:
        return tuple(scene for section in self.sections for scene in section.scenes)

    @property
    def unused_scenes(self) -> tuple[Path, ...]:
        return find_unused_scenes(self.root, set(self.scenes))


def load_book_project(project_directory: Path) -> BookProject:
    """Load a book project, or raise a `BookProjectError` saying what is wrong."""
    config = read_config(project_directory)
    root = project_directory / config.root
    if not root.is_dir():
        raise InvalidBookProjectError(
            [f'The root folder "{config.root}" does not exist.']
        )
    project = BookProject(config.title, root, build_sections(root, config.entries))
    require_readable_scenes(project)
    return project


def require_readable_scenes(project: BookProject) -> None:
    problems: list[str] = []
    for scene in project.scenes:
        try:
            read_scene(scene)
        except InvalidBookProjectError as error:
            label = f'"{scene.relative_to(project.root)}"'
            problems.extend(f"{label}: {problem}" for problem in error.problems)

    if problems:
        raise InvalidBookProjectError(problems)
