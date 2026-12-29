"""Loading and validation of a book project."""

from dataclasses import dataclass, replace
from pathlib import Path

from bookc.config import read_config
from bookc.errors import InvalidBookProjectError
from bookc.scenes import find_unused_scenes, is_marked_as_draft, read_scene
from bookc.sections import Section, SectionKind, build_sections


@dataclass(frozen=True)
class BookProject:
    title: str
    root: Path
    sections: tuple[Section, ...]
    draft_scenes: tuple[Path, ...]
    author: str
    language: str

    @property
    def chapters(self) -> tuple[Section, ...]:
        return tuple(
            section for section in self.sections if section.kind is SectionKind.CHAPTER
        )

    @property
    def scenes(self) -> tuple[Path, ...]:
        return list_scenes(self.sections)

    @property
    def unused_scenes(self) -> tuple[Path, ...]:
        return find_unused_scenes(self.root, {*self.scenes, *self.draft_scenes})


def load_book_project(project_directory: Path) -> BookProject:
    """Load a book project, or raise a `BookProjectError` saying what is wrong."""
    config = read_config(project_directory)
    root = project_directory / config.root
    if not root.is_dir():
        raise InvalidBookProjectError(
            [f'The root folder "{config.root}" does not exist.']
        )

    sections = build_sections(root, config.entries)
    draft_scenes = tuple(
        scene for scene in list_scenes(sections) if is_marked_as_draft(scene)
    )
    project = BookProject(
        title=config.title,
        root=root,
        sections=leave_out_scenes(sections, draft_scenes),
        draft_scenes=draft_scenes,
        author=config.author,
        language=config.language,
    )
    require_readable_scenes(project)
    return project


def list_scenes(sections: tuple[Section, ...]) -> tuple[Path, ...]:
    return tuple(scene for section in sections for scene in section.scenes)


def leave_out_scenes(
    sections: tuple[Section, ...], scenes_to_leave_out: tuple[Path, ...]
) -> tuple[Section, ...]:
    return tuple(
        replace(
            section,
            scenes=tuple(
                scene for scene in section.scenes if scene not in scenes_to_leave_out
            ),
        )
        for section in sections
    )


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
