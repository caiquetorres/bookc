"""Command line interface."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from bookc.book import compile_book
from bookc.errors import BookProjectError, InvalidBookProjectError
from bookc.new_project import create_book_project
from bookc.outputs import OutputFormat, write_book
from bookc.project import BookProject, load_book_project
from bookc.statistics import BookStatistics, measure_book

EXIT_SUCCESS = 0
EXIT_FAILURE = 1
BUILD_DIRECTORY_NAME = "build"
COUNT_COLUMN_WIDTH = 8


def main(arguments: Sequence[str] | None = None) -> int:
    options = create_argument_parser().parse_args(arguments)
    try:
        options.run_command(options)
    except InvalidBookProjectError as error:
        print_problems(error.problems)
        return EXIT_FAILURE
    except BookProjectError as error:
        print_error(str(error))
        return EXIT_FAILURE
    except OSError as error:
        print_error(f"Could not read or write the book: {error}")
        return EXIT_FAILURE
    return EXIT_SUCCESS


def create_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bookc", description="A book compiler.")
    commands = parser.add_subparsers(required=True, metavar="command")

    new_parser = commands.add_parser("new", help="create a book project")
    add_new_project_arguments(new_parser)
    new_parser.set_defaults(run_command=run_new)

    check_parser = commands.add_parser("check", help="check if a book project is valid")
    add_directory_argument(check_parser)
    check_parser.set_defaults(run_command=run_check)

    stats_parser = commands.add_parser("stats", help="count the words of the book")
    add_directory_argument(stats_parser)
    stats_parser.set_defaults(run_command=run_stats)

    build_command_parser = commands.add_parser("build", help="build the book")
    add_directory_argument(build_command_parser)
    add_format_option(build_command_parser)
    build_command_parser.set_defaults(run_command=run_build)
    return parser


def add_new_project_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "directory", type=Path, help="where to create it: a new or empty folder"
    )
    parser.add_argument(
        "--title", default="", help="the title (default: the name of the folder)"
    )
    parser.add_argument("--author", default="", help="the name of the author")
    parser.add_argument(
        "--language", default="", help='the language code, such as "en" or "pt-BR"'
    )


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


def run_new(options: argparse.Namespace) -> None:
    project_directory = options.directory.resolve()
    create_book_project(
        project_directory, options.title, options.author, options.language
    )
    print(f"Book project created in {project_directory}")


def run_check(options: argparse.Namespace) -> None:
    project = load_book_project(options.directory.resolve())
    print_warnings(project)
    print_summary(project)


def run_stats(options: argparse.Namespace) -> None:
    project = load_book_project(options.directory.resolve())
    statistics = measure_book(project)
    for scene in statistics.unreadable_drafts:
        print_warning(project, scene, "is a draft with errors, and is not counted")
    print_statistics(project.title, statistics)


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


def print_statistics(title: str, statistics: BookStatistics) -> None:
    rows = [("", "Words", "Drafts")]
    for section in statistics.sections:
        counts = (section.word_count, section.draft_word_count)
        words, draft_words = format_counts(counts) if section.has_text else ("", "")
        rows.append((section.title, words, draft_words))
    totals = (statistics.word_count, statistics.draft_word_count)
    rows.append(("Total", *format_counts(totals)))

    print(f"{title}\n")
    print_table(rows)


def format_counts(counts: tuple[int, int]) -> tuple[str, str]:
    word_count, draft_word_count = counts
    return f"{word_count:,}", f"{draft_word_count:,}"


def print_table(rows: Sequence[tuple[str, str, str]]) -> None:
    title_width = max(len(title) for title, _, _ in rows)
    for title, *counts in rows:
        columns = "".join(f"  {count:>{COUNT_COLUMN_WIDTH}}" for count in counts)
        print(f"{title:<{title_width}}{columns}".rstrip())


def print_error(message: str) -> None:
    print(message, file=sys.stderr)
