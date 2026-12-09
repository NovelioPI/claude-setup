## Commit conventions

### Subject

Start with one prefix from the table, a colon, and a space. Add no scope. Then write an imperative verb with a capital letter: "Add", "Fix", "Ignore". End with no period. Cap the subject at 60 characters, prefix included.

| Prefix | Use for |
|---|---|
| `feat` | A new behavior or feature |
| `fix` | A bug fix |
| `refactor` | A code change with no behavior change |
| `docs` | Docs, wiki, README, or comments only |
| `test` | Tests only |
| `chore` | Config, dependencies, build, CI, and anything else |

Example: `fix: Stop the status line from wrapping`

### Body

Write a body only when the subject cannot give the reason. Write bullets, not paragraphs, be concise. Say why the change happened; the diff already shows what changed.

A bug fix always has a body. Its first bullet is `- Root cause: <one sentence>`.

### Trailers

Put trailers last, after one blank line.
