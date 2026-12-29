"""Typography of the quotation marks."""

import re
from collections.abc import Iterable
from dataclasses import replace

from bookc.text import Span

STRAIGHT_MARK_PATTERN = re.compile(r"[\"']")
CURLY_MARKS = {'"': ("“", "”"), "'": ("‘", "’")}

BEFORE_OPENING_MARK_PATTERN = re.compile(r"[\s(\[{“‘«]")
DASHES = "-–—"
CLOSING_SINGLE_MARK_PATTERN = re.compile(r"\S'(?!\w)")


def format_quotation_marks(spans: Iterable[Span]) -> tuple[Span, ...]:
    """Curl the marks of a paragraph, where a quotation can go over many spans."""
    spans = tuple(spans)
    # Every mark is replaced by a single character, so each span keeps its length.
    curled_text = curl_quotation_marks("".join(span.text for span in spans))
    curled_spans: list[Span] = []
    start = 0
    for span in spans:
        end = start + len(span.text)
        curled_spans.append(replace(span, text=curled_text[start:end]))
        start = end
    return tuple(curled_spans)


def curl_quotation_marks(text: str) -> str:
    """Turn straight quotation marks and apostrophes into curly ones."""
    characters = list(text)
    for match in STRAIGHT_MARK_PATTERN.finditer(text):
        position = match.start()
        opening_mark, closing_mark = CURLY_MARKS[match[0]]
        # The text before has its marks already curled, which tells a nested quotation
        # that opens (“‘) from one that closes (’”).
        previous_character = characters[position - 1] if position > 0 else " "
        is_opening = is_opening_mark(match[0], previous_character, text[position + 1 :])
        characters[position] = opening_mark if is_opening else closing_mark
    return "".join(characters)


def is_opening_mark(mark: str, previous_character: str, following_text: str) -> bool:
    if not can_open_quotation(previous_character, following_text[:1]):
        return False
    # Without a mark that closes it, it is an apostrophe: 'tis.
    return mark == '"' or CLOSING_SINGLE_MARK_PATTERN.search(following_text) is not None


def can_open_quotation(previous_character: str, next_character: str) -> bool:
    if previous_character in DASHES:
        return next_character.isalnum()
    is_before_text = bool(next_character.strip())
    return is_before_text and bool(
        BEFORE_OPENING_MARK_PATTERN.match(previous_character)
    )
