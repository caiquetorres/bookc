# Build

How bookc turns a book project into a book file.

Status: draft, implemented as described.

## Command

```bash
bookc build [directory] --format txt
```

- `directory` is the book project, the current directory by default.
- `--format` (or `-f`) is required, so that adding formats never changes what an existing
  command does. Formats: `txt`, `docx`, `epub` and `pdf`. More will come.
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
- A chapter shows its number and title, or only its number when it has no title. There is
  no word "Chapter", since the book can be in any language.
- `* * *` separates the scenes of a section, and stands for a scene break inside a scene.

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
- Quotes are indented by four spaces.
- Emphasis and strong are written as normal text.

## Word (`docx`)

- As close as possible to the printed book: pages of 16 × 23 cm, with margins of 2 cm and
  a line spacing of 1.15.
- Every page but the first has its number, centered at the bottom.
- The book title has a page of its own, and every front, part and chapter starts
  on a new page.
- Everything uses named styles, so the author can change the look of the whole book in
  Word by editing a style:

| Content                                    | Style             |
| ------------------------------------------ | ----------------- |
| Book title                                 | `Title`           |
| Part                                       | `Heading 1`       |
| Front and chapter                          | `Heading 2`, or `Heading 1` in a book without parts |
| First paragraph of a scene or after a break | `First Paragraph` |
| Other paragraphs, with an indented first line | `Body Text`    |
| Quote                                      | `Quote`           |
| Scene break                                | `Scene Break`     |

- Text is always justified, in 12-point EB Garamond. The document only
  names the font, so it has to be installed to be seen. Titles are centered.
- Each line of a paragraph with line breaks, such as dialogue, is a Word paragraph of its
  own. Word would stretch a justified line that ends in a line break.
- Headings are real Word headings, so they show in the navigation pane and in a table of
  contents.
- Emphasis is italic and strong is bold.
- The document properties have the book title, and its author when there is one.
- `language` tells Word how to check the spelling. Without it, the document has no
  language, and Word uses its own default. The text is not hyphenated.

## EPUB (`epub`)

- EPUB 3, written by bookc itself, with no library.
- A title page with the author, and then one page for each front, part and chapter.
- The table of contents nests the chapters inside their parts.
- The same look as the Word document: justified text, indented first lines and centered
  titles. The reader has the last word on font, size and spacing.
- EB Garamond is only a suggestion. The font is not included in the file.
- `language` lets the reader hyphenate the text. Without it, the book is marked as being
  in an undetermined language.
- Builds of a book with the same title and author have the same identifier, so a reader
  can tell that they are the same book.
- There is no cover image yet.

## PDF (`pdf`)

- Ready to print, with the same measures as the Word document: pages of 16 × 23 cm,
  margins of 2 cm, justified 12-point text and page numbers from the second page on.
- Typeset by [Typst](https://typst.app), which is installed with bookc. The layout is in
  `outputs/pdf.typ`; `outputs/pdf.py` hands it the book as data, never as Typst code.
- Words are hyphenated by the rules of `language`. Without it, they are not hyphenated.
- The title page has the author. Parts and chapters show in the bookmarks of the file.
- A scene break never ends a page.
- The font is EB Garamond, which comes with bookc in `src/bookc/fonts/`, under the SIL
  Open Font License. It goes inside the file, so the book looks the same on every
  computer. Characters that it does not have come from the other fonts of the computer.
