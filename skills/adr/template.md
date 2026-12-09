# ADR-XXXX: [Short title of the problem and the solution]

* **Status:** [Proposed | Accepted | Deprecated | Superseded by [ADR-YYYY](YYYY-title.md)]
* **Date:** YYYY-MM-DD
* **Deciders (optional):** [Everyone involved in the decision, for example @jane-doe, Core Backend Team]
* **Technical story (optional):** [Link to the ticket or issue, for example PROJ-123]

## Context and problem statement

[Two to four sentences. What forces are at play: technical, business, team speed, compliance? End with the question this decision answers.]

## Decision drivers (optional)

* [Driver 1, for example: must handle 10k writes per second]
* [Driver 2, for example: the team already knows SQL well]
* [Driver 3, for example: a 4-person team must be able to run it]

## Considered options

1. **[Option 1 name]**
2. **[Option 2 name]**
3. **[Option 3 name]**

## Decision outcome

**Chosen option:** "[Option X name]", because [a short reason that points back to the decision drivers].

### Consequences

* **Good:** [For example: no separate cache invalidation code.]
* **Bad:** [For example: needs index tuning once the table passes 500M rows.]
* **Neutral (optional):** [A side effect that is neither good nor bad, for example: developers must learn library X.]

## Pros and cons of the options (optional)

### [Option 1 name]

[One sentence on how this option works.]

* **Good:** [Advantage]
* **Bad:** [Disadvantage]

### [Option 2 name]

[One sentence on how this option works.]

* **Good:** [Advantage]
* **Bad:** [Disadvantage]
