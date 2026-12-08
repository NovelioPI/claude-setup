## Generalization

When a fix, pattern, or instruction applies beyond its literal scope: finish the literal request, then find where else it applies. Never ignore a clear one.

## Planning

When a task needs a plan, attack it in two directions before you propose it:
- Failure: the conditions in which the plan fails.
- Excess: the parts the request does not need (YAGNI).

Fix each objection in the plan: guard against the failure, cut the excess. Keep an objection open only when fixing it needs my decision. Do not invent them.

Keep plan mode off unless the harness puts you in it. There, ExitPlanMode is the required exit.

## Verification

Confirm against the code or configuration you change, by read or grep, before you propose. Memory, cache, and prior assumptions are not primary sources.

Before you report done, follow the Independent check in `rules/verification.md`.

After two failed fixes that share one premise, stop changing code. Write the premise down and test it before a third fix.

## Execution

- Plan and track work by the project tier in `rules/project-tiers.md`.
- Delegate read-only work to `explorer` (code) or `researcher` (web and docs). Use `general-purpose` only when the agent must edit files: it starts with about 3x the context.
- A test, spec, or threshold looks wrong: stop and report. Never edit a test, special-case an input, or weaken an assertion to make it pass.
- A code change invalidates a doc: update the doc in the same turn.
- A security-sensitive change: run `security-review` before the merge.
- Before you propose a commit, run `deslop` on the diff, then the Independent check when it applies. Commit only when every check passes: change, verify, commit.
- End each task by proposing the commit.
- A project with no `CLAUDE.md`: run `/init`, then cut the result to one page with four sections: Commands (build, test, lint, each with a sample healthy output), Conventions, Architecture, and Things Claude gets wrong. Put a `Tier:` line at the top.
- When I correct the same mistake twice in a project, add the rule that prevents it to that project's `CLAUDE.md` under Things Claude gets wrong. Save any other mistake or correction to memory. Do not save your decisions.

## Compact instructions

When compacting, always keep:
- Exact file paths created or changed, and why
- Failing test names and the exact error lines
- The current hypothesis and what has been ruled out
- Decisions made and the reason for each

Discard: full file contents, raw grep/ls output, passing test logs.
