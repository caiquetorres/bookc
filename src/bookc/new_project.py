"""Creation of new book projects."""

import math
from importlib.metadata import version
from pathlib import Path

import yaml

from bookc.config import CONFIG_FILE_NAME, DEFAULT_ROOT, find_language_problems
from bookc.errors import InvalidBookProjectError, UnavailableDirectoryError
from bookc.scenes import README_FILE_NAME

FIRST_SCENE_PATH = Path(DEFAULT_ROOT, "ch-01", "sc-001-first-scene.md")
DOCUMENTED_FOLDER_NAMES = (DEFAULT_ROOT, "archive", "canon", "research", "sandbox")
EMPTY_FOLDER_PATHS = (
    Path("canon", "characters"),
    Path("sandbox", "experiments"),
    Path("sandbox", "inbox"),
    Path("sandbox", "outlines"),
    Path("sandbox", "scenes"),
)
KEPT_FOLDER_FILE_NAME = ".gitkeep"  # Git does not keep empty folders.
REVISION_WORKFLOW_PATH = Path(".github", "workflows", "revision.yml")
TEMPLATES_DIRECTORY = Path(__file__).parent / "templates"
REVISION_WORKFLOW_TEMPLATE_PATH = TEMPLATES_DIRECTORY / "revision.yml"
README_TEMPLATES_DIRECTORY = TEMPLATES_DIRECTORY / "readmes"
BOOKC_VERSION_PLACEHOLDER = "{bookc_version}"

CONTENTS = """\
# What goes into the book, in reading order.
# "front" is an unnumbered section, "part" groups chapters, and "*" is every scene in
# the folder, sorted by file name.
contents:
  # - front: Prologue
  #   path: 00-front/*

  # - part: Part I

  - chapter: Chapter title
    path: ch-01/*
"""

FIRST_SCENE = """\
<!-- Comments like this one stay out of the book. -->

Write your first scene here. A blank line starts a new paragraph.

- A line that starts with a dash is dialogue - like this one.
"""

GIT_IGNORE = "build/\n"


def create_book_project(
    directory: Path, title: str = "", author: str = "", language: str = ""
) -> None:
    """Create a project that can be built right away, in a new or empty directory."""
    language_problems = find_language_problems({"language": language})
    if language_problems:
        raise InvalidBookProjectError(language_problems)
    require_available_directory(directory)

    title = title.strip() or create_title(directory)
    write_new_file(
        directory / CONFIG_FILE_NAME, render_config(title, author.strip(), language)
    )
    write_new_file(directory / FIRST_SCENE_PATH, FIRST_SCENE)
    write_new_file(directory / ".gitignore", GIT_IGNORE)
    write_new_file(directory / REVISION_WORKFLOW_PATH, render_revision_workflow())
    write_folder_readmes(directory)
    create_empty_folders(directory)


def write_folder_readmes(directory: Path) -> None:
    """Explain in each main folder what it is for."""
    for folder_name in DOCUMENTED_FOLDER_NAMES:
        template_path = README_TEMPLATES_DIRECTORY / f"{folder_name}.md"
        write_new_file(
            directory / folder_name / README_FILE_NAME,
            template_path.read_text(encoding="utf-8"),
        )


def create_empty_folders(directory: Path) -> None:
    for folder_path in EMPTY_FOLDER_PATHS:
        write_new_file(directory / folder_path / KEPT_FOLDER_FILE_NAME, "")


def require_available_directory(directory: Path) -> None:
    if not directory.exists():
        return
    if not directory.is_dir():
        raise UnavailableDirectoryError(f'"{directory}" is a file.')
    if any(directory.iterdir()):
        raise UnavailableDirectoryError(
            f'"{directory}" is not empty. Choose a new or empty folder.'
        )


def create_title(directory: Path) -> str:
    """Turn a directory name such as `my-book` into `My book`."""
    words = directory.name.replace("-", " ").replace("_", " ").strip()
    return words[:1].upper() + words[1:] or "Untitled"


def render_config(title: str, author: str, language: str) -> str:
    settings = [
        render_setting("title", title),
        render_optional_setting("author", author, example="Jane Doe"),
        render_optional_setting("language", language, example="en"),
        render_setting("root", DEFAULT_ROOT),
    ]
    return f"{''.join(settings)}\n{CONTENTS}"


def render_optional_setting(name: str, value: str, example: str) -> str:
    """Render a setting, or a commented example of it when it has no value."""
    if value:
        return render_setting(name, value)
    return f"# {render_setting(name, example)}"


def render_setting(name: str, value: str) -> str:
    """Render a setting on one line, with quotes when YAML needs them."""
    return yaml.safe_dump({name: value}, allow_unicode=True, width=math.inf)


def render_revision_workflow() -> str:
    """Render the workflow with the version of bookc that creates the project."""
    template = REVISION_WORKFLOW_TEMPLATE_PATH.read_text(encoding="utf-8")
    return template.replace(BOOKC_VERSION_PLACEHOLDER, f"v{version('bookc')}")


def write_new_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as new_file:
        new_file.write(content)
