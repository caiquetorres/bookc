import pytest

from bookc.markdown import parse_markdown
from bookc.quotation import curl_quotation_marks
from bookc.text import Paragraph, Span


@pytest.mark.parametrize(
    ("text", "expected_text"),
    [
        ('"Hello," she said. "Come."', "“Hello,” she said. “Come.”"),
        ("\"He said 'no' to me.\"", "“He said ‘no’ to me.”"),
        ("\"'No' is what he said.\"", "“‘No’ is what he said.”"),
        ("He said \"she said 'no'\".", "He said “she said ‘no’”."),
        ("copo d'água", "copo d’água"),
        ("the boys' room", "the boys’ room"),
        ("'tis late", "’tis late"),
        ('"\'Tá bom", disse ela.', "“’Tá bom”, disse ela."),
        ('("aside")', "(“aside”)"),
        ('"...and then"', "“...and then”"),
        ('"But I—" he began.', "“But I—” he began."),
        ('He stopped—"Wait"—and left.', "He stopped—“Wait”—and left."),
        ('A line\n"Another"', "A line\n“Another”"),
        ("“Curly” and «others»", "“Curly” and «others»"),
        ('"', "”"),
        ("", ""),
    ],
)
def test_curls_quotation_marks(text, expected_text):
    assert curl_quotation_marks(text) == expected_text


def test_curls_marks_around_emphasis():
    assert parse_markdown('"*Never*," she said. *"Go."*') == (
        Paragraph(
            (
                Span("“"),
                Span("Never", is_emphasized=True),
                Span(",” she said. "),
                Span("“Go.”", is_emphasized=True),
            )
        ),
    )


def test_curls_marks_in_dialogue_with_dashes():
    assert parse_markdown('- He said "no" - she told me.') == (
        Paragraph((Span("– He said “no” – she told me."),)),
    )
