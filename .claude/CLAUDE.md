# bookc

A book compiler. Command-line tool written in Python, in a public repository.

## Development

Python 3.14 or newer, with pip, venv, ruff and pytest.

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'   # install
.venv/bin/pytest                    # test
.venv/bin/ruff check .              # lint
.venv/bin/ruff format .             # format
.venv/bin/bookc check examples/the-lighthouse         # validate a book
.venv/bin/bookc build examples/the-lighthouse -f txt  # build a book
```

Run the tests, the linter and the formatter before calling a change done.

## Language

Everything in the repository is written in English: code, comments, documentation,
CLI output, error messages, commits, pull requests and these Claude files. This holds
even when the conversation with the user is in another language.

## Specs

Specs live in `docs/specs/`. Read the relevant one before implementing, and do not
implement anything a spec still marks as proposed or open.

- `docs/specs/book-project.md`: what a book project is, how it is recognized from its
  YAML config, and how its Markdown files are found.
- `docs/specs/new-project.md`: the command that creates a book project.
- `docs/specs/scene-text.md`: how the Markdown of a scene becomes the text of the book.
- `docs/specs/stats.md`: how the words of a book are counted.
- `docs/specs/build.md`: the build command, its steps and its output formats.

## Not decided yet

Ask before assuming any of these. Once one is decided, remove it from this list and
record the decision in this file.

- Output formats besides `txt`, `docx`, `epub` and `pdf`
- Distribution (where and how bookc is published)

## License

MIT, in `LICENSE`. The fonts in `src/bookc/fonts/` stay under the SIL Open Font License:
keep `OFL.txt` next to them, and do not relicense them.

## Public repository

- Never commit secrets, personal data or local machine paths.
- Do not use excerpts from copyrighted books as examples or test fixtures; use original
  or public domain text.
- Personal Claude configuration goes in `.claude/settings.local.json` or
  `CLAUDE.local.md`, both ignored by git.
