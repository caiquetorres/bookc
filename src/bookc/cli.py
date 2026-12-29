"""Command line interface."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from bookc.book import compile_book
from bookc.errors import InvalidBookProjectError, NotABookProjectError
from bookc.outputs import OutputFormat, write_book
from bookc.project import BookProject, load_book_project

EXIT_SUCCESS = 0
EXIT_FAILURE = 1
BUILD_DIRECTORY_NAME = "build"


def main(arguments: Sequence[str] | None = None) -> int:
    options = create_argument_parser().parse_args(arguments)
    try:
        options.run_command(options)
    except NotABookProjectError as error:
        print_error(str(error))
        return EXIT_FAILURE
    except InvalidBookProjectError as error:
        print_problems(error.problems)
        return EXIT_FAILURE
    except OSError as error:
        print_error(f"Could not read or write the book: {error}")
        return EXIT_FAILURE
    return EXIT_SUCCESS


def create_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bookc", description="A book compiler.")
    commands = parser.add_subparsers(required=True, metavar="command")

    check_parser = commands.add_parser("check", help="check if a book project is valid")
    add_directory_argument(check_parser)
    check_parser.set_defaults(run_command=run_check)

    build_command_parser = commands.add_parser("build", help="build the book")
    add_directory_argument(build_command_parser)
    add_format_option(build_command_parser)
    build_command_parser.set_defaults(run_command=run_build)
    return parser


def add_directory_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path(),
        help="the book project (default: the current directory)",
    )


def add_format_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "-f",
        "--format",
        required=True,
        choices=[str(output_format) for output_format in OutputFormat],
        help="the format of the book",
    )


def run_check(options: argparse.Namespace) -> None:
    project = load_book_project(options.directory.resolve())
    print_warnings(project)
    print_summary(project)


def run_build(options: argparse.Namespace) -> None:
    project_directory = options.directory.resolve()
    project = load_book_project(project_directory)
    print_warnings(project)

    output_path = write_book(
        compile_book(project),
        OutputFormat(options.format),
        project_directory / BUILD_DIRECTORY_NAME,
    )
    print(f"Book written to {output_path}")


def print_problems(problems: Sequence[str]) -> None:
    print_error("Invalid book project:")
    for problem in problems:
        print_error(f"  - {problem}")


def print_warnings(project: BookProject) -> None:
    for scene in project.draft_scenes:
        print_warning(project, scene, "is a draft, and is left out of the book")
    for scene in project.unused_scenes:
        print_warning(project, scene, "is not part of the book")


def print_warning(project: BookProject, scene: Path, message: str) -> None:
    print_error(f'Warning: "{scene.relative_to(project.root)}" {message}.')


def print_summary(project: BookProject) -> None:
    print(f"Valid book project: {project.title}")
    print(f"  Chapters: {len(project.chapters)}")
    print(f"  Scenes: {len(project.scenes)}")


def print_error(message: str) -> None:
    print(message, file=sys.stderr)
