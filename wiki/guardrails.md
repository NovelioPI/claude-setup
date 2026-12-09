# Guardrails

The hooks and permission rules that block destructive actions, and their known gaps.

## Destructive git

Two layers guard the destructive commands, and the overlap is on purpose.

`hooks/block-dangerous-git.sh` runs as a `PreToolUse` hook on every Bash call and exits 2 to block. It guards `git reset --hard`, `git clean` with a force flag, `git branch -D`, a whole-tree `git checkout` or `git restore`, and `git push` with `--force`, `-f`, or a `+` refspec. It matches each chained segment at its own start, so a guarded string quoted inside another command does not trip it. A prefix such as `sudo`, `env`, `rtk`, or a full git path does not skip it. Without `jq` it blocks every Bash call, by design.

A plain `git push` is **not** guarded, on purpose. A guardrail that blocks a command you use every day teaches you to route around the guardrail. `--force-with-lease` also passes, because it refuses to overwrite unseen commits.

The `permissions.deny` list in `settings.json` is the second layer. It repeats `git reset --hard` and `git clean` with a dash followed later by an `f`, such as `-dfx`, so they stay blocked if the hook file goes missing. It also blocks a dry run whose path holds an `f`, such as `git clean -n -- fixtures`.

## Known gaps

- No hook guards `rm`, `git stash`, or `git restore`. They go through the normal permission mode, and `/rewind` restores only edits made by the edit tools.
