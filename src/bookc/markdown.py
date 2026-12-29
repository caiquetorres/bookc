"""Parsing of the Markdown of a scene into the text of the book."""

import re
from collections.abc import Iterable, Iterator
from dataclasses import replace
from itertools import groupby

from markdown_it import MarkdownIt
from markdown_it.tree import SyntaxTreeNode

from bookc.dialogue import format_dialogue
from bookc.quotation import format_quotation_marks
from bookc.text import Block, Paragraph, Quote, SceneBreak, Span

INTERPRETED_RULES = (
    "heading",
    "blockquote",
    "hr",
    "emphasis",
    "newline",
    "escape",
    "entity",
    "link",
    "image",
)

LIST_ITEM_PATTERN = re.compile(r"(?:[-–—+*]|\d{1,2}[.)])\s")
REPEATED_SPACES_PATTERN = re.compile(r" {2,}")

COMMENT_START = "<!--"
COMMENT = r"<!--(?:(?!-->).)*-->"
COMMENT_PATTERN = re.compile(COMMENT, re.DOTALL)
COMMENT_LINES_PATTERN = re.compile(
    rf"^[ \t]*(?:{COMMENT}[ \t]*)+(?:\n|\Z)", re.DOTALL | re.MULTILINE
)
COMMENT_BETWEEN_SPACES_PATTERN = re.compile(rf"[ \t]+{COMMENT}(?=\s|\Z)", re.DOTALL)
METADATA_HEADER_PATTERN = re.compile(
    r"\A---[ \t]*\n(?=[\w-]+[ \t]*:).*?^---[ \t]*(?:\n|\Z)", re.DOTALL | re.MULTILINE
)

DRAFT_STATUS_PATTERN = re.compile(
    r"""^status[ \t]*:[ \t]*["']?draft["']?[ \t]*(?:\#.*)?$""",
    re.IGNORECASE | re.MULTILINE,
)


class UnclosedCommentError(Exception):
    """A comment is never closed, so it would hide the rest of the scene."""

    def __init__(self, line_number: int) -> None:
        self.line_number = line_number
        super().__init__(f"the comment opened at line {line_number} is never closed")


def parse_markdown(source: str) -> tuple[Block, ...]:
    book_text = remove_metadata_header(remove_comments(source))
    tokens = create_parser().parse(book_text)
    return build_blocks(SyntaxTreeNode(tokens).children)


def has_draft_status(source: str) -> bool:
    """Tell if the metadata header has `status: draft`."""
    header = METADATA_HEADER_PATTERN.match(strip_comments(source))
    return header is not None and DRAFT_STATUS_PATTERN.search(header[0]) is not None


def create_parser() -> MarkdownIt:
    """Create a parser that leaves everything it does not interpret as written."""
    return MarkdownIt("zero").enable(INTERPRETED_RULES)


def remove_comments(source: str) -> str:
    require_closed_comments(source)
    return strip_comments(source)


def strip_comments(source: str) -> str:
    # Whole lines go first, together with their line end: the blank line that would be
    # left behind would split a paragraph in two.
    without_comment_lines = COMMENT_LINES_PATTERN.sub("", source)
    without_spaced_comments = COMMENT_BETWEEN_SPACES_PATTERN.sub(
        "", without_comment_lines
    )
    return COMMENT_PATTERN.sub("", without_spaced_comments)


def require_closed_comments(source: str) -> None:
    last_comment_end = 0
    for comment in COMMENT_PATTERN.finditer(source):
        last_comment_end = comment.end()

    unclosed_comment_start = source.find(COMMENT_START, last_comment_end)
    if unclosed_comment_start != -1:
        raise UnclosedCommentError(source.count("\n", 0, unclosed_comment_start) + 1)


def remove_metadata_header(source: str) -> str:
    return METADATA_HEADER_PATTERN.sub("", source)


def build_blocks(nodes: Iterable[SyntaxTreeNode]) -> tuple[Block, ...]:
    return tuple(block for node in nodes for block in read_block(node))


def read_block(node: SyntaxTreeNode) -> Iterator[Block]:
    """Read the block of a node, or nothing when it has no text for the book."""
    match node.type:
        case "heading":
            return
        case "paragraph":
            if spans := build_spans(node):
                yield Paragraph(spans)
        case "blockquote":
            if blocks := build_blocks(node.children):
                yield Quote(blocks)
        case "hr":
            yield SceneBreak()
        case _:
            raise ValueError(f"unexpected Markdown block: {node.type}")


def build_spans(node: SyntaxTreeNode) -> tuple[Span, ...]:
    spans = join_spans_of_same_style(read_spans(node, Span("")))
    return tuple(format_dialogue(format_quotation_marks(trim_spans(spans))))


def read_spans(node: SyntaxTreeNode, style: Span) -> Iterator[Span]:
    """Read the text under a node, starting from the style that surrounds it."""
    match node.type:
        case "text":
            yield replace(style, text=node.content)
        case "softbreak":
            yield replace(style, text="\n" if is_before_list_item(node) else " ")
        case "hardbreak":
            yield replace(style, text="\n")
        case "em":
            yield from read_children_spans(node, replace(style, is_emphasized=True))
        case "strong":
            yield from read_children_spans(node, replace(style, is_strong=True))
        case "image":
            return
        case "paragraph" | "inline" | "link":
            yield from read_children_spans(node, style)
        case _:
            raise ValueError(f"unexpected Markdown text: {node.type}")


def read_children_spans(node: SyntaxTreeNode, style: Span) -> Iterator[Span]:
    for child in node.children:
        yield from read_spans(child, style)


def is_before_list_item(line_end: SyntaxTreeNode) -> bool:
    """Tell if the next line is a list item, or dialogue written as one."""
    next_node = line_end.next_sibling
    return (
        next_node is not None
        and next_node.type == "text"
        and LIST_ITEM_PATTERN.match(next_node.content) is not None
    )


def join_spans_of_same_style(spans: Iterable[Span]) -> tuple[Span, ...]:
    spans_by_style = groupby(spans, key=lambda span: replace(span, text=""))
    return tuple(
        replace(style, text=join_texts(span.text for span in group))
        for style, group in spans_by_style
    )


def join_texts(texts: Iterable[str]) -> str:
    """Join texts, without the double space that an ignored image leaves behind."""
    return REPEATED_SPACES_PATTERN.sub(" ", "".join(texts))


def trim_spans(spans: tuple[Span, ...]) -> tuple[Span, ...]:
    """Remove the empty space around the text, which ignored images leave behind."""
    visible_spans = [span for span in spans if span.text]
    while visible_spans and not visible_spans[0].text.strip():
        visible_spans.pop(0)
    while visible_spans and not visible_spans[-1].text.strip():
        visible_spans.pop()
    if not visible_spans:
        return ()

    visible_spans[0] = replace(visible_spans[0], text=visible_spans[0].text.lstrip())
    visible_spans[-1] = replace(visible_spans[-1], text=visible_spans[-1].text.rstrip())
    return tuple(visible_spans)
