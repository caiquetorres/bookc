import re
from pathlib import Path

import pytest

from bookc.errors import InvalidBookProjectError, NotABookProjectError
from bookc.project import load_book_project

REPOSITORY_ROOT = Path(__file__).parents[1]
SPEC_PATH = REPOSITORY_ROOT / "docs" / "specs" / "book-project.md"
EXAMPLE_DIRECTORY = REPOSITORY_ROOT / "examples" / "the-lighthouse"
FRONT_SCENE = "sc-001-camp-inspection.md"
VALID_CONTENTS = "contents: [{chapter: In town, path: 01-chapters/ch-01/*}]"


def read_spec_config() -> str:
    spec = SPEC_PATH.read_text(encoding="utf-8")
    return re.search(r"```yaml\n(.*?)```", spec, re.DOTALL)[1]


def load_problems(book_directory: Path) -> tuple[str, ...]:
    with pytest.raises(InvalidBookProjectError) as raised:
        load_book_project(book_directory)
    return raised.value.problems


def test_loads_the_example_in_the_spec(book_directory, write_config):
    write_config(read_spec_config())

    project = load_book_project(book_directory)

    assert project.title == "My Book"
    assert [
        (section.kind, section.title, [scene.stem for scene in section.scenes])
        for section in project.sections
    ] == [
        ("front", "Prologue", ["sc-001-camp-inspection"]),
        ("part", "Part I: The Arrival", []),
        (
            "chapter",
            "In town",
            ["sc-001-town", "sc-002-market", "sc-003-old-friend"],
        ),
        ("chapter", "The river", ["sc-001-river", "sc-003-bridge", "sc-002-storm"]),
        ("part", "Part II: The War", []),
        ("chapter", "The siege", ["sc-001-walls", "sc-002-night-attack"]),
        ("chapter", "Ashes", ["sc-001-ashes"]),
    ]
    assert project.unused_scenes == ()


def test_the_example_book_is_valid():
    project = load_book_project(EXAMPLE_DIRECTORY)

    assert len(project.chapters) == 3
    assert project.unused_scenes == ()


def test_directory_without_config_is_not_a_book_project(book_directory):
    with pytest.raises(NotABookProjectError):
        load_book_project(book_directory)


@pytest.mark.parametrize(
    ("config", "problem"),
    [
        ("", "bookc.yaml has no title."),
        ("just some text", "bookc.yaml has no title."),
        (VALID_CONTENTS, "bookc.yaml has no title."),
        (f"title:\n{VALID_CONTENTS}", "bookc.yaml has no title."),
        (f"title: [My Book]\n{VALID_CONTENTS}", "The title must be text."),
        ("title: My Book", "bookc.yaml has no contents."),
        ("title: My Book\ncontents: []", "bookc.yaml has no contents."),
        ("title: My Book\ncontents: ch-01", "The contents must be a list."),
        (
            f"title: My Book\nauthor: [A]\n{VALID_CONTENTS}",
            "The author must be text.",
        ),
        (
            f"title: My Book\nlanguage: English\n{VALID_CONTENTS}",
            'The language must be a code, such as "en" or "pt-BR".',
        ),
        (
            f"title: My Book\nroot: book\n{VALID_CONTENTS}",
            'The root folder "book" does not exist.',
        ),
        (
            f"title: My Book\nroot: [a]\n{VALID_CONTENTS}",
            "The root must be the path of a folder.",
        ),
    ],
)
def test_reports_invalid_settings(book_directory, write_config, config, problem):
    write_config(config)

    assert problem in load_problems(book_directory)


def test_reports_the_line_of_a_syntax_error(book_directory, write_config):
    write_config("title: My Book\ncontents: [")

    (problem,) = load_problems(book_directory)

    assert problem.startswith("bookc.yaml is not valid YAML, at line ")


def test_suggests_quotes_for_a_title_with_a_colon(book_directory, write_contents):
    write_contents("  - part: Part I: The Arrival")

    (problem,) = load_problems(book_directory)

    assert "at line 3" in problem
    assert "needs quotes" in problem


def test_reports_a_config_that_is_not_text(book_directory):
    (book_directory / "bookc.yaml").write_bytes(b"title: \xff\xfe")

    (problem,) = load_problems(book_directory)

    assert problem.startswith("bookc.yaml is not valid YAML")


