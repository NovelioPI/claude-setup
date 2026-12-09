#!/bin/bash
# PostToolUse hook. Lints the edited Python, notebook, TypeScript, or Rust file and
# passes the findings to Claude as context. Never blocks, because the edit already happened.

command -v jq >/dev/null || exit 0
# NotebookEdit names its file `notebook_path`; the other edit tools use `file_path`.
file=$(jq -r '.tool_input.file_path // .tool_input.notebook_path // empty')
[ -f "$file" ] || exit 0
dir=$(dirname "$file")
HOOK_DIR=$(dirname "${BASH_SOURCE[0]}")
MAX_LINES=40

# Prints the nearest folder at or above the edited file that holds one of the names.
find_up() {
  local d=$dir name
  while [ "$d" != / ]; do
    for name in "$@"; do
      [ -e "$d/$name" ] && { echo "$d"; return 0; }
    done
    d=$(dirname "$d")
  done
  return 1
}

# Ruff rules that cap function size, arguments, branches, or returns. They are
# off because rules/python-conventions.md allows long functions and many arguments.
RUFF_IGNORE=C901,PLR0911,PLR0912,PLR0913,PLR0915,PLR0917

lint_python() {
  local root ruff
  root=$(find_up pyproject.toml ruff.toml .ruff.toml) || root=$dir
  # The project's own ruff matches the version its config was written for.
  if [ -x "$root/.venv/bin/ruff" ]; then ruff=("$root/.venv/bin/ruff")
  elif command -v ruff >/dev/null; then ruff=(ruff)
  elif command -v uvx >/dev/null; then ruff=(uvx ruff)
  fi
  [ -n "${ruff[*]}" ] &&
    "${ruff[@]}" check --no-fix --output-format=concise --quiet --ignore "$RUFF_IGNORE" "$file" 2>/dev/null
  command -v python3 >/dev/null && python3 -I "$HOOK_DIR/block-spacing.py" "$file" 2>/dev/null
}

lint_typescript() {
  local root bin out
  root=$(find_up package.json) || return
  bin=$root/node_modules/.bin
  # Use only a linter the project installed, because npx would download one on every edit.
  if [ -x "$bin/biome" ] && { [ -e "$root/biome.json" ] || [ -e "$root/biome.jsonc" ]; }; then
    # Biome prints a summary even when the file is clean, so print only on failure.
    out=$(cd "$root" && "$bin/biome" lint --colors=off "$file" 2>&1) || echo "$out"
  elif [ -x "$bin/eslint" ]; then
    (cd "$root" && "$bin/eslint" "$file" 2>&1)
  fi
}

lint_rust() {
  local root rel
  command -v cargo >/dev/null || return
  root=$(find_up Cargo.toml) || return
  rel=${file#"$root"/}
  # Clippy checks the whole crate, so keep only the lines for the edited file.
  # In a workspace the paths start at the workspace root, so match the path's end.
  (cd "$root" && cargo clippy --quiet --message-format=short 2>&1) |
    grep -E "(^|/)${rel//./\\.}:[0-9]+:[0-9]+: "
}

case $file in
  *.py | *.pyi | *.ipynb) findings=$(lint_python) ;;
  *.ts | *.tsx | *.mts | *.cts) findings=$(lint_typescript) ;;
  *.rs) findings=$(lint_rust) ;;
  *) exit 0 ;;
esac
[ -n "$findings" ] || exit 0

findings=$(printf '%s\n' "$findings" | head -n "$MAX_LINES")
jq -n --arg ctx "Lint findings in $file:"$'\n'"$findings" \
  '{hookSpecificOutput: {hookEventName: "PostToolUse", additionalContext: $ctx}}'
exit 0
