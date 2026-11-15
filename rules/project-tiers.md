## Project Tiers

Read the `Tier:` line at the top of the project `CLAUDE.md`. With no line, ask me once which tier, then write the line.

### Small

- A new project or a new feature: run the `feature` skill's Intent and Plan steps. Skip Spec. In the plan's Proof, map each `core` outcome in the intent to its check.
- Keep these files out of git: add `docs/features/` to `.git/info/exclude`. Do not commit them.
- Plan any other change in chat.
- Do not use a GitHub Project board, or a plugin the task does not need.

### Large

- A feature (new behavior a user can see, or work that spans sessions) uses the `feature` skill without being asked, and lives in `docs/features/<NNN>-<slug>/`. A fix or small change plans in chat.
- Track each feature as a GitHub issue on a GitHub Project board, one board per repo, named on the `Board:` line in the project `CLAUDE.md`. A fix gets no issue. The issue holds status and a link; the repo holds intent, spec, and plan.
- Label each issue and PR with one or more `area:<subsystem>` labels from the repo's set, and `security` when it touches auth, tenancy, secrets, or untrusted input. A `security` PR runs `security-review` before merge. With no set yet, create one from the source subsystems; skip areas in a one-subsystem repo. Do not add labels for what a board field already holds.
- When work splits into three or more independent parts, say so and suggest a workflow. Start it only after I agree.
