"""Command line interface."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from bookc.errors import InvalidBookProjectError, NotABookProjectError
from bookc.project import BookProject, load_book_project

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def main(arguments: Sequence[str] | None = None) -> int:
    options = build_parser().parse_args(arguments)
    return options.run_command(options)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bookc", description="A book compiler.")
    commands = parser.add_subparsers(required=True, metavar="command")

    check_parser = commands.add_parser("check", help="check if a book project is valid")
    check_parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path(),
        help="the book project (default: the current directory)",
    )
    check_parser.set_defaults(run_command=run_check)
    return parser


def run_check(options: argparse.Namespace) -> int:
    try:
        project = load_book_project(options.directory.resolve())
    except NotABookProjectError as error:
        print_error(str(error))
        return EXIT_FAILURE
    except InvalidBookProjectError as error:
        print_problems(error.problems)
        return EXIT_FAILURE

    print_unused_scenes(project)
    print_summary(project)
    return EXIT_SUCCESS


def print_problems(problems: Sequence[str]) -> None:
    print_error("Invalid book project:")
    for problem in problems:
        print_error(f"  - {problem}")


def print_unused_scenes(project: BookProject) -> None:
    for scene in project.unused_scenes:
        relative_path = scene.relative_to(project.root)
        print_error(f'Warning: "{relative_path}" is not part of the book.')


def print_summary(project: BookProject) -> None:
    print(f"Valid book project: {project.title}")
    print(f"  Chapters: {len(project.chapters)}")
    print(f"  Scenes: {len(project.scenes)}")


def print_error(message: str) -> None:
    print(message, file=sys.stderr)