@pytest.mark.parametrize("title", ["1984", "yes", "null", "2001-01-01"])
def test_reads_the_title_as_text(book_directory, write_config, title):
    write_config(f"title: {title}\n{VALID_CONTENTS}")

    assert load_book_project(book_directory).title == title


def test_accepts_a_chapter_without_title(book_directory, write_contents):
    write_contents("  - chapter:\n    path: 01-chapters/ch-01/*")

    (chapter,) = load_book_project(book_directory).chapters

    assert chapter.title == ""


@pytest.mark.parametrize(
    ("entry", "problem"),
    [
        (
            "{chapter: A, path: 01-chapters/ch-01}",
            'chapter "A": "01-chapters/ch-01" is a folder. To include all its scenes, '
            'use "path: 01-chapters/ch-01/*".',
        ),
        (
            "{chapter: A, scenes: [01-chapters/ch-01/*]}",
            'chapter "A": "01-chapters/ch-01/*" is not supported. '
            'Use "path: folder/*" to include a whole folder, '
            'or list the files under "scenes".',
        ),
        (
            "{chapter: A, path: 01-chapters/ch-01/sc-0*}",
            'chapter "A": "01-chapters/ch-01/sc-0*" is not supported. '
            'Use "path: folder/*" to include a whole folder, '
            'or list the files under "scenes".',
        ),
        (
            "{chapter: A, path: nowhere/*}",
            'chapter "A": folder "nowhere" does not exist.',
        ),
        (
            "{chapter: A, path: 01-chapters/*}",
            'chapter "A": folder "01-chapters" has no scenes.',
        ),
        ("{chapter: A, path: a.md}", 'chapter "A": file "a.md" does not exist.'),
        ("{chapter: A, path: }", 'chapter "A": a scene must be the path of a file.'),
        ("{chapter: A, scenes: a.md}", 'chapter "A": scenes must be a list of files.'),
        (
            "{chapter: A}",
            'chapter "A": must have either "path" or "scenes", and not both.',
        ),
        (
            "{chapter: A, path: a.md, scenes: [a.md]}",
            'chapter "A": must have either "path" or "scenes", and not both.',
        ),
        ("{chapter: A, pat: a.md}", 'chapter "A": unknown key "pat".'),
        ("{front: , path: 00-front/*}", "contents item 1: a front needs a title."),
        ("{part: }", "contents item 1: a part needs a title."),
        (
            "{part: P, path: 00-front/*}",
            'part "P": a part has no scenes of its own; '
            "put them in a chapter below it.",
        ),
        ("{chapter: [A], path: a.md}", "contents item 1: the title must be text."),
        ("In town", "contents item 1: must have exactly one of: front, part, chapter."),
        (
            "{part: P, chapter: A}",
            'part "P": must have exactly one of: front, part, chapter.',
        ),
    ],
)
def test_reports_an_invalid_entry(book_directory, write_contents, entry, problem):
    write_contents(f"  - {entry}")

    assert load_problems(book_directory) == (problem,)


def test_rejects_a_scene_that_is_not_markdown(book_directory, write_contents):
    (book_directory / "manuscript" / "notes.txt").write_text("Notes")
    write_contents("  - {chapter: A, path: notes.txt}")

    assert load_problems(book_directory) == (
        'chapter "A": "notes.txt" is not a .md file.',
    )


def test_reports_the_problems_of_every_entry(book_directory, write_contents):
    write_contents(
        "  - {chapter: A, scenes: [a.md, b.md]}\n  - {chapter: B, path: nowhere/*}"
    )

    assert load_problems(book_directory) == (
        'chapter "A": file "a.md" does not exist.',
        'chapter "A": file "b.md" does not exist.',
        'chapter "B": folder "nowhere" does not exist.',
    )


def test_rejects_a_front_after_a_chapter(book_directory, write_contents):
    write_contents(
        "  - {chapter: A, path: 01-chapters/ch-01/*}\n"
        "  - {front: Prologue, path: 00-front/*}"
    )

    assert load_problems(book_directory) == (
        'front "Prologue" must come before the chapters.',
    )


