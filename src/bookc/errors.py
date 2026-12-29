"""Errors that explain why a directory cannot be compiled as a book."""

from collections.abc import Iterable


class BookProjectError(Exception):
    """Base class for every problem with a book project."""


class NotABookProjectError(BookProjectError):
    """The directory has no config file, so it is not a book project."""


class InvalidBookProjectError(BookProjectError):
    """The directory is a book project, but it has problems to fix."""

    def __init__(self, problems: Iterable[str]) -> None:
        self.problems = tuple(problems)
        super().__init__("\n".join(self.problems))


class UnavailableDirectoryError(BookProjectError):
    """A new project cannot be created in the directory."""
