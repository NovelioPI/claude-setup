## Naming conventions

These rules cover names in code and file names.

### Style

Follow the names the project already uses. Where it has no pattern, follow the language's standard guide: PEP 8 for Python, Effective Dart for Dart. Do this because a name that breaks the local pattern makes the reader stop and check whether it means something different.

### Code

- Match the length of a name to its scope, because a name the whole module reads has no nearby context to explain it. A loop index in a ten-line scope can be `i`.
- Do not encode a type in a name, because the name lies when the type changes: `users`, not `user_list` or `strName`.
- Do not abbreviate by deleting letters, because a reader who cannot say a name out loud cannot discuss the code: `count`, not `cnt`. Common short forms such as `id`, `url`, and `http` are fine.
- Use one word for one concept across the code, because the reader assumes different words mean different things. For example: Do not mix `fetch`, `get`, and `load` for the same action.
- Name a function that acts with a verb, `send_invoice`, and a boolean as a yes-or-no question, `is_ready` or `has_access`, because the call site then reads as a sentence.
- Name a class for what it is, not `Manager`, `Helper`, or `Util`, because those names say nothing about the job and attract unrelated code.
- Name a magic number as a constant, because an unexplained literal forces the reader to work out its meaning. In a notebook, a number used once can stay in the code, because the cell output shows its effect next to it.

### Files

- Name a file after the one thing it holds, its main class, feature, or topic, because a reader finds code by file name.
- Do not name a file `utils`, `helpers`, `misc`, or `common`, because a generic name attracts unrelated code until the file has no topic.
- Name a test file in the pattern the test runner finds, such as `test_*.py`, `*.test.ts`, or `*_test.dart`, because a test file outside the pattern never runs.
