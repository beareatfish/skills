# ADR-Worthiness Triggers

A shared reference for any pipeline skill that surfaces or evaluates ADR candidates. Currently consumed by `/to-implementation` Convergence Check #8; planned for `/decompose-design` Open Items review.

## Base test (three conditions, per [grill-with-docs/ADR-FORMAT.md](../grill-with-docs/ADR-FORMAT.md))

All three must be true for an ADR:

1. **Hard to reverse** — cost of changing your mind later is meaningful
2. **Surprising without context** — a future reader will wonder "why this way?"
3. **Real trade-off** — genuine alternatives existed; one was picked for specific reasons

Past field experience (cdc project, spec v3 → v4 transition): LLM judgment of condition 1 is the most common false-negative. Clean re-runs miss ADR-worthy items by dismissing them as "implementation detail" or "mechanical lock". The categories below codify decisions that are **presumed** to satisfy condition 1.

## Default-ADR-worthy categories

Any decision touching one of these is presumed condition 1 = true. Tag `[ADR candidate]` unless you can explicitly argue away both condition 2 (surprising) AND condition 3 (alternatives) — with named alternatives, not hand-waves.

### 1. Persistent schema / wire format
SQL DDL, FDB key layout, binary encoding (chunk headers, message framing), file format on object storage, protobuf field numbers, on-disk serialization. **Once data is written under this format, change requires migration.**

### 2. External identifier format
Any ID that ends up in FDB keys, RPC payloads, log files, operator scripts, monitoring dashboards. Separator characters, length conventions, namespacing rules. **Post-ship change is a coordinated breaking change.**

### 3. User-facing surface
SQL grammar additions, CLI subcommand shape, REST endpoint URL, GUC name, public Go/C exported API symbol. **Deprecation has user-visible cost; can't be silently changed.**

### 4. Cross-language / cross-process ABI
Codegen contract (`.proto`, `.yml`, IDL), serialization format, message numbering, struct field ordering for shared headers. **Both producer and consumer build against the same source.**

### 5. Novel infrastructure choice with no in-tree precedent
First CREATE TABLE in a namespace that previously had only views; first goroutine in a new role; first GUC of a new class; first use of a new third-party library. **Sets the path future leaves will follow** — and future devs will copy it without thinking.

## The hand-wave failure mode

Common dismissals that are NOT acceptable for items matching the categories above:

- "implementation detail" — categories 1–5 are contracts, not implementation
- "mechanical lock" / "SIGSEGV-driven" — even forced choices satisfy all three conditions when alternatives existed and the forced path now binds future readers
- "operational tuning" — only true for default values of reversible config, not for category 1–5 structure choices
- "no real alternatives" — when used as a one-liner; must **name** at least two alternatives and explain why each was rejected, in writing, in the doc

If a category-match item is to be dismissed, the dismissal must include:
- At least 2 named alternative approaches considered
- Concrete reason each alternative was rejected (cost, performance, complexity, etc.)
- Why the chosen path is structurally easier than alternatives, not just "we picked it"

Anything short of this → keep the `[ADR candidate]` tag.

## Edge cases (not ADR-worthy)

- **Default values** of an already-introduced GUC/config flag (reversible). The *introduction of the new GUC* in category 5 territory IS ADR-worthy; the default value usually isn't.
- **Library choice within an existing dependency family** (e.g., choosing one HTTP client when several are already in the repo). ADR-worthy only when crossing into category 4 (new IDL) or 5 (first of class).
- **File / directory placement** of a new function. Organizational, not architectural.
- **Test framework choice** when following project precedent. ADR-worthy only when deviating from precedent.

## Tagging convention

```
- **[ADR candidate]** {Open Item title}: {which of the 5 categories matches, in one phrase}
- **[ADR candidate (uncertain)]** {Open Item title}: {why borderline}
```

Tagged items must be resolved before a leaf can be declared `Status: ready`:
- Write the ADR via `/grill-with-docs` (canonical path) — places it under `docs/adr/000N-slug.md`
- OR explicitly downgrade with the alternatives-and-rationale write-up above, recorded in Execution Log or Open Items

## Hooks from skills

| Skill | Hook |
|---|---|
| `/decompose-design` self-grill (planned) | When writing each module's Open Questions, review against this trigger list. Tag in design.md so the implementation phase doesn't have to re-discover. |
| `/to-implementation` Convergence Check #8 | Review Open Items + `## Implementation-Driven Design Changes` against this list before checkpoint. Tag survivors. |
| `/to-build` pre-flight | Refuse to declare leaf `done` if any `[ADR candidate]` tag remains unresolved. |
| `/grill-with-docs` ADR offering | Use the matched category as the first-paragraph framing of the ADR's Context section. |
