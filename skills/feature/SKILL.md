---
name: feature
description: Turn an idea into docs/features/<NNN>-<slug>/ with intent.md, spec.md, and plan.md, then build and verify it. Runs only when the user types /feature.
disable-model-invocation: true
---

# Build a feature

Each feature lives in `docs/features/<NNN>-<slug>/` in the project. `<NNN>` is the next number: the highest in `docs/features/` plus one, zero-padded to three digits (`001`, `002`). Never renumber a folder. Fill the templates in `templates/` and follow `rules/doc-style.md`.

| Step | Writes | Then | Board status |
|---|---|---|---|
| 1 Intent | `intent.md` | Stop. The user accepts it. Commit it | Create the issue, add it: Planning |
| 2 Spec | `spec.md` | Stop. The user accepts it. Commit it | Planning |
| 3 Plan | `plan.md` | Stop. The user accepts it. Commit it | Ready |
| 4 Build | code and tests | Verify, then set the plan to `done` and commit | Building, Verifying, Done |

Each file has a `Status:` line: `draft`, `accepted`, or `done`. Change it only at the step that says so. Each accepted file gets its own commit, so the git log records who asked for what and who accepted it.

If a folder for the feature already exists in `docs/features/` (match the slug, ignore the number), read it and resume at the first file that is not `accepted`.

## Mode

| Call | Mode | `Board:` line in `intent.md` |
|---|---|---|
| `/feature <idea>` | Local: the files in `docs/features/` only | `local` |
| `/feature --board <owner>/<number> <idea>` | GitHub Project: an issue, board statuses, and labels | `<owner>/<number>` |

Write the `Board:` line in step 1. On resume, read the mode from that line. In local mode, skip every step that touches the issue, the board, or `gh`.

## Board

Board mode only. The GitHub issue holds the status and a link. The files hold the content. The board is the GitHub Project on the `Board:` line in `intent.md`. Set the status in the same step that changes a `Status:` line:

```bash
gh project item-edit <number> --owner <owner> --url <issue-url> --field Status --value <status>
```

When the issue and a file disagree, the file wins: set the issue to match it. If a `gh` call fails, report it and go on; never let a tracker error block the feature.

If the board's Status field lacks Planning, Ready, Building, Verifying, or Done, name the missing ones and ask the user to add them in the board settings. Do not edit the field yourself: another agent may share the board.

When the board has an Agent field, set it to Claude when the issue goes to Building. Leave an item another agent owns alone.

Label each issue with one or more `area:<subsystem>` labels from the repo's set, and `security` when it touches auth, tenancy, secrets, or untrusted input. With no set yet, create one from the source subsystems; skip areas in a one-subsystem repo. Do not add labels for what a board field already holds.

If the project has no `CLAUDE.md`, follow the project CLAUDE.md rule in the global `CLAUDE.md` before step 1.

## Split first

Count the independent subsystems. Three or more means the idea is several features. Name them, say how they relate and in what order, then run this skill on the first one only.

## 1 Intent

Run three passes in chat, then write `intent.md` once.

### Widen

An idea carries **stated** features and **implied** ones. The implied ones are the reason for this pass.

| Step | Do |
|---|---|
| 1 | List the features the prompt states |
| 2 | List the features those first ones force, and say what forces each |
| 3 | Name the user action that triggers each feature |
| 4 | Mark each `core`, `later`, or `refused` |

A `refused` row carries its reason. Expect at least one, but do not invent one. The marked list goes in Proposed outcome.

### Ground

Turn each assumption into a checked fact, and put the facts in Constraints.

| Source | Reach it with |
|---|---|
| This repo | `grep` and a read of the file; the `explorer` agent for more than 3 files |
| The environment | `package.json`, a config file, `--help` output |
| An external contract | the owner's own documentation |

Mark a claim you could not check as `unverified`. A guessed claim is a defect that survives into the plan. Dispatch a research subagent only for an `unverified` claim that blocks a decision.

