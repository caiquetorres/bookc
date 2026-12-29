# Book project

What a book project is, how bookc recognizes one, and how it finds what to build.

Status: approved, except for the [open questions](#open-questions).

## Principles

- Every book project has one YAML config file at its root.
- The config file holds the information about the compilation: book title, root folder
  and general settings.
- The config file has a `contents` list with the files or folders that are part of the
  build. What is not listed, directly or through its folder, is not built.
- Including everything in a folder is always explicit, with `*`: `ch-01/*`. A folder
  without `*` is never expanded.
- Manuscript text is written in Markdown (`.md`).
- Before compiling, bookc first checks whether the target directory is a book project.
- Adding a scene must be easy for a writer, without having to know a config language.

## Config file

Named `bookc.yaml`.

```yaml
title: My Book
author: Jane Doe
language: en
root: manuscript

contents:
  - front: Prologue
    path: 00-front/*

  - part: "Part I: The Arrival"

  - chapter: In town
    path: 01-chapters/ch-01/*

  - chapter: The river
    scenes:
      - 01-chapters/ch-02/sc-001-river.md
      - 01-chapters/ch-02/sc-003-bridge.md
      - 01-chapters/ch-02/sc-002-storm.md

  - part: "Part II: The War"

  - chapter: The siege
    path: 01-chapters/ch-03/*

  - chapter: Ashes
    path: 01-chapters/ch-04/sc-001-ashes.md
```

- `title` is required. It is always read as text, so `title: 1984` is valid.
- `author` and `language` are optional. The language is a code, such as `en` or `pt-BR`.
- `root` is the manuscript folder, relative to the config file. Defaults to `manuscript`.
- `contents` is described in [Contents](#contents).

## Recognizing a book project

| Situation                            | Result                                |
| ------------------------------------ | ------------------------------------- |
| No `bookc.yaml` in the directory     | Not a book project                    |
| `bookc.yaml` is not valid YAML       | Invalid book project: syntax error    |
| `title` is missing or empty          | Invalid book project: missing title   |
| `contents` is missing or empty       | Invalid book project: missing contents |
| `title` and `contents` are present   | Book project                          |

"Not a book" and "broken book" are different errors, so that a typo in the config is
never reported as a missing project.

`bookc check [directory]` runs this validation, on the current directory by default. It
also checks every rule in [Contents](#contents), including that the files exist, and
reports all the problems it finds in the contents at once. It exits with 0 when the
project is valid, even with warnings, and with 1 when it is not.

## Contents

`contents` lists the sections of the book, and its order is the order of the book. A
section gets its scenes in one of two ways:

- **`path`, the usual way:** `ch-01/*` builds every scene in the folder. To add a scene,
  create a `.md` file in the folder; the config does not change.
- **`scenes`, for full control:** lists the scenes one by one, in the order they are read.
  A new scene has to be added to the list.

The config above builds this project:

```text
my-book/
├── bookc.yaml
└── manuscript/
    ├── 00-front/
    │   └── sc-001-camp-inspection.md
    └── 01-chapters/
        ├── ch-01/
        │   ├── sc-001-town.md
        │   ├── sc-002-market.md
        │   └── sc-003-old-friend.md
        ├── ch-02/
        │   ├── sc-001-river.md
        │   ├── sc-002-storm.md
        │   └── sc-003-bridge.md
        ├── ch-03/
        │   ├── sc-001-walls.md
        │   ├── sc-002-night-attack.md
        │   └── _sc-003-draft.md
        └── ch-04/
            └── sc-001-ashes.md
```

into this book:

```text
Prologue
    camp-inspection

Part I: The Arrival
    Chapter 1: In town
        town, market, old-friend
    Chapter 2: The river
        river, bridge, storm

Part II: The War
    Chapter 3: The siege
        walls, night-attack
    Chapter 4: Ashes
        ashes
```

- Chapters 1 and 3 use `*`, so their scenes are sorted by file name. The draft in `ch-03`
  is left out because its name starts with `_`.
- Chapter 2 uses `scenes`, so `bridge` comes before `storm`, as listed.
- Chapter 4 points to a single file.
- Part II does not restart the chapter numbers.

Each entry starts with its type, whose value is the title:

| Entry     | `path` or `scenes` | Meaning                                                      |
| --------- | ------------------ | ------------------------------------------------------------ |
| `front`   | exactly one        | Unnumbered section before the chapters. There can be several |
| `part`    | none               | Groups the chapters below it, up to the next part. Optional  |
| `chapter` | exactly one        | Numbered by its position; does not restart at each part      |

- `path` is a folder followed by `/*`, or a single `.md` file. `scenes` is a list of `.md`
  files. Both are relative to `root`.
- A folder without `/*` is an error, and the message suggests the fix:
  `"01-chapters/ch-01" is a folder. To include all its scenes, use "path: 01-chapters/ch-01/*"`.
- `*` stands for the `.md` files directly inside the folder, sorted by name; subfolders
  are not included. Partial patterns such as `sc-0*` are not supported. Numbering in
  steps of ten (`sc-010`, `sc-020`) leaves room to insert scenes.
- A title with `: ` in it needs quotes, as in `"Part I: The Arrival"`. Without them the
  file is not valid YAML, and the error message suggests adding the quotes.
- A chapter with no title (`- chapter:`) is valid and shows only its number. A front and a
  part need a title.
- A repeated key is a syntax error. This catches a forgotten `-` between two entries.
- An entry with a key other than these is an error, so that a typo is not ignored.
- A `.md` file whose name starts with `_`, such as `_sc-003-draft.md`, is not
  matched by `*`.
- A `README.md` explains a folder. It is not matched by `*` either.
- bookc warns about `.md` files under `root` that are not built, except those two kinds,
  so a forgotten chapter or scene does not go unnoticed.

## Open questions

- Is there back matter (epilogue, acknowledgements)?
- Does bookc also look for the config file in parent directories, as git does?
- Which general settings exist besides these?
