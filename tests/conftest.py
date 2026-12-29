from collections.abc import Callable
from pathlib import Path

import pytest

SCENE_PATHS = (
    "00-front/sc-001-camp-inspection.md",
    "01-chapters/ch-01/sc-001-town.md",
    "01-chapters/ch-01/sc-002-market.md",
    "01-chapters/ch-01/sc-003-old-friend.md",
    "01-chapters/ch-02/sc-001-river.md",
    "01-chapters/ch-02/sc-002-storm.md",
    "01-chapters/ch-02/sc-003-bridge.md",
    "01-chapters/ch-03/sc-001-walls.md",
    "01-chapters/ch-03/sc-002-night-attack.md",
    "01-chapters/ch-03/_sc-003-draft.md",
    "01-chapters/ch-04/sc-001-ashes.md",
)

WriteConfig = Callable[[str], None]


@pytest.fixture
def book_directory(tmp_path: Path) -> Path:
    """The manuscript of the example in the spec, without a config file."""
    for scene_path in SCENE_PATHS:
        scene = tmp_path / "manuscript" / scene_path
        scene.parent.mkdir(parents=True, exist_ok=True)
        scene.write_text("Once upon a time.\n", encoding="utf-8")
    return tmp_path


@pytest.fixture
def write_config(book_directory: Path) -> WriteConfig:
    def write(config: str) -> None:
        (book_directory / "bookc.yaml").write_text(config, encoding="utf-8")

    return write


@pytest.fixture
def write_contents(write_config: WriteConfig) -> WriteConfig:
    def write(contents: str) -> None:
        write_config(f"title: My Book\ncontents:\n{contents}\n")

    return write
