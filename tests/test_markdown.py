import pytest

from bookc.markdown import UnclosedCommentError, has_draft_status, parse_markdown
from bookc.text import Paragraph, Quote, SceneBreak, Span

METADATA_HEADER = """\
---
id: sc-001-the-harbor
type: scene
status: draft
pov: Nora
chapter: the-crossing
scene: 1
notes: Nora meets the boatman
tags: [nora, boatman, harbor]
---
"""


def paragraph(text: str) -> Paragraph:
    return Paragraph((Span(text),))


def test_reads_paragraphs_joining_their_lines():
    assert parse_markdown("One\ntwo.\n\nThree.\n") == (
        paragraph("One two."),
        paragraph("Three."),
    )


def test_ignores_headings():
    source = "# In town\nText.\n\n### Later ###\n\n> # Only a heading"

    assert parse_markdown(source) == (paragraph("Text."),)


@pytest.mark.parametrize(
    ("source", "text"),
    [
        ("One ![a map](map.png) two.", "One two."),
        ("One.\n![a map](map.png)", "One."),
        ("![a map](map.png)\nOne.", "One."),
        ("![a map](map.png)\n\nOne.\n\n![a](a.png) ![b](b.png)", "One."),
    ],
)
def test_ignores_images(source, text):
    assert parse_markdown(source) == (paragraph(text),)


def test_keeps_only_the_text_of_a_link():
    assert parse_markdown("She opened [the *map*](map.html) slowly.") == (
        Paragraph(
            (
                Span("She opened the "),
                Span("map", is_emphasized=True),
                Span(" slowly."),
            )
        ),
    )


@pytest.mark.parametrize(
    "source",
    ["– Hello.\n– Hi, she said.", "* One\n* Two", "1. One\n2. Two"],
)
def test_keeps_each_list_item_on_its_line(source):
    assert parse_markdown(source) == (paragraph(source),)


def test_reads_emphasis_and_strong():
    assert parse_markdown("A *b **c*** __d__") == (
        Paragraph(
            (
                Span("A "),
                Span("b ", is_emphasized=True),
                Span("c", is_emphasized=True, is_strong=True),
                Span(" "),
                Span("d", is_strong=True),
            )
        ),
    )


def test_reads_quotes():
    assert parse_markdown("> # Note\n> Light the lamp.") == (
        Quote((paragraph("Light the lamp."),)),
    )


@pytest.mark.parametrize("marker", ["---", "***", "___", "* * *"])
def test_reads_scene_breaks_even_right_below_a_paragraph(marker):
    assert parse_markdown(f"Before.\n{marker}\nAfter.") == (
        paragraph("Before."),
        SceneBreak(),
        paragraph("After."),
    )


@pytest.mark.parametrize("line_end", ["  \n", "\\\n"])
def test_reads_line_breaks(line_end):
    assert parse_markdown(f"Dear Nora,{line_end}come home.") == (
        paragraph("Dear Nora,\ncome home."),
    )


def test_reads_escaped_characters():
    assert parse_markdown(r"\*Not emphasis\* &amp; done") == (
        paragraph("*Not emphasis* & done"),
    )


@pytest.mark.parametrize(
    ("source", "text"),
    [
        ("<!-- note -->\nText.", "Text."),
        ("<!-- note --> Text.", "Text."),
        ("Text. <!-- note -->", "Text."),
        ("One <!-- note --> two.", "One two."),
        ("One <!-- note -->two.", "One two."),
        ("One<!-- note --> two.", "One two."),
        ("One\n<!-- note -->\ntwo.", "One two."),
        ("One\n<!-- a --> <!-- b -->\ntwo.", "One two."),
        ("One\n<!-- a\n\nb -->\ntwo.", "One two."),
        ("<!-- a --> One\n<!-- b -->\ntwo.", "One two."),
        ("One <!-- a\n\nb --> two.", "One two."),
    ],
)
def test_ignores_comments(source, text):
    assert parse_markdown(source) == (paragraph(text),)


def test_scene_with_only_comments_has_no_text():
    assert parse_markdown("<!-- a -->\n\n<!-- b -->") == ()


def test_rejects_an_unclosed_comment():
    with pytest.raises(UnclosedCommentError) as raised:
        parse_markdown("<!-- a\nb -->\nText.\n<!-- c\nLost.")

    assert raised.value.line_number == 4


def test_ignores_the_metadata_header():
    assert parse_markdown(f"{METADATA_HEADER}\n# In town\n\nText.") == (
        paragraph("Text."),
    )


def test_keeps_the_text_between_scene_breaks_at_the_top():
    assert parse_markdown("---\n\nNora: hello.\n\n---\n") == (
        SceneBreak(),
        paragraph("Nora: hello."),
        SceneBreak(),
    )


@pytest.mark.parametrize(
    "source",
    [
        "1984. A good year.",
        "<b>bold</b>",
        "`code`",
    ],
)
def test_keeps_what_it_does_not_interpret_as_written(source):
    assert parse_markdown(source) == (paragraph(source),)


def test_reads_an_indented_line_as_a_paragraph():
    assert parse_markdown("    Indented.") == (paragraph("Indented."),)


@pytest.mark.parametrize(
    ("source", "text"),
    [
        ("- Hello.", "– Hello."),
        ("-- Hello.", "– Hello."),
        ("— Hello.", "– Hello."),
        ("– Hello.", "– Hello."),
        ("- Hello.\n- Hi.", "– Hello.\n– Hi."),
        ("They said:\n- Hi.", "They said:\n– Hi."),
        (
            "- Hi - she said. - A well-known man.",
            "– Hi – she said. – A well-known man.",
        ),
    ],
)
def test_uses_the_dialogue_dash(source, text):
    assert parse_markdown(source) == (paragraph(text),)


def test_uses_the_dialogue_dash_across_styles():
    assert parse_markdown("- *Hello* - she said.") == (
        Paragraph(
            (
                Span("– "),
                Span("Hello", is_emphasized=True),
                Span(" – she said."),
            )
        ),
    )


@pytest.mark.parametrize("source", ["It was cold - very cold.", "-5 degrees.", "A—b."])
def test_keeps_the_dashes_that_are_not_dialogue(source):
    assert parse_markdown(source) == (paragraph(source),)


@pytest.mark.parametrize(
    "source",
    [
        METADATA_HEADER,
        "---\nstatus: Draft\n---\n",
        '---\nstatus: "draft"  # almost done\n---\n',
        "<!-- note -->\n---\nstatus: draft\n---\n",
    ],
)
def test_recognizes_a_draft(source):
    assert has_draft_status(source)


@pytest.mark.parametrize(
    "source",
    [
        "Text.",
        "status: draft",
        "---\nstatus: revised\nnotes: was a draft\n---\n",
        "---\nstatus: drafted\n---\n",
        "---\npov: Nora\n---\nstatus: draft",
    ],
)
def test_does_not_take_other_scenes_for_drafts(source):
    assert not has_draft_status(source)
