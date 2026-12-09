---
paths:
  - "**/*.{py,pyi,ts,tsx,js,jsx,mjs,cjs,c,cc,cpp,cxx,h,hpp,kt,kts,dart,sh,go,rs,java,sql}"
---

## Comment conventions

Good comments explain why code exists, while clean code explains what it does.

If you have to write a paragraph explaining a 10-line function, the function needs refactoring—not a better comment.

### 1. Explain Intent, Not Mechanics

Never narrate the syntax. A reader can already see what the code is doing; they need to know the business logic or architectural reason behind it.

Bad:

```js
// Increment counter by 1
counter++;
```

Good:

```js
// Skip the header row (index 0) because the CSV parser handles column mapping separately
counter++;
```

### 2. Document Workarounds and Edge Cases

When code looks strange, brittle, or overly specific, it is usually working around a bug, an API quirk, or a hardware limitation. Always leave a comment for the next developer so they don't "clean it up" and reintroduce a bug.

```js
// Safari 17 drops WebSocket connections if no frame is sent within 30s.
// Send a lightweight ping before that limit to keep the session alive.
const KEEPALIVE_INTERVAL_MS = 25_000;
setInterval(() => socket.ping(), KEEPALIVE_INTERVAL_MS);
```

Some constraints live outside the codebase—in hardware specs, third-party bugs, legal regulations, or non-obvious algorithmic tradeoffs. Better naming cannot express external context that is invisible in the syntax.

#### Legal, Regulatory, and Compliance Constraints

Business logic dictated by tax law, GDPR, or financial auditing often uses arbitrary thresholds or retention periods. Naming a constant `GDPR_RETENTION_DAYS = 30` shows what the rule is, but not why that specific legal interpretation applies.

```sql
-- Retain anonymized audit logs for 7 years per SOX Section 802.
-- Do not purge rows where legal_hold = TRUE even after the 7-year window,
-- as active litigation freezes automated deletion schedules.
DELETE FROM audit_logs
WHERE created_at < NOW() - INTERVAL '7 years'
  AND legal_hold = FALSE;
```

#### Non-Obvious Performance and Concurrency Tradeoffs

When optimizing hot paths, developers deliberately avoid cleaner, idiomatic code to prevent memory allocations, cache misses, or race conditions. A comment stops well-meaning contributors from refactoring a fast path into a slow one.

```go
// Pre-allocate slice capacity to avoid repeated heap reallocations inside
// the packet-parsing hot loop (reduces GC pause time by ~40% under 10k RPS).
// Do not replace with a dynamic append loop without re-running BenchmarkIngest.
events := make([]Event, 0, len(rawPackets))
for _, packet := range rawPackets {
    if packet.IsValid() {
        events = append(events, parseEvent(packet))
    }
}
```

#### Warning Against "Obvious" Refactorings

Sometimes the clean, textbook solution fails in production due to subtle ordering dependencies or distributed system behavior. A comment protects a fragile invariant.

```ts
async function disconnectUser(sessionId: string) {
  // MUST revoke the refresh token BEFORE broadcasting the WebSocket logout event.
  // Reversing this order allows fast mobile clients to auto-reconnect and mint a
  // new access token before the revocation write propagates to read replicas.
  await tokenStore.revokeRefreshToken(sessionId);
  await socketServer.emitLogout(sessionId);
}
```

#### Domain-Specific Math and Physics Formulas

Code can express arithmetic operators, but it cannot explain the mathematical derivation, coordinate system conventions, or approximation error bounds behind them.

```c
// Fast inverse square root approximation (Quake III / Lomont constant).
// Accurate to within 0.175% for positive IEEE 754 32-bit floats;
// used here instead of 1.0f / sqrtf(x) because target MCU lacks an FPU.
float fast_inverse_sqrt(float number) {
    int32_t i;
    float x2 = number * 0.5F;
    float y  = number;
    memcpy(&i, &y, sizeof(i));
    i  = 0x5f3759df - (i >> 1);
    memcpy(&y, &i, sizeof(y));
    return y * (1.5F - (x2 * y * y));
}
```

