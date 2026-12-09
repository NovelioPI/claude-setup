---
paths:
  - "**/*.md"
---

## Docs conventions

These rules cover a document a person reads: `README.md`, a file under `docs/`, and any doc the user asks for. Words follow `simple-words.md`.

### Files

Sort docs by what the reader wants to do, not by how the code is built, because a reader who is fixing a bug should not have to read theory first. This is the Diátaxis framework.

| Folder | Reader wants to | Holds | Example |
|---|---|---|---|
| `docs/tutorials/` | Learn | Lessons in order, `01-getting-started.md` | "Build your first REST API in 10 minutes" |
| `docs/how-to/` | Finish a task | Steps for one task | "Configure OAuth2 with Google" |
| `docs/reference/` | Look up a fact | Specs generated from the code | API endpoints, CLI flags, environment variables |
| `docs/explanation/` | Understand why | Design and trade-offs | "Why we chose an event-driven architecture" |
| `docs/adr/` | Know what was decided | Decision records, `0001-use-postgresql.md` | "Use PostgreSQL for orders" |
| `docs/assets/` | See it | Diagrams and screenshots | `architecture.svg` |

- Every project has a `README.md`, written from `~/.claude/templates/readme.md`, because the README is the first file a reader opens.
- Add `CONTRIBUTING.md`, `CHANGELOG.md`, or `CODEOWNERS` only when the user asks, because each one is one more file to keep up to date.
- Keep docs as Markdown in the same repo as the code, because a doc in the repo is diffed and reviewed with the code it describes.
- Generate a reference from the code: OpenAPI for REST, docstrings with Sphinx for Python, TSDoc for TypeScript, Godoc for Go. Do not write one by hand, because a hand-written reference is wrong after the next code change.
- Write an ADR with the `adr` skill. Never edit an accepted ADR: write a new one that supersedes it, because the old record is the reason the code looks the way it does.

### Content

- Put a working example in the first screen of a README or a guide, because a developer wants to see the code run before reading why it is built that way.
- Make every command and code block copy-pasteable, and run it before you write it down, because a reader pastes it as it is.
- Mark each value the reader must change as `<YOUR_API_KEY>`, because an unmarked value looks real.

### Shape

- Start with a title and one sentence that says what the file is for, because the reader decides from the first lines whether this is the file they need.
- Choose headings that fit the content, and do not force a fixed list of sections, because an empty or padded section hides the parts that matter. A template is the exception: keep each section without `(optional)`. Fill or delete each `(optional)` part, and remove the mark.
- Show two or more items with the same attributes as a table, because a column lets the reader compare one attribute at a glance.
- Show steps that must run in order as a numbered list, because the number tells the reader where they are.

### Sentences

- Keep a sentence to 20 words or fewer, and a paragraph to three sentences or fewer, because a short sentence is easier to read for a non-native reader and a translation tool. Write a long explanation as many short sentences, not one long one.
- Use the active voice, because it names who does the action: "the hook blocks the push", not "the push is blocked".
- Write the full form, "do not", not "don't", for the same reader.

### Math and theory

| Need | Tool |
|---|---|
| An equation | A display block, one equation on each line |
| Symbols | A table with Symbol, Meaning, and Unit |
| A defined term | A table at the top with Term and Plain meaning |
| A derivation | A numbered list, one step on each line |

Use these, because a table explains each symbol once, and the sentence no longer needs a clause for each letter.

### Emoji

Do not use emoji. Write the word, such as "pass", "fail", or "warning", because a word reads the same in every font, terminal, and screen reader.
