# Blast Radius Scan Format

Step 0 of `/pivot-design` emits this scan to identify every file that references the old decision. Embedded in the pivot log's `## Blast radius` section; can also be saved standalone as `docs/design/pivots/<date>-<slug>-bradius.md` when very long.

**Execution boundary (v3+)**: the scan procedure below runs in an **Explore subagent** (Agent tool, `subagent_type: Explore`), invoked from [SKILL.md](./SKILL.md) Step 0. Main context provides the keyword + user-supplied synonyms in the subagent prompt; subagent returns the formatted document text. The scan therefore does **not** consume main-context tokens with raw grep output — only the classified summary lands in main context.

## Scan procedure

For each `decision-keyword` + synonym (user supplies synonyms at invocation):

1. Grep `docs/design/**/*.md` (covers `design.md` + `implementation.md` + `IMPLEMENTATION-DAG.md` + `CODEBASE-SURVEY.md` + `OVERVIEW.md` + `REVIEW.md`).
2. Grep `docs/adr/*.md`.
3. Grep `CONTEXT.md` and `CONTEXT-MAP.md` (if present).
4. Grep any `*.md` under the design tree that links to other artifacts (e.g., `pivots/*.md` from prior pivots).

For each hit:
- Record absolute-from-repo-root path, line number, and a ≤ 60-char snippet (the matching line, trimmed and whitespace-collapsed).
- Classify per "Classification" below.

Skip:
- `docs/adr/*.md` files that are already `## Status: Superseded` — they're frozen historical record.
- Lines under a `<!-- pre-pivot reference -->` HTML comment marker (deliberately retained as historical context by an earlier pivot).

## Classification

Each hit gets exactly one tag:

| Tag | Meaning | Step 2 action |
|---|---|---|
| `needs-flip` | The text **asserts** the old decision as current truth (e.g., "applier runs on Mirror Engine bgworker"). | Must be edited or marked as superseded reference. |
| `needs-check` | The text **conditions on** the old decision (e.g., "if applier is on engine, then the GUC is read in C"). May or may not need flipping depending on the conditional. | User reviews; may need to be reframed. |
| `consequence-only` | The text describes a consequence that **follows from** the old decision and may also be true under the new one (e.g., "applier acks source after local commit"). Often unchanged. | Verify still holds; usually no edit needed. |
| `history` | An old ADR's `## Status` line, a `## Consequences` section in an ADR being partially superseded, etc. — references that **should remain** as historical record after Step 3 adds supersession metadata. | No edit; Step 3 adds cross-reference. |

## Output format

```markdown
# Blast Radius — <decision-keyword>

Scanned: <UTC timestamp>
Synonyms used: `<keyword>`, `<synonym-1>`, `<synonym-2>`, ...
Total hits: <N>  (flip=N1, check=N2, consequence=N3, history=N4)

## design tree (design.md / implementation.md / DAG / OVERVIEW / REVIEW)

### needs-flip
- `docs/design/<path>/design.md:NN` — "<snippet>"
- `docs/design/<path>/implementation.md:NN` — "<snippet>"
- ...

### needs-check
- ...

### consequence-only
- ...

## docs/adr/

### needs-flip
- `docs/adr/0009-<slug>.md:NN` — "<snippet>"

### history
- `docs/adr/0009-<slug>.md:NN` — "<snippet>" (will receive supersession marker in Step 3)
- ...

## CONTEXT.md / CONTEXT-MAP.md

- (typically `consequence-only` or `history` — domain glossary doesn't usually flip)

## Prior pivots (docs/design/pivots/)

- (informational — what earlier reversals touched the same area; if a prior pivot already flipped this decision in a different direction, surface that for user attention)

## Affected leaves

(extracted from `implementation.md` hits)
- `<leaf-name>` — N hits — leaf status from DAG: `<ready | partial | done>`
- ...

**Done-layer triage**: If any affected leaf has DAG `Status: done`, the scan does **not** halt here — it hands off to [SKILL.md](./SKILL.md) Step 0.5, which classifies each `done` leaf into `unit-done-feature-branch` / `integration-done` / `shipped` and surfaces the α/β/γ choice to the user. Only `shipped` leaves hard-refuse; `unit-done` / `integration-done` may proceed via β (override + annotate).
```

## Rules

- **No hits → refuse.** The decision keyword + synonyms must produce ≥ 2 hits before Step 1 starts; otherwise the skill is too heavy for the change.
- **`done` leaf → triage via Step 0.5, not refuse.** DAG `Status: done` is not binary (see SKILL.md Step 0.5). Only `shipped` (merged to `main` + user-facing) hard-refuses; `unit-done-feature-branch` and `integration-done` route through the α/β/γ user choice.
- **Snippet truncation must preserve the matching token.** If the keyword is at column 80, slide the window so the keyword is visible.
- **Synonyms are user-supplied.** The skill prompts: "What other terms should I search? (e.g., for 'applier-process-placement': `Mirror Engine bgworker`, `catalog_extension`, `MirrorApplierLauncher`)". This is a deliberate human-in-the-loop step — automatic synonym expansion produces too much noise.
- **No code grep.** This skill is design-doc / ADR scoped. Code references are caught later by `/to-implementation`'s own fingerprint check.
