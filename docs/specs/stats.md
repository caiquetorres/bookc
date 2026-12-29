# Stats

How bookc counts the words of a book project.

Status: draft, implemented as described.

```bash
bookc stats [directory]
```

```text
The Lighthouse

                       Words    Drafts
Prologue                 925         0
Part I: The Island
1. The Crossing        2,472         9
2. The Keeper          3,799         0
Part II: The Light
3. Morning               989         0
Total                  8,185         9
```

- `directory` is the book project, the current directory by default. It goes through the
  same validation as `bookc check`.
- **Words** counts the text that goes into the book. Comments, headings and the metadata
  header do not count, and neither do titles.
- **Drafts** counts the scenes with `status: draft`, which are not in the first number.
  Files whose name starts with `_`, or that `contents` does not list, are not counted.
- A word is anything between spaces with a letter or a digit in it: `well-known` is one
  word, and a dash alone is none.
- Drafts are not checked for errors. One that cannot be read counts as zero, with a
  warning.
