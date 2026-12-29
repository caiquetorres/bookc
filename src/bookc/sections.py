"""Interpretation of the `contents` entries as the sections of the book."""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

from bookc.errors import InvalidBookProjectError
from bookc.scenes import resolve_path, resolve_scene_list

PATH_KEY = "path"
SCENES_KEY = "scenes"


class SectionKind(StrEnum):
    FRONT = "front"
    PART = "part"
    CHAPTER = "chapter"


SECTION_KINDS = tuple(SectionKind)
ENTRY_KEYS = {*SECTION_KINDS, PATH_KEY, SCENES_KEY}


@dataclass(frozen=True)
class Section:
    kind: SectionKind
    title: str
    scenes: tuple[Path, ...]
    draft_scenes: tuple[Path, ...] = ()


def build_sections(root: Path, entries: tuple[Any, ...]) -> tuple[Section, ...]:
    """Build every section, reporting the problems of all the entries at once."""
    sections: list[Section] = []
    problems: list[str] = []
    for position, entry in enumerate(entries, start=1):
        try:
            sections.append(build_section(root, entry))
        except InvalidBookProjectError as error:
            label = describe_entry(position, entry)
            problems.extend(f"{label}: {problem}" for problem in error.problems)

    if problems:
        raise InvalidBookProjectError(problems)
    require_front_before_chapters(sections)
    return tuple(sections)


def build_section(root: Path, entry: Any) -> Section:
    kind = identify_kind(entry)
    require_known_keys(entry)
    title = entry[kind]
    require_title(kind, title)
    return Section(kind, title, resolve_section_scenes(root, kind, entry))


def identify_kind(entry: Any) -> SectionKind:
    kinds = [
        kind for kind in SECTION_KINDS if isinstance(entry, dict) and kind in entry
    ]
    if len(kinds) != 1:
        raise InvalidBookProjectError(
            [f"must have exactly one of: {', '.join(SECTION_KINDS)}."]
        )
    return kinds[0]


def require_known_keys(entry: dict[Any, Any]) -> None:
    unknown_keys = [key for key in entry if key not in ENTRY_KEYS]
    if unknown_keys:
        raise InvalidBookProjectError(f'unknown key "{key}".' for key in unknown_keys)


def require_title(kind: SectionKind, title: Any) -> None:
    if not isinstance(title, str):
        raise InvalidBookProjectError(["the title must be text."])
    if not title and kind is not SectionKind.CHAPTER:
        raise InvalidBookProjectError([f"a {kind} needs a title."])


def resolve_section_scenes(
    root: Path, kind: SectionKind, entry: dict[str, Any]
) -> tuple[Path, ...]:
    has_path = PATH_KEY in entry
    has_scenes = SCENES_KEY in entry
    if kind is SectionKind.PART:
        require_no_scenes(has_path or has_scenes)
        return ()
    if has_path == has_scenes:
        raise InvalidBookProjectError(
            [f'must have either "{PATH_KEY}" or "{SCENES_KEY}", and not both.']
        )
    if has_path:
        return resolve_path(root, entry[PATH_KEY])
    return resolve_scene_list(root, entry[SCENES_KEY])


def require_no_scenes(has_any_scenes: bool) -> None:
    if has_any_scenes:
        raise InvalidBookProjectError(
            ["a part has no scenes of its own; put them in a chapter below it."]
        )


def require_front_before_chapters(sections: list[Section]) -> None:
    has_seen_chapter = False
    for section in sections:
        if section.kind is SectionKind.CHAPTER:
            has_seen_chapter = True
        elif section.kind is SectionKind.FRONT and has_seen_chapter:
            raise InvalidBookProjectError(
                [f'front "{section.title}" must come before the chapters.']
            )


def describe_entry(position: int, entry: Any) -> str:
    """Name an entry by its title, or by its position when it has none."""
    if isinstance(entry, dict):
        for kind in SECTION_KINDS:
            title = entry.get(kind)
            if title and isinstance(title, str):
                return f'{kind} "{title}"'
    return f"contents item {position}"