### Narrow

Write the decisions that block the work in Open questions, as the table in the template. A question with one surviving answer is a fact: put it in Constraints instead. Order rows so each row's `Depends on` sits above it.

### Close

Scan the file for `TBD`, an empty cell, and two rows that contradict each other. Fix them inline. Ask the Open questions in chat, up to four rows each round, in table order. Record each answer in its row. A question the user wants to leave open stays, marked `carried`.

Ask the user to accept the intent. On acceptance:
1. Create the issue with `gh issue create`: the intent title, the labels from Board, and a body that links `docs/features/<NNN>-<slug>/` on the repo's default branch. Add it with `gh project item-add <number> --owner <owner> --url <issue-url>`, then set it to Planning.
2. Write the issue URL in the `Issue:` line, set `Status: accepted`, and commit: `docs: Add intent for <slug>`.

## 2 Spec

Write `spec.md` from the accepted intent.

Write each line in Behavior as a falsifiable claim: a condition and an observable result. The verifier checks these claims, so a claim no one can observe is a defect.

List in Concerns every place the spec cannot meet a constraint, or two constraints conflict. Do not resolve a concern by guessing.

Before you ask for acceptance, answer in chat:
- Does the spec solve the Problem in `intent.md`?
- Is each `carried` open question answered here, or carried forward in Concerns?

Walk the user through Concerns first. On acceptance, set `Status: accepted` and commit: `docs: Add spec for <slug>`.

## 3 Plan

Read the code the change touches, without editing. Write `plan.md`.

In Proof, map every Behavior claim to its check: a test name, or a verifier run with its surface (`control-ui`, `control-cli`, or the project's `verify-<app>`). A claim with no check means the plan is not done.

Question the plan before you show it, and put the answers in Risks and Options not taken:
- What could this change break?
- Which step is the riskiest?
- Which other approaches did you reject, and why?

The plan is done when someone who never saw this conversation could build the change from the plan alone. Ask the user to accept it. On acceptance, set `Status: accepted`, commit: `docs: Add plan for <slug>`, and set the issue to Ready.

## 4 Build

Set the issue to Building, then follow Order of work. When the build departs from the plan, update `plan.md` in the same commit as the code that departs, and say so in the commit body.

When all work is done, set the issue to Verifying and run the Independent check in Verification against every claim in Proof, with `Run: feature`. On any `NOT VERIFIED` or `INCONCLUSIVE`, set it back to Building and fix. When every claim is `VERIFIED`, set the plan to `Status: done`, commit it with the last change with a `Closes #<n>` trailer, and set the issue to Done. Post the verifier's verdicts and evidence paths as a comment on the issue with `gh issue comment`.

## Verification

### Proof

- Check the real artifact, not a proxy. "It compiles" and "the tests pass" do not prove what a user sees.
- Script each check so anyone can run it again. Keep its output.
- When a result surprises you, suspect how you observed it before you suspect the system.

### Order

- Split work into small units. Each unit ends in a passing check before the next one starts.
- For a bug, write the failing test first. Show that it fails for the intended reason, and commit it. Then fix the code without editing that test.

### Tests

A test must fail when the behavior breaks, and pass when only the internals change. Take the expected value from the requirement, not from the code.

### Independent check

Run the `verifier` agent once when the build is done, with `Run: feature`. During the build, run it also for a claim that needs a screenshot, a UI or TUI flow, a CPU or memory profile, or service logs. For a claim that a test, a type check, or a command output proves, run that command yourself and show its output.

Give it the claims only: the Behavior claims in `spec.md`. Do not give it your account of the work. Report its verdicts and evidence paths. Run it on the uncommitted change, before the commit. A verdict counts only while `HEAD` and the hash of `git diff HEAD` match its `Commit:` and `Diff:` lines. `NOT VERIFIED` or `INCONCLUSIVE` on any claim means the feature is not done.
