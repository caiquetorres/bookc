# New project

How bookc creates a book project.

Status: draft, implemented as described.

```bash
bookc new <directory> [--title TITLE] [--author AUTHOR] [--language CODE]
```

It creates a small project that can be built right away:

```text
my-book/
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
