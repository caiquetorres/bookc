# bookc

A book compiler. Write your book in Markdown, one file per scene, and bookc turns it into
a PDF ready to print, an EPUB, a Word document or plain text.

## Install

bookc needs Python 3.14 or newer. It is not published yet, so install it from a clone of
this repository:

```bash
python3 -m venv .venv
.venv/bin/pip install .
```

## Try it

The repository comes with a small example book:

```bash
.venv/bin/bookc check examples/the-lighthouse
.venv/bin/bookc build examples/the-lighthouse -f pdf
```

`check` looks for problems without building anything. `build` writes the book to the
`build` folder of the project, in the format given by `-f`: `pdf`, `epub`, `docx` or
`txt`.

## Write a book

Create a project, ready to build, in a new folder:

```bash
.venv/bin/bookc new my-book --author "Jane Doe" --language en
```

It also has folders for your notes, which stay out of the book. A book only needs a
`bookc.yaml` file and a `manuscript` folder:

```text
my-book/
├── bookc.yaml
└── manuscript/
    ├── prologue.md
    ├── ch-01/
    │   ├── sc-001-town.md
    │   └── sc-002-market.md
    └── ch-02/
        ├── sc-001-river.md
        └── sc-002-bridge.md
```

`bookc.yaml` says what goes into the book, and in which order:

```yaml
title: My Book
author: Jane Doe
language: en

contents:
  - front: Prologue
    path: prologue.md

  - part: "Part I: The Arrival"

  # Every scene in the folder, sorted by file name.
  - chapter: In town
    path: ch-01/*

  # Only these scenes, in this order.
  - chapter: The river
    scenes:
      - ch-02/sc-002-bridge.md
      - ch-02/sc-001-river.md
```

Chapters are numbered automatically.

## Count the words

`bookc stats` shows the words of each chapter, and how many are still in drafts:

```bash
.venv/bin/bookc stats examples/the-lighthouse
```

## Publish a revision

A new project comes with a GitHub Actions workflow. When the book is on GitHub, this
command publishes the last commit as a numbered release, with the PDF and Word files:

```bash
git push origin HEAD HEAD:rev
```

## Write a scene

```markdown
---
status: draft
---

# Notes to yourself, like this heading, stay out of the book

Nora paid the boatman *twice* what he asked.

- Keep it - he said. - You will need it.

<!-- Comments stay out too. -->
```

- `status: draft` leaves the scene out of the book, with a warning. Remove it, or change
  it to anything else, when the scene is ready.
- A line that starts with a dash is dialogue: `– Keep it – he said. – You will need it.`
- `---` on its own line, after the header, is a scene break.

## Learn more

- [Book projects](docs/specs/book-project.md): everything `bookc.yaml` accepts.
- [Scene text](docs/specs/scene-text.md): how Markdown becomes the text of the book.
- [Build](docs/specs/build.md): the output formats and how they look.

## Develop

```bash
.venv/bin/pip install -e '.[dev]'
.venv/bin/pytest
.venv/bin/ruff check .
.venv/bin/ruff format .
```

## License

bookc is under the [MIT License](LICENSE).

The PDF uses [EB Garamond](https://github.com/octaviopardo/EBGaramond12), which is
included under its own license, the [SIL Open Font License](src/bookc/fonts/OFL.txt).
Neither license applies to the books you make with bookc: they are yours.
