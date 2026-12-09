# Installer

What `scripts/install.sh` checks, and what it installs on its own.

The script is safe to re-run. It installs what needs no sudo and prints the command for the rest.

| Tool | Used by | Installed by the script |
|---|---|---|
| `git` | the clone | no, needs sudo |
| `jq` | the hooks and the status line | no, needs sudo |
| `node`, `npm` | `npx skills` and the language servers | no |
| `uv` | `uvx ruff` in the lint hook when no ruff is installed, and the MLflow MCP server | yes |
| `typescript-language-server` | the LSP plugin, which gives the `LSP` tool to `explorer` | yes, by npm |
| `claude` | the plugins `typescript-lsp` and `context7` | yes, by `claude plugin install` |
| `gh`, `rg` | pull requests, the GitHub Project board, and search | no, optional; a `gh` token without the `project` scope is a blocker |

It adds `alias cc='claude --dangerously-skip-permissions'` to `~/.zshrc` when the shell is zsh, or `~/.bashrc` otherwise, once.

It also tests both directions of the git guard and the context floor in `scripts/probe-context-floor.sh`.
