"""Resolution of the scene references in the config to Markdown files."""

from pathlib import Path
from typing import Any

from bookc.errors import InvalidBookProjectError
from bookc.markdown import UnclosedCommentError, has_draft_status, parse_markdown
from bookc.text import Block

SCENE_ENCODING = "utf-8-sig"  # UTF-8, with or without a byte order mark.
SCENE_SUFFIX = ".md"
WHOLE_FOLDER_SUFFIX = "/*"
WILDCARD = "*"
DRAFT_PREFIX = "_"
README_FILE_NAME = "README.md"


def resolve_path(root: Path, reference: Any) -> tuple[Path, ...]:
    """Resolve a `path` value: a whole folder (`ch-01/*`) or a single scene."""
    require_reference(reference)
    if reference.endswith(WHOLE_FOLDER_SUFFIX):
        return list_folder_scenes(root, reference.removesuffix(WHOLE_FOLDER_SUFFIX))
    return (resolve_scene(root, reference),)


def resolve_scene_list(root: Path, references: Any) -> tuple[Path, ...]:
    """Resolve a `scenes` value, reporting every scene that has a problem."""
    if not references or not isinstance(references, list):
        raise InvalidBookProjectError(["scenes must be a list of files."])

    scenes: list[Path] = []
    problems: list[str] = []
    for reference in references:
        try:
            scenes.append(resolve_scene(root, reference))
        except InvalidBookProjectError as error:
            problems.extend(error.problems)

    if problems:
        raise InvalidBookProjectError(problems)
    return tuple(scenes)


def list_folder_scenes(root: Path, folder_reference: str) -> tuple[Path, ...]:
    folder = root / folder_reference
    if not folder.is_dir():
        raise InvalidBookProjectError([f'folder "{folder_reference}" does not exist.'])

    scenes = sorted(
        path for path in folder.iterdir() if is_scene(path) and not is_note(path)
    )
    if not scenes:
        raise InvalidBookProjectError([f'folder "{folder_reference}" has no scenes.'])
    return tuple(scenes)


def resolve_scene(root: Path, reference: Any) -> Path:
    require_reference(reference)
    scene = root / reference
    if WILDCARD in reference:
        raise InvalidBookProjectError([describe_misused_wildcard(reference)])
    if scene.is_dir():
        raise InvalidBookProjectError([describe_folder_without_wildcard(reference)])
    if not scene.is_file():
        raise InvalidBookProjectError([f'file "{reference}" does not exist.'])
    if not is_scene(scene):
        raise InvalidBookProjectError([f'"{reference}" is not a {SCENE_SUFFIX} file.'])
    return scene


def require_reference(reference: Any) -> None:
    if not reference or not isinstance(reference, str):
        raise InvalidBookProjectError(["a scene must be the path of a file."])


def describe_misused_wildcard(reference: str) -> str:
    return (
        f'"{reference}" is not supported. '
        f'Use "path: folder{WHOLE_FOLDER_SUFFIX}" to include a whole folder, '
        'or list the files under "scenes".'
    )


def describe_folder_without_wildcard(reference: str) -> str:
    folder_reference = reference.rstrip("/")
    return (
        f'"{folder_reference}" is a folder. To include all its scenes, '
        f'use "path: {folder_reference}{WHOLE_FOLDER_SUFFIX}".'
    )


def is_marked_as_draft(scene: Path) -> bool:
    # Encoding problems are reported when the scene is read for the book.
    return has_draft_status(scene.read_text(SCENE_ENCODING, errors="replace"))


def read_scene(scene: Path) -> tuple[Block, ...]:
    try:
        return parse_markdown(scene.read_text(encoding=SCENE_ENCODING))
    except UnicodeDecodeError as error:
        raise InvalidBookProjectError(["is not UTF-8 text."]) from error
    except UnclosedCommentError as error:
        raise InvalidBookProjectError([f"{error}."]) from error


def find_unused_scenes(root: Path, used_scenes: set[Path]) -> tuple[Path, ...]:
    """Find the scenes that the author may have forgotten to include."""
    used_file_identities = {identify_file(scene) for scene in used_scenes}
    return tuple(
        path
        for path in sorted(root.rglob(f"*{SCENE_SUFFIX}"))
        if is_scene(path)
        and not is_note(path)
        and identify_file(path) not in used_file_identities
    )


def identify_file(path: Path) -> tuple[int, int]:
    """Identify a file regardless of the letter case or accents used in its path."""
    file_status = path.stat()
    return file_status.st_dev, file_status.st_ino


def is_scene(path: Path) -> bool:
    return path.suffix == SCENE_SUFFIX and path.is_file()


def is_note(path: Path) -> bool:
    """Tell if a file is for the author, by its name, and not a scene to include."""
    return path.name.startswith(DRAFT_PREFIX) or is_readme(path)


def is_readme(path: Path) -> bool:
    return path.name.lower() == README_FILE_NAME.lower()
