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