def test_finds_unused_scenes_but_not_drafts(book_directory, write_contents):
    write_contents(
        "  - {front: Prologue, path: 00-front/*}\n"
        "  - {chapter: A, path: 01-chapters/ch-01/*}\n"
        "  - {chapter: B, path: 01-chapters/ch-02/*}\n"
        "  - {chapter: C, path: 01-chapters/ch-03/sc-001-walls.md}"
    )

    unused_scenes = load_book_project(book_directory).unused_scenes

    assert [scene.stem for scene in unused_scenes] == [
        "sc-002-night-attack",
        "sc-001-ashes",
    ]


def test_rejects_a_missing_dash_between_entries(book_directory, write_contents):
    write_contents(
        "  - chapter: In town\n"
        "    path: 01-chapters/ch-01/*\n"
        "    chapter: The river\n"
        "    path: 01-chapters/ch-02/*"
    )

    (problem,) = load_problems(book_directory)

    assert 'at line 5: "chapter" is repeated' in problem


def test_rejects_repeated_contents(book_directory, write_config):
    write_config(f"title: My Book\n{VALID_CONTENTS}\n{VALID_CONTENTS}")

    (problem,) = load_problems(book_directory)

    assert 'at line 3: "contents" is repeated' in problem


def test_recognizes_a_used_scene_reached_by_another_path(
    book_directory, write_contents
):
    manuscript = book_directory / "manuscript"
    (manuscript / "alias.md").hardlink_to(manuscript / "00-front" / FRONT_SCENE)
    write_contents("  - {front: Prologue, path: alias.md}")

    unused_scenes = load_book_project(book_directory).unused_scenes

    assert FRONT_SCENE not in [scene.name for scene in unused_scenes]


def test_reports_the_scenes_that_cannot_be_read(book_directory, write_contents):
    chapter_directory = book_directory / "manuscript" / "01-chapters" / "ch-01"
    (chapter_directory / "sc-001-town.md").write_text("Text\n<!-- note")
    (chapter_directory / "sc-002-market.md").write_bytes(b"caf\xe9")
    write_contents("  - {chapter: A, path: 01-chapters/ch-01/*}")

    assert load_problems(book_directory) == (
        '"01-chapters/ch-01/sc-001-town.md": '
        "the comment opened at line 2 is never closed.",
        '"01-chapters/ch-01/sc-002-market.md": is not UTF-8 text.',
    )


def test_leaves_out_the_scenes_marked_as_drafts(book_directory, write_contents):
    draft = book_directory / "manuscript" / "01-chapters" / "ch-01" / "sc-002-market.md"
    draft.write_text("---\nstatus: draft\n---\nText. <!-- not finished")
    write_contents("  - {chapter: A, path: 01-chapters/ch-01/*}")

    project = load_book_project(book_directory)

    assert [scene.stem for scene in project.scenes] == [
        "sc-001-town",
        "sc-003-old-friend",
    ]
    assert project.draft_scenes == (draft,)
    assert draft not in project.unused_scenes


def test_leaves_out_a_draft_listed_by_name(book_directory, write_contents):
    draft = book_directory / "manuscript" / "00-front" / FRONT_SCENE
    draft.write_text("---\nstatus: draft\n---\nText.")
    write_contents(f"  - {{front: Prologue, scenes: [00-front/{FRONT_SCENE}]}}")

    project = load_book_project(book_directory)

    assert project.scenes == ()
    assert project.draft_scenes == (draft,)


def test_reads_the_author_and_the_language(book_directory, write_config):
    write_config(f"title: My Book\nauthor: Jane Doe\nlanguage: pt-BR\n{VALID_CONTENTS}")

    project = load_book_project(book_directory)

    assert (project.author, project.language) == ("Jane Doe", "pt-BR")


def test_a_readme_is_not_a_scene(book_directory, write_contents):
    manuscript = book_directory / "manuscript"
    (manuscript / "README.md").write_text("About the manuscript.")
    (manuscript / "01-chapters" / "ch-04" / "readme.md").write_text("About it.")
    write_contents("  - {chapter: Ashes, path: 01-chapters/ch-04/*}")

    project = load_book_project(book_directory)

    assert [scene.stem for scene in project.scenes] == ["sc-001-ashes"]
    assert "readme" not in {scene.stem.lower() for scene in project.unused_scenes}
