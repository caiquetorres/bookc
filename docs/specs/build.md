# Build

How bookc turns a book project into a book file.

Status: draft, implemented as described.

## Command

```bash
bookc build [directory] --format txt
```

- `directory` is the book project, the current directory by default.
- `--format` (or `-f`) is required, so that adding formats never changes what an existing
  command does. Formats: `txt`. More will come.
- The project goes through the same validation as `bookc check`. An invalid project is not
  built.
- The book is written to `build/` in the project directory, named after its title:
  `The Lighthouse` becomes `build/the-lighthouse.txt`. A previous build is replaced.
- Exits with 0 when the book is built, and with 1 when it is not.

## Steps

1. **Load** the project: config, sections and scene files (`project.py`).
2. **Compile** it into a `Book`: numbered chapters and parsed text, with no trace of files
   or Markdown (`book.py`).
3. **Write** the `Book` in the chosen format (`outputs/`).

Rules about the content of the book belong to step 2, so that every format has the same
content. A format only decides how the book looks. To add one, create a module in
`outputs/` with a function that writes a `Book` to a path, and register it in
`outputs/__init__.py`.

## Content, in every format

- The text of a scene is what [Scene text](scene-text.md) defines.
- Scenes with no text are skipped.

## Plain text (`txt`)

```text
The Lighthouse
==============


Part I: The Island
==================


1. The Crossing
---------------

First paragraph, on a single line.

* * *

The next scene.
```

- UTF-8, with a blank line between paragraphs. Paragraphs are not wrapped.
- A chapter shows its number and title, or only its number when it has no title. There is
  no word "Chapter", since the book can be in any language.
- `* * *` separates the scenes of a section, and stands for a scene break inside a scene.
- Quotes are indented by four spaces.
- Emphasis and strong are written as normal text.
