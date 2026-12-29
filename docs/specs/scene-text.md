# Scene text

How bookc reads the Markdown of a scene and keeps only the text of the book.

Status: approved.

## Principle

Only the prose goes into the book. Notes, structure and pictures are left out, as listed
below. Any other text is kept, even when bookc does not interpret its Markdown.

## Left out of the book

- **Comments:** `<!-- ... -->`, inside a line or over many lines. A comment on its own
  line inside a paragraph does not split the paragraph. A comment that is never closed is
  an error, because it would hide the rest of the scene.
- **Headings:** `# Heading` to `######`, anywhere in the scene. They are for the author;
  chapter titles come from `bookc.yaml`.
- **Images:** `![map](map.png)`, including their description.
- **Link addresses:** `[the map](map.html)` becomes `the map`.
- **Metadata header:** a block between `---` lines at the top of the file, as many editors
  write it. It is only a header when its first line looks like `key:`, so a scene can
  still start with a `---` scene break.

```markdown
---
id: sc-001-the-harbor
type: scene
status: draft
pov: Nora
chapter: the-crossing
scene: 1
notes: Nora meets the boatman
tags: [nora, boatman, harbor]
---
```

## Drafts

A scene with `status: draft` in its metadata header is left out of the book, whether it
comes from `path` or from `scenes`. `bookc check` and `bookc build` warn about each one.
Its chapter stays in the book and keeps its number, even when it has no other scene.

A draft is not checked for errors. No other field of the header has any effect.

A file whose name starts with `_` is also left out, but with no warning.

## Interpreted

| Markdown                    | Meaning                                            |
| --------------------------- | -------------------------------------------------- |
| Lines of text               | Paragraph; its lines are joined, a blank line ends it |
| `*text*` or `_text_`        | Emphasis                                           |
| `**text**` or `__text__`    | Strong                                             |
| `> text`                    | Quote, which can hold any of the other blocks      |
| `---`, `***` or `___`       | Scene break                                        |
| `\` or two spaces at line end | Line break inside a paragraph                    |
| `\*`, `&amp;`               | The character itself                               |

Two differences from standard Markdown, to suit prose:

- `---` right below a paragraph is a scene break. It does not turn the paragraph into a
  heading.
- An indented line is a normal paragraph, not code.

## Not interpreted

Lists, tables, code and HTML tags stay as written, and each list item stays on its own
line.

## Dialogue

A line that starts with a dash and a space is dialogue, and its dash becomes `–`. The
author can type `-`, `--`, `—` or `–`. Dashes between spaces in the same line, such as the
ones around the narrator, change too:

| Markdown                      | Book                          |
| ----------------------------- | ----------------------------- |
| `- Hello - she said. - Come.` | `– Hello – she said. – Come.` |

Dashes in other lines, and hyphens inside words, stay as written.

## Quotation marks

Straight quotation marks and apostrophes become curly ones, in the text and in the titles:

| Markdown                    | Book                        |
| --------------------------- | --------------------------- |
| `"Hello," she said.`        | `“Hello,” she said.`        |
| `"He said 'no' to me."`     | `“He said ‘no’ to me.”`     |
| `d'água`, `the boys' room`  | `d’água`, `the boys’ room`  |
| `'tis`                      | `’tis`                      |

- A mark opens a quotation at the start of a text, or after a space, a bracket or another
  opening mark. Otherwise, it closes one.
- A single mark that nothing closes later in the paragraph is an apostrophe.
- Marks that are already curly, and others such as `«»`, stay as written.

## Errors

`bookc check` reads every scene of the book, and reports the ones with an unclosed comment
or that are not UTF-8 text.
