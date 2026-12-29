import pytest

from bookc.cli import main
from bookc.statistics import count_words
from bookc.text import Paragraph, Quote, SceneBreak, Span


def paragraph(*texts: str) -> Paragraph:
    return Paragraph(tuple(Span(text) for text in texts))


@pytest.mark.parametrize(
    ("block", "word_count"),
    [
        (paragraph("– Well-known, he said – in 1984."), 5),
        (paragraph("un", "finished ", "word"), 2),
        (paragraph("One\ntwo"), 2),
        (Quote((paragraph("Dear Nora"), paragraph("Come"))), 3),
        (SceneBreak(), 0),
    ],
)
def test_counts_words(block, word_count):
    assert count_words(block) == word_count


def test_shows_the_words_of_each_section(book_directory, write_contents, capsys):
    chapter_directory = book_directory / "manuscript" / "01-chapters" / "ch-01"
    (chapter_directory / "sc-001-town.md").write_text(
        "# Heading\n\n" + "word " * 1200 + "<!-- a comment -->"
    )
    (chapter_directory / "sc-002-market.md").write_text(
        "---\nstatus: draft\n---\nNot ready yet."
    )
    write_contents(
        "  - {front: Prologue, path: 00-front/*}\n"
        "  - {part: Part I}\n"
        "  - {chapter: In town, path: 01-chapters/ch-01/*}"
    )

    assert main(["stats", str(book_directory)]) == 0

    output = capsys.readouterr()
    assert output.err == ""
    assert output.out == (
        "My Book\n"
        "\n"
        "               Words    Drafts\n"
        "Prologue           4         0\n"
        "Part I\n"
        "1. In town     1,204         3\n"
        "Total          1,208         3\n"
    )


def test_warns_about_a_draft_that_cannot_be_read(
    book_directory, write_contents, capsys
):
    scene = book_directory / "manuscript" / "01-chapters" / "ch-04" / "sc-001-ashes.md"
    scene.write_text("---\nstatus: draft\n---\nText. <!-- not finished")
    write_contents("  - {chapter: Ashes, path: 01-chapters/ch-04/*}")

    assert main(["stats", str(book_directory)]) == 0
    assert "is a draft with errors, and is not counted" in capsys.readouterr().err
