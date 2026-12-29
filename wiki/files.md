# Files

What each file in this repo does, how it loads, and which skills are tracked.

## Every file

| Path | Purpose |
|---|---|
| `settings.json` | Model, effort, output style, permission rules, hooks, status line |
| `CLAUDE.md` | How Claude works in every project: human approval, clear writing, generalization, execution, compaction. Chat shape lives in the output style |
| `rules/simple-words.md` | Plain words for commit messages, code comments, and docs |
| `rules/simple-words.local.md` | Words the user named on this device; gitignored |
| `rules/commits-conventions.md` | Commit subject, body, and trailer rules |
| `rules/naming-conventions.md` | Names in code and file names |
| `rules/comments-conventions.md` | When and how to write a code comment |
| `rules/python-conventions.md` | Python and notebook shape and layout |
| `rules/docs-conventions.md` | Style for a document a person reads |
| `output-styles/no-slop.md` | Active chat output style: answer first, give judgment not a survey, leave room to reply; based on noslopgrenade.com |
| `output-styles/plain-style.md` | Earlier output style, not active: answer first, tables only to compare, simple English |
| `output-styles/i-have-adhd.md` | Output style, not active: result or decision first, numbered steps, state restated each turn; based on ayghri/i-have-adhd (MIT) |
| `licenses/i-have-adhd.txt` | MIT notice for `i-have-adhd.md` |
| `hooks/block-dangerous-git.sh` | `PreToolUse` guard: blocks unrecoverable git commands |
| `hooks/explorer-readonly.sh` | `PreToolUse` guard for the `explorer` and `researcher` agents: allows read-only Bash commands |
| `hooks/lint-edited-file.sh` | `PostToolUse` step: lints the edited file with ruff and `block-spacing.py` (Python and notebooks), the project's biome or eslint (TypeScript), or cargo clippy (Rust), and passes the findings to Claude as context; never blocks. Ruff's size and argument limits are off, to match `rules/python-conventions.md` |
| `hooks/block-spacing.py` | Reports a Python block with no blank line before or after it; checks each code cell of a notebook and skips magic and shell lines |
| `hooks/notify.sh` | Notification hook: Linux notification, Windows toast, or a bell |
| `skills/adr/` | `adr`: records an architecture decision in `docs/adr/NNNN-title.md` from the user's template, after approval; keeps an index and marks a replaced ADR as superseded. Adapted from affaan-m/ECC (MIT) |
| `templates/readme.md` | README template that `rules/docs-conventions.md` points to; sections marked `(optional)` may be deleted |
| `skills/attribution/SKILL.md` | `/attribution on` or `off`: sets `attribution` in `settings.json` |
| `skills/memory-dashboard/` | `/memory-dashboard`: a local page to read, edit, and delete auto-memory files from every project; stops when the tab closes, or on `/memory-dashboard stop` |
| `skills/verify-this/`, `skills/control-ui/`, `skills/control-cli/`, `skills/deslop/` | Claim verdicts, browser and terminal drivers, code cleanup; copied from `cursor/plugins` `cursor-team-kit` (MIT) |
| `skills/create-verification-skill/`, `skills/maintain-verification-skill/` | Generate and audit a project `verify-<app>` skill; copied from `cursor/plugins` `pstack` (MIT), paths changed to `.claude/` |
| `skills/tdd/` | `tdd`: red-green loop at agreed seams, only on `/tdd`; copied from `mattpocock/skills` commit `3f59913` (MIT) |
| `agents/verifier.md` | Fresh-context Sonnet subagent that checks claims a test cannot prove with `verify-this`, a fixed tool list with no edit tools |
| `agents/explorer.md` | Read-only subagent that searches the code and returns a report of 400 words or less |
| `agents/researcher.md` | Read-only subagent for web and doc research; a short tool list keeps its start context small |
| `statusline-command.sh` | Status line: model, account email, effort, cache, usage bars, and a `/compact` hint |
| `scripts/install.sh` | Set up a new device; safe to re-run |
| `scripts/test-explorer-readonly.sh` | Regression test for `hooks/explorer-readonly.sh`: pipes inside quotes, and commands it must block |
| `scripts/test-memory-dashboard.sh` | Regression test for the memory dashboard server: token and host checks, path safety, stale saves, index cleanup, reuse, and idle stop |
| `scripts/probe-context-floor.sh` | Check that `rules/` stayed small and the guide pointer fires |
| `wiki/` | These detail pages; `README.md` links to each one |
| `LICENSE` | MIT |

## How rules load

Claude Code auto-loads every file under `rules/` with no import line needed. `simple-words.md`, `simple-words.local.md`, `commits-conventions.md`, and `naming-conventions.md` load in every session. `comments-conventions.md`, `python-conventions.md`, and `docs-conventions.md` have `paths:` frontmatter. Each loads only when Claude reads or edits a matching code, Python, or Markdown file. A Bash heredoc write does not trigger them.

An output style file does nothing on its own. `settings.json` activates one with `"outputStyle": "no-slop"`.

## Skills

This repo tracks the skills written here, `attribution` and `memory-dashboard`, and MIT-licensed copies: `adr`, `tdd`, `verify-this`, `control-ui`, `control-cli`, `deslop`, `create-verification-skill`, and `maintain-verification-skill`. Each copy keeps its LICENSE. Other skills are other people's work, so they are not redistributed.

| Skill | Source |
|---|---|
| `impeccable`, and the `agents/impeccable-*.md` it dispatches | installed separately, not tracked here |

`~/.claude/skills/` is otherwise excluded, with a negation for each tracked skill. Every entry is a real directory, never a symlink.

## Notes

- `settings.json` carries no secrets and no tokens. Machine-local settings live in `settings.local.json`, which is not tracked.
- `hooks/notify.sh` sends a WinRT toast under the registered Windows PowerShell AppId. A `NotifyIcon` balloon does not work: Windows 11 accepts the call, returns success, and shows nothing.
- This repo excludes `~/.claude/projects/*/memory/`. Those memory files are tied to session-specific paths on the machine that wrote them.
