import pytest

from bookc.cli import main

FIRST_CHAPTER = "  - {chapter: In town, path: 01-chapters/ch-01/*}"


def test_check_accepts_a_valid_project(book_directory, write_contents, capsys):
    write_contents(FIRST_CHAPTER)

    exit_code = main(["check", str(book_directory)])

    output = capsys.readouterr()
    assert exit_code == 0
    assert output.out == "Valid book project: My Book\n  Chapters: 1\n  Scenes: 3\n"
    assert '"01-chapters/ch-04/sc-001-ashes.md" is not part of the book' in output.err
    assert "draft" not in output.err


def test_check_uses_the_current_directory(
    book_directory, write_contents, monkeypatch, capsys
):
    write_contents(FIRST_CHAPTER)
    monkeypatch.chdir(book_directory)

    assert main(["check"]) == 0


def test_check_rejects_a_directory_that_is_not_a_book(tmp_path, capsys):
    exit_code = main(["check", str(tmp_path)])

    assert exit_code == 1
    assert "is not a book project" in capsys.readouterr().err


def test_check_lists_the_problems_of_an_invalid_project(
    book_directory, write_contents, capsys
):
    write_contents("  - {chapter: A, scenes: [a.md, b.md]}")

    exit_code = main(["check", str(book_directory)])

    output = capsys.readouterr()
    assert exit_code == 1
    assert output.out == ""
    assert output.err == (
        "Invalid book project:\n"
        '  - chapter "A": file "a.md" does not exist.\n'
        '  - chapter "A": file "b.md" does not exist.\n'
    )


def test_build_writes_the_book(book_directory, write_contents, capsys):
    write_contents(FIRST_CHAPTER)

    exit_code = main(["build", str(book_directory), "--format", "txt"])

    output_path = book_directory / "build" / "my-book.txt"
    assert exit_code == 0
    assert "1. In town" in output_path.read_text(encoding="utf-8")
    assert str(output_path) in capsys.readouterr().out


def test_build_replaces_the_previous_book(book_directory, write_contents):
    write_contents(FIRST_CHAPTER)
    main(["build", str(book_directory), "-f", "txt"])
    write_contents(FIRST_CHAPTER.replace("In town", "Far away"))
    main(["build", str(book_directory), "-f", "txt"])

    book = (book_directory / "build" / "my-book.txt").read_text(encoding="utf-8")

    assert "Far away" in book
    assert "In town" not in book


def test_build_does_not_write_an_invalid_project(book_directory, write_contents):
    write_contents("  - {chapter: A, path: nowhere/*}")

    assert main(["build", str(book_directory), "-f", "txt"]) == 1
    assert not (book_directory / "build").exists()


def test_build_reports_a_book_that_cannot_be_written(
    book_directory, write_contents, capsys
):
    write_contents(FIRST_CHAPTER)
    (book_directory / "build").write_text("a file where the folder should be")

    assert main(["build", str(book_directory), "-f", "txt"]) == 1
    assert "Could not read or write the book" in capsys.readouterr().err


@pytest.mark.parametrize("arguments", [[], ["--format", "unknown"]])
def test_build_requires_a_known_format(book_directory, arguments):
    with pytest.raises(SystemExit):
        main(["build", str(book_directory), *arguments])


@pytest.mark.parametrize("output_format", ["txt", "docx", "epub", "pdf"])
def test_build_accepts_every_format(book_directory, write_contents, output_format):
    write_contents(FIRST_CHAPTER)

    assert main(["build", str(book_directory), "-f", output_format]) == 0
    assert (book_directory / "build" / f"my-book.{output_format}").is_file()


@pytest.mark.parametrize("command", [["check"], ["build", "-f", "txt"]])
def test_warns_about_drafts(book_directory, write_contents, capsys, command):
    chapter_directory = book_directory / "manuscript" / "01-chapters" / "ch-01"
    (chapter_directory / "sc-001-town.md").write_text("---\nstatus: draft\n---\nText.")
    write_contents(FIRST_CHAPTER)

    assert main([*command, str(book_directory)]) == 0
    assert (
        'Warning: "01-chapters/ch-01/sc-001-town.md" is a draft, '
        "and is left out of the book." in capsys.readouterr().err
    )
