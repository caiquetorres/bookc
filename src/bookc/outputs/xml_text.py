"""Text for the formats that are based on XML."""

import re
from html import escape

INVALID_CHARACTERS_PATTERN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def remove_invalid_characters(text: str) -> str:
    """Remove the control characters that XML does not accept."""
    return INVALID_CHARACTERS_PATTERN.sub("", text)


def escape_xml(text: str) -> str:
    return escape(remove_invalid_characters(text))
