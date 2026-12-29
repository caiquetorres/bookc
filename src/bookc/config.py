"""Reading of the `bookc.yaml` config file."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from bookc.errors import InvalidBookProjectError, NotABookProjectError

CONFIG_FILE_NAME = "bookc.yaml"
DEFAULT_ROOT = "manuscript"
LANGUAGE_PATTERN = re.compile(r"[a-zA-Z]{2,3}(-[a-zA-Z0-9]{2,8})*")
UNQUOTED_COLON_PROBLEM = "mapping values are not allowed here"


class ConfigLoader(yaml.BaseLoader):
    """Keeps every value as text, so that `title: 1984` is a title.

    PyYAML silently keeps the last of two repeated keys. Here they are an error, because
    a forgotten `-` between two chapters would drop the first one from the book.
    """

    def construct_mapping(
        self, node: yaml.MappingNode, deep: bool = False
    ) -> dict[Any, Any]:
        reject_repeated_keys(node)
        return super().construct_mapping(node, deep)


def reject_repeated_keys(node: yaml.MappingNode) -> None:
    seen_keys: set[str] = set()
    for key_node, _ in node.value:
        if not isinstance(key_node, yaml.ScalarNode):
            continue
        if key_node.value in seen_keys:
            raise yaml.constructor.ConstructorError(
                problem=f'"{key_node.value}" is repeated; '
                'if this is a new item, start it with "- "',
                problem_mark=key_node.start_mark,
            )
        seen_keys.add(key_node.value)


@dataclass(frozen=True)
class BookConfig:
    """The settings as written by the author, before looking at the manuscript."""

    title: str
    root: str
    entries: tuple[Any, ...]
    author: str
    language: str


def read_config(project_directory: Path) -> BookConfig:
    config_path = project_directory / CONFIG_FILE_NAME
    if not config_path.is_file():
        raise NotABookProjectError(
            f'"{project_directory}" is not a book project: '
            f"it has no {CONFIG_FILE_NAME}."
        )
    return build_config(parse_yaml(config_path.read_bytes()))


def parse_yaml(yaml_source: bytes) -> Any:
    try:
        return yaml.load(yaml_source, Loader=ConfigLoader)
    except yaml.YAMLError as error:
        raise InvalidBookProjectError([describe_yaml_error(error)]) from error


def describe_yaml_error(error: yaml.YAMLError) -> str:
    if not isinstance(error, yaml.MarkedYAMLError) or error.problem_mark is None:
        return f"{CONFIG_FILE_NAME} is not valid YAML: {error}"

    line_number = error.problem_mark.line + 1
    description = (
        f"{CONFIG_FILE_NAME} is not valid YAML, at line {line_number}: {error.problem}."
    )
    if error.problem == UNQUOTED_COLON_PROBLEM:
        return f'{description} A title with ": " in it needs quotes around it.'
    return description


def build_config(settings: Any) -> BookConfig:
    if not isinstance(settings, dict):
        settings = {}

    problems = [
        *find_title_problems(settings),
        *find_author_problems(settings),
        *find_language_problems(settings),
        *find_root_problems(settings),
        *find_contents_problems(settings),
    ]
    if problems:
        raise InvalidBookProjectError(problems)

    return BookConfig(
        title=settings["title"],
        root=settings.get("root", DEFAULT_ROOT),
        entries=tuple(settings["contents"]),
        author=settings.get("author", ""),
        language=settings.get("language", ""),
    )


def find_title_problems(settings: dict[str, Any]) -> list[str]:
    if not settings.get("title"):
        return [f"{CONFIG_FILE_NAME} has no title."]
    if not isinstance(settings["title"], str):
        return ["The title must be text."]
    return []


def find_author_problems(settings: dict[str, Any]) -> list[str]:
    if not isinstance(settings.get("author", ""), str):
        return ["The author must be text."]
    return []


def find_language_problems(settings: dict[str, Any]) -> list[str]:
    language = settings.get("language", "")
    if language == "":
        return []
    if not isinstance(language, str) or not LANGUAGE_PATTERN.fullmatch(language):
        return ['The language must be a code, such as "en" or "pt-BR".']
    return []


def find_root_problems(settings: dict[str, Any]) -> list[str]:
    root = settings.get("root", DEFAULT_ROOT)
    if not root or not isinstance(root, str):
        return ["The root must be the path of a folder."]
    return []


def find_contents_problems(settings: dict[str, Any]) -> list[str]:
    if not settings.get("contents"):
        return [f"{CONFIG_FILE_NAME} has no contents."]
    if not isinstance(settings["contents"], list):
        return ["The contents must be a list."]
    return []
