"""Typography of the lines of dialogue."""

import re
from collections.abc import Iterable, Iterator
from dataclasses import replace

from bookc.text import Span

DIALOGUE_DASH = "–"
DIALOGUE_START_PATTERN = re.compile(r"(?:-{1,3}|[–—])\s")
SPACED_DASH_PATTERN = re.compile(r"(?<!\S)(?:-{1,3}|—)(?!\S)")


def format_dialogue(spans: Iterable[Span]) -> Iterator[Span]:
    """Use the dialogue dash in the lines that start with a dash of any kind.

    The dashes around the narrator in the same line change too: `- Hi - she said.`
    """
    is_line_start = True
    is_dialogue = False
    for span in spans:
        lines: list[str] = []
        for position, line in enumerate(span.text.split("\n")):
            is_line_start = is_line_start or position > 0
            if is_line_start and line:
                is_dialogue = DIALOGUE_START_PATTERN.match(line) is not None
                is_line_start = False
            lines.append(replace_spaced_dashes(line) if is_dialogue else line)
        yield replace(span, text="\n".join(lines))


def replace_spaced_dashes(line: str) -> str:
    return SPACED_DASH_PATTERN.sub(DIALOGUE_DASH, line)
