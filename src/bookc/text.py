"""The text of the book, independent of the format it was written in."""

from collections.abc import Iterable
from dataclasses import dataclass, replace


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


def split_lines(spans: Iterable[Span]) -> list[list[Span]]:
    lines: list[list[Span]] = [[]]
    for span in spans:
        first_text, *next_texts = span.text.split("\n")
        lines[-1].append(replace(span, text=first_text))
        lines.extend([replace(span, text=text)] for text in next_texts)
    return lines
