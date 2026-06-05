# ADR-Worthiness Triggers

A shared reference for any pipeline skill that surfaces or evaluates ADR candidates. Currently consumed by `/to-implementation` Convergence Check #8; planned for `/decompose-design` Open Items review.

## Base test (three conditions, per [grill-with-docs/ADR-FORMAT.md](../grill-with-docs/ADR-FORMAT.md))

All three must be true for an ADR:

1. **Hard to reverse** — cost of changing your mind later is meaningful
2. **Surprising without context** — a future reader will wonder "why this way?"
3. **Real trade-off** — genuine alternatives existed; one was picked for specific reasons

Past field experience (cdc project, spec v3 → v4 transition): LLM judgment of condition 1 is the most common false-negative. Clean re-runs miss ADR-worthy items by dismissing them as "implementation detail" or "mechanical lock". The categories below codify decisions that are **presumed** to satisfy condition 1.

## Default-ADR-worthy categories

Any decision touching one of these is presumed condition 1 = true. Tag `[ADR candidate (<qualifier>)]` per the "Tagging convention" section below — pick the qualifier using the 5-step decision tree — unless you can explicitly argue away both condition 2 (surprising) AND condition 3 (alternatives) with named alternatives, not hand-waves.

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

## Edge cases (NOT ADR-worthy)

The categories above frequently get over-applied. These items are explicitly NOT ADR-worthy unless they cross into category 1/4 territory more deeply than at first glance:

- **Default values of any GUC / config flag** — reversible by definition. Examples: `cdc.pull_max_records = 256`, `cdc.timeout_ms = 5000`, `subscriber_failure_lag_threshold_bytes = 5GB`. These are operational tuning. The *introduction* of a new GUC class can be category 5; the *value* almost never is.
- **Numeric thresholds chosen heuristically** — timeouts, batch sizes, lag thresholds, retry counts. Operational defaults, not architecture.
- **Operator workflow / recovery policies that follow project convention.** Example: "failed subscribers must be manually unregistered before re-registering." NOT ADR-worthy unless it's a *deliberate deviation* from the project's existing recovery convention.
- **Library choice within an existing dependency family** (e.g., picking one HTTP client when several are already in the repo). Crosses into ADR territory only when introducing a new dependency *family* (category 4 IDL or category 5 first-of-class).
- **File / directory placement** of a new function. Organizational, not architectural.
- **Test framework choice** when following project precedent. ADR-worthy only when deviating.
- **"First of its kind" claims that are trivial variations.** Adding the Nth Routine to an existing Routine framework is not "novel infrastructure" — it's a new *instance* of an existing kind, not a new *kind*. Category 5 requires the kind to be genuinely new (a new framework, namespace, persistence model), not just an additional instance.

## Litmus test against over-tagging

When you're about to tag a category 5 ("novel infrastructure") item, ask:

1. Does it introduce a new *kind* of thing (new framework, namespace, persistence type, language) — or just a new *instance* of an existing kind?
2. Will future readers actually wonder "why on earth did they do it this way?" — or is it clearly the next-step extension of existing patterns?
3. Are there at least two *meaningfully different* alternatives — or just minor variations of one approach?

A clear "yes" to all three → tag. A "no" to any → it's a normal implementation decision, not an ADR candidate.

**Under-tagging and over-tagging are both failure modes.** Under-tagging silently misses ADR-worthy decisions (the failure mode the trigger categories are designed to catch). Over-tagging dilutes the ADR-candidate signal — the user has to review every tag at checkpoint, increasing friction and devaluing the tag itself. Aim for the 5 categories only when the **architectural permanence** is real.

## Tagging convention

Every ADR-candidate tag MUST carry exactly one qualifier. The qualifier tells downstream skills (`/design-review`, `/to-build`) how to triage the item.

| Tag form | When to use | Downstream severity |
|---|---|---|
| `[ADR candidate (foundational)]` | Category 1 (persistent schema / wire format / FDB key layout / on-disk format) or category 4 (cross-process ABI / IDL / shared header). **Once written, change requires migration.** | `[BLOCKING]` |
| `[ADR candidate (cross-leaf)]` | Multiple leaves are producer/consumer of the same decision (e.g. an RPC namespace owned by leaf A but consumed by leaves B, C, D). Coordination cost — even if each leaf could absorb a change, doing it across leaves is expensive. | `[BLOCKING]` |
| `[ADR candidate (user-facing)]` | Category 3 (CLI / GUC name / REST endpoint / exported API / error-recovery semantics that operators or downstream consumers observe). **Deprecation has user-visible cost.** | `[BLOCKING]` |
| `[ADR candidate (leaf-local)]` | Implementation strategy contained within one leaf — in-memory cache policy, lease-vs-poll choice, internal data structure, in-process sync mechanism. The decision **doesn't outlive this leaf's commit**; future maintainers can change it without coordinating. | `[ADVISORY]` |
| `[ADR candidate (uncertain)]` | Borderline cases. Could be category 5 (novel infrastructure) but might just be a new *instance* of an existing pattern (see Litmus test). Tuning defaults that may turn out to be foundational. | `[ADVISORY]` |

