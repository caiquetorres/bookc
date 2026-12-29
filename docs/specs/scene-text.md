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
status: revised
---
```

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

Lists, tables, code and HTML tags stay as written. In particular, `- Hello` is kept with
its hyphen, since dialogue is often written that way. Each list item stays on its own
line.

## Errors

`bookc check` reads every scene of the book, and reports the ones with an unclosed comment
or that are not UTF-8 text.
