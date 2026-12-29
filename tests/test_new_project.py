from importlib.metadata import version
from pathlib import Path

import pytest
import yaml

from bookc.cli import main
from bookc.project import load_book_project


def list_files(directory: Path) -> list[str]:
    return sorted(
        str(path.relative_to(directory))
        for path in directory.rglob("*")
        if path.is_file()
    )


def test_creates_a_project_that_can_be_built(tmp_path, capsys):
    directory = tmp_path / "books" / "my-book"

    assert main(["new", str(directory)]) == 0
    assert list_files(directory) == [
        ".github/workflows/revision.yml",
        ".gitignore",
        "archive/README.md",
        "bookc.yaml",
        "canon/README.md",
        "canon/characters/.gitkeep",
        "manuscript/README.md",
        "manuscript/ch-01/sc-001-first-scene.md",
        "research/README.md",
        "sandbox/README.md",
        "sandbox/experiments/.gitkeep",
        "sandbox/inbox/.gitkeep",
        "sandbox/outlines/.gitkeep",
        "sandbox/scenes/.gitkeep",
    ]
    assert main(["build", str(directory), "-f", "txt"]) == 0

    output = capsys.readouterr()
    assert f"Book project created in {directory}" in output.out
    assert output.err == ""
    assert "Write your first scene here." in (
        directory / "build" / "my-book.txt"
    ).read_text(encoding="utf-8")


def test_names_the_book_after_the_directory(tmp_path):
    main(["new", str(tmp_path / "my_first-book")])

    project = load_book_project(tmp_path / "my_first-book")
    assert (project.title, project.author, project.language) == (
        "My first book",
        "",
        "",
    )


@pytest.mark.parametrize(
    "title",
    ["1984", "Part I: The Arrival", "# Sal & 'Luz' \"ã\"", "word " * 40 + "end"],
)
def test_writes_the_given_settings(tmp_path, title):
    main(
        ["new", str(tmp_path), "--title", title]
        + ["--author", "José: Ana", "--language", "pt-BR"]
    )

    project = load_book_project(tmp_path)
    assert (project.title, project.author, project.language) == (
        title,
        "José: Ana",
        "pt-BR",
    )


def test_creates_a_project_in_the_current_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    assert main(["new", "."]) == 0
    assert (tmp_path / "bookc.yaml").is_file()


def test_does_not_touch_a_directory_with_files(tmp_path, capsys):
    (tmp_path / "notes.md").write_text("My notes.")

    assert main(["new", str(tmp_path)]) == 1
    assert "is not empty" in capsys.readouterr().err
    assert list_files(tmp_path) == ["notes.md"]


def test_does_not_replace_a_file(tmp_path, capsys):
    file = tmp_path / "book"
    file.write_text("Text.")

    assert main(["new", str(file)]) == 1
    assert "is a file" in capsys.readouterr().err
    assert file.read_text() == "Text."


def test_creates_nothing_when_the_language_is_invalid(tmp_path, capsys):
    directory = tmp_path / "my-book"

    assert main(["new", str(directory), "--language", "English"]) == 1
    assert "The language must be a code" in capsys.readouterr().err
    assert not directory.exists()


def test_creates_a_workflow_that_uses_this_version_of_bookc(tmp_path):
    main(["new", str(tmp_path)])

    workflow = yaml.load(
        (tmp_path / ".github" / "workflows" / "revision.yml").read_text("utf-8"),
        Loader=yaml.BaseLoader,
    )

    assert workflow["env"]["BOOKC_VERSION"] == f"v{version('bookc')}"
    assert workflow["on"] == {"push": {"branches": ["rev"]}}