### Format

```
- **[ADR candidate (<qualifier>)]** {Open Item title}: {which of the 5 categories matches, OR the leaf-local / uncertain rationale}
```

### Picking the qualifier

Apply in this order — stop at the first match:

1. **Will the decision be visible in FDB keys, on-disk bytes, RPC messages, or shared headers?** → `(foundational)`.
2. **Will the decision be read or written by ≥ 2 leaves?** → `(cross-leaf)`.
3. **Will operators / SQL clients / CLI scripts see a name, value, or behavior change?** → `(user-facing)`.
4. **Is the decision a borderline category-5 / novel-infrastructure call, or a tuning default whose ADR-worthiness is genuinely unclear?** → `(uncertain)`.
5. **Otherwise** (purely internal implementation strategy contained to this leaf) → `(leaf-local)`.

### Backwards compatibility

Tags **without a qualifier** (`[ADR candidate]` bare) appear in pre-v5 `implementation.md` files. Downstream skills treat the bare form as `[BLOCKING]` (presumed foundational). To disambiguate, run the producing skill (`/to-implementation`) to retrofit qualifiers — augment-don't-rewrite, no content rework.

### Resolution paths

Tagged items must be resolved before a leaf can be declared `Status: ready` OR, in the case of `(leaf-local)` / `(uncertain)`, explicitly accepted as advisory:
- Write the ADR via `/grill-with-docs` (canonical path) — places it under `docs/adr/000N-slug.md`.
  - **Premise gate**: "decided once" locks the decision *slot*, not its *content*. An ADR whose factual premises include unverified `(assumption)`s (e.g., 8c-downgraded in `/decompose-design`) is written as `Status: proposed` plus a `## Pending premises` block (each unverified premise + where its trace stalled), and only flips to `accepted` after `/to-implementation` verifies every listed premise during leaf grounding. Cross-leaf wire contracts are NOT exempt — they are exactly where a crowned false premise is most expensive.
- OR for `(uncertain)` only: explicitly downgrade with the alternatives-and-rationale write-up (named alternatives + rejection reasons, see "hand-wave failure mode" above), recorded in Execution Log or Open Items.
- OR for `(leaf-local)` only: accept as implementer's call; no ADR needed.

## Hooks from skills

| Skill | Hook |
|---|---|
| `/decompose-design` checkpoint ADR offering | Review each module's decisions + Open Questions against this trigger list; tag in design.md so the implementation phase doesn't have to re-discover. Two-gear offering: all premises 8c-verified → may go `accepted`; any 8c-downgraded `(assumption)` premise → `proposed` + `## Pending premises` block only. |
| `/to-implementation` Convergence Check #8 | Review Open Items + `## Implementation-Driven Design Changes` against this list before checkpoint. Tag survivors. Also verify `## Pending premises` of any cited `proposed` ADR — all verified → flip to `accepted`; any refuted → escalate to user. |
| `/to-build` pre-flight | Refuse to declare leaf `done` if any blocking-qualifier tag (`(foundational)` / `(cross-leaf)` / `(user-facing)` / bare) remains. `(leaf-local)` and `(uncertain)` are advisory and allowed to remain. Also refuse (pre-flight gate) when a cited ADR carries `Status: proposed` + non-empty `## Pending premises` — verification belongs to `/to-implementation`, never inline. |
| `/design-review` (C) check | Severity per qualifier: `(foundational)` / `(cross-leaf)` / `(user-facing)` / bare → `[BLOCKING]`; `(leaf-local)` / `(uncertain)` → `[ADVISORY]`. Only `[BLOCKING]` contributes to verdict's "N blocking signals" tally. |
| `/grill-with-docs` ADR offering | Use the matched category as the first-paragraph framing of the ADR's Context section. |
| `/distill-design` Step 2.5 (ADR-worthiness review) | For every Accepted/Draft ADR retained as Proven/Probable/Suspect, run base test + 5-categories + edge-case reject + over-tagging litmus. Over-tagged / Placeholder-only → drop to Discarded with reason; Borderline → flag in CHARTER Cluster summary. Hand-wave-bar rules apply to user override. See `/distill-design` SKILL.md Step 2.5 + CONVERGENCE-CHECKLIST.md #14. |
| `/condense-adr` Step 1 (topic tagging) | The 5 categories (`foundational` / `cross-leaf` / `user-facing` / `leaf-local` / `uncertain`) are used as **axis tags** in the seed vocabulary. Every sub-decision gets exactly one axis tag (the strongest category match; default `uncertain` when unclear). Axis tags constrain Step 2 graph merges — a `foundational` sub-decision is unlikely to merge with a `leaf-local` one even if domain-term tags overlap. See `/condense-adr` TOPIC-TAGGING.md "Seed vocabulary" #2. |