### 3. Use Self-Documenting Code First

Before writing a comment, try expressing the idea through clear naming or smaller helper functions, because a name stays true when the code changes and a comment does not.

#### Extract Complex Conditionals into Predicate Functions

A comment summarizing an `if` statement is a signal to extract a boolean helper function.

Needs a comment:

```python
# Check if user is eligible for senior discount
if user.age >= 65 and user.is_active and not user.is_banned:
```

Self-documenting (no comment needed):

```python
if user.is_eligible_for_senior_discount():
```

#### Replace Section-Divider Comments with Helper Functions

Long functions often use banner comments to separate sequential phases. Breaking those phases into single-purpose functions makes the main function read like a high-level summary.

Before (banner comments organize a monolithic function):

```ts
function processInvoice(rawPayload: unknown) {
  // --- Step 1: Validate payload ---
  if (!rawPayload || typeof rawPayload !== "object") {
    throw new Error("Invalid payload");
  }

  // --- Step 2: Calculate tax and totals ---
  const subtotal = calculateSubtotal(rawPayload);
  const tax = subtotal * 0.08;
  const total = subtotal + tax;

  // --- Step 3: Persist and notify ---
  const saved = db.invoices.insert({ subtotal, tax, total });
  emailService.sendReceipt(saved);
}
```

After (orchestrator function reads top-to-bottom):

```ts
function processInvoice(rawPayload: unknown) {
  const validPayload = validateInvoicePayload(rawPayload);
  const invoiceTotals = calculateInvoiceTotals(validPayload);
  persistAndSendReceipt(invoiceTotals);
}
```

#### Name Intermediate Variables in Regex or Data Transformations

Dense one-liners—especially regular expressions or chained array operations—often require comments to decode what is being matched or transformed.

Before (comment decodes a dense regex):

```go
// Match an ISO date (YYYY-MM-DD) followed by an optional time (HH:MM)
isoDateTime := regexp.MustCompile(`^\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?$`)
```

After (composed sub-patterns document the structure):

```go
const (
	isoDatePattern      = `\d{4}-\d{2}-\d{2}`
	optionalTimePattern = `(?: \d{2}:\d{2})?`
)

isoDateTime := regexp.MustCompile(`^` + isoDatePattern + optionalTimePattern + `$`)
```

#### Use Domain-Specific Types or Enums Instead of Primitive Flags

Boolean flags and raw status codes often need comments at the call site so readers know what `true` or `2` means.

Before (comment clarifies positional arguments):

```java
// Pass true to bypass cache, false to suppress audit logging
userService.fetchProfile(userId, true, false);
```

After (explicit options or enums make the call site clear):

```java
userService.fetchProfile(
    userId,
    CachePolicy.BYPASS_CACHE,
    AuditPolicy.SUPPRESS_LOGS
);
```

### 4. Write Contracts for Public APIs

Use structured docstrings (JSDoc, Javadoc, Python docstrings) on public functions, classes, and modules, because a caller reads the contract, not the body. Focus on:
- Inputs & Outputs: Expected types, units (e.g., milliseconds vs. seconds), and return shapes.
- Side Effects: Does this mutate state, write to a database, or throw specific exceptions?
- Preconditions: What must be true before calling this?

### 5. Use Standardized Action Tags

Use consistent prefixes so IDEs and CI pipelines can index technical debt automatically. Always include context or a ticket number.
- TODO: Missing features or planned improvements (`// TODO(JIRA-402): Replace linear search with binary search once dataset exceeds 10k`).
- FIXME: Known broken behavior that works under current constraints but needs repair.
- HACK: Temporary workaround that violates normal design patterns.

### 6. Keep Comments Synchronized (or Delete Them)

An outdated comment is worse than no comment because it actively misleads the reader. Treat comments as part of the code—when you modify logic in a pull request, update or delete the adjacent comments in the same commit. Avoid commented-out blocks of dead code; rely on Git history instead.
