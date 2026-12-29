"""The text of the book, independent of the format it was written in."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Span:
    """A run of text in a single style. A line break is a newline in the text."""

    text: str
    is_emphasized: bool = False
    is_strong: bool = False


@dataclass(frozen=True)
class Paragraph:
    spans: tuple[Span, ...]


@dataclass(frozen=True)
class Quote:
    blocks: tuple["Block", ...]


@dataclass(frozen=True)
class SceneBreak:
    pass


type Block = Paragraph | Quote | SceneBreak
