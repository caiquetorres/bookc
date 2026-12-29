# New project

How bookc creates a book project.

Status: draft, implemented as described.

```bash
bookc new <directory> [--title TITLE] [--author AUTHOR] [--language CODE]
```

It creates a small project that can be built right away:

```text
my-book/
├── .github/
│   └── workflows/
│       └── revision.yml
├── .gitignore
├── bookc.yaml
└── manuscript/
    └── ch-01/
        └── sc-001-first-scene.md
```

- `directory` has to be new or empty, so the command never touches existing files. `.` is
  the current directory.
- The title defaults to the name of the directory: `my-book` becomes `My book`.
- Without `--author` or `--language`, `bookc.yaml` has a commented example of the setting.
- `bookc.yaml` also has commented examples of a front and a part.
- The scene is a short text to replace. It is not a draft, so it shows in the first build.
- `.gitignore` leaves out `build/`. The command does not create a git repository.
- Exits with 0 when the project is created, and with 1 when it is not.

## Revisions

`revision.yml` is a GitHub Actions workflow that publishes a snapshot of the book. It only
runs when the `rev` branch is pushed:

```bash
git push origin HEAD HEAD:rev
```

- It checks the book, builds it as `pdf`, `epub` and `docx`, and publishes a release with
  the files, named `rev-1.pdf` and so on.
- The number is the one of the highest `rev-` tag plus one. The tag is created with the
  release, in the last step, so a book with problems does not use up a number.
- It installs the version of bookc that created the project, from the tag of that version
  on GitHub. So each version of bookc needs a tag, such as `v0.1.0`.
- Outside GitHub the file has no effect, and it can be deleted.
