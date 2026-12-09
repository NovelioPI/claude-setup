---
name: adr
description: Record an architecture decision as a numbered file in docs/adr/, with context, options, the chosen option, and consequences, plus an index. Use when the user says "record this decision" or "ADR this", chooses between frameworks, databases, or patterns, or asks why the code is built a certain way.
---

# Architecture decision records

Record a decision when it is made, as a file next to the code, because a reason that lives only in a chat or a PR comment is lost.

Adapted from `skills/architecture-decision-records` in affaan-m/ECC (MIT, see `LICENSE`). The template is the user's own, in `template.md`.

## When to use

- The user says "record this decision" or "ADR this".
- The user picks one of several real options: a framework, a library, a pattern, a database, or an API design.
- The user says "we decided to..." or "we use X instead of Y because...".
- The user asks "why did we choose X?": read the existing ADRs.

When a decision only shows in the conversation, offer to record it. Do not write an ADR without the user's yes.

Record a decision only when it is hard to undo, or when a reader would ask why later. Do not record naming or formatting choices.

## Write a new ADR

1. **Set up, the first time only.** When `docs/adr/` does not exist, ask before you create it. Then create `docs/adr/README.md` with the index header below, and copy `template.md` to `docs/adr/0000-template.md`.
2. **Find the decision.** Name the one choice being made.
3. **Collect the context.** What problem started this? What limits apply? Ask the user only for a fact you cannot find in the code or the conversation.
4. **List the options.** Include each option that was rejected, and why.
5. **State the consequences.** Write the good and the bad. Every decision has a cost.
6. **Pick the number.** Take the highest number in `docs/adr/` and add one, padded to four digits.
7. **Show the draft.** Fill `template.md`. Keep each section without `(optional)`; fill or delete each `(optional)` part, and remove the mark. Show the draft to the user. Write `docs/adr/NNNN-short-title.md` only after the user approves it. If the user says no, write nothing.
8. **Update the index.** Add a row to `docs/adr/README.md`.

## Replace an old decision

An accepted ADR is never edited, because it is the record of why the code looks the way it does. When a decision changes:

1. Write a new ADR, as above. In its context, link the ADR it replaces.
2. In the old ADR, change only the status line to `Superseded by [ADR-NNNN](NNNN-short-title.md)`.
3. In the index, set the old row's status to `superseded by NNNN`, and add the new row.

## Answer "why did we choose X?"

1. When `docs/adr/` does not exist, say "No ADRs found in this project", and offer to start one.
2. Search the index in `docs/adr/README.md` for the topic.
3. Read the matching ADRs, and give their context and decision.
4. When nothing matches, say so, and offer to record the decision now.

## Index

```markdown
# Architecture decision records

| ADR | Title | Status | Date |
|---|---|---|---|
| [0001](0001-use-postgresql.md) | Use PostgreSQL for orders | accepted | 2026-01-15 |
| [0002](0002-rest-over-graphql.md) | REST over GraphQL | superseded by 0003 | 2026-01-20 |
| [0003](0003-graphql-gateway.md) | GraphQL gateway for the mobile app | accepted | 2026-03-02 |
```

## Status

| Status | Means |
|---|---|
| proposed | Under discussion; not yet followed |
| accepted | In effect; the code follows it |
| deprecated | No longer relevant, for example the feature was removed |
| superseded | A newer ADR replaces it; always link the newer one |

## A good ADR

- Be specific: "Use Prisma ORM", not "use an ORM".
- Give the reason. The reason matters more than the choice.
- List the rejected options, because a later reader will suggest them again.
- Keep it short: readable in two minutes. A context of more than 10 lines is too long.
- Write in the present tense: "We use X", not "We will use X".
- When you record an old decision, use the date it was made, and say that it was recorded later.
- Follow `rules/docs-conventions.md`.
