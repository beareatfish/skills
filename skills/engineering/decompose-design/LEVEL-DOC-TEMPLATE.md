# Level Doc Template

Every `design.md` produced by this skill uses this exact structure. Do not invent sections; do not omit sections. If a section has nothing to say, write "None" — that itself is a signal.

## Template

```md
---
spec-version: 1
produced-by: decompose-design
produced-at: {ISO 8601 UTC}
---

# {Module Name}

## Code Touched

(Brownfield only. Greenfield: "Greenfield — no existing code yet.")

- {file:lines} — {what was learned}
- {file} — {what was learned}
- (no hits for "{term}" — likely new)

## Purpose

{One sentence. No "and".}

## Non-Purpose

- {Concrete thing this module does NOT do}
- {Another one}
- {2–4 items total}

## Boundary & Interface

Tag every name: `→ <file:line>` (verified), `(new)` (explicitly new), or `(assumption: …)` (unverified).

**Inputs:** {term, tagged} — {desc}
**Outputs:** {term, tagged} — {desc}
**Invariants:** {claim, tagged}
**Error modes:** {error, tagged}

## Dependencies

Tag every module name as above.

**Upstream (what this calls):**
- {Module name, tagged} — {why}

**Downstream (who calls this):**
- {Module name, tagged} — {how they use it}

## Child Modules

1. **{Child name}** — {one-line purpose}. See [./children/{child-slug}/design.md](./children/{child-slug}/design.md)
2. **{Child name}** — {one-line purpose}. See ...

(Or "Leaf — no children." for leaf modules.)

## Testability

Given {setup}, when {action}, expect {observable outcome}.

(One sentence. If you need more than one, the boundary is too wide.)

## Open Questions

- {Question that needs user input before this module can converge}
- {Another one}

(Or "None." if everything was resolved during self-grill.)

## Convergence Check

- [ ] Purpose fits in one sentence, no "and"
- [ ] Non-purpose has ≥ 2 concrete items
- [ ] Interface uses CONTEXT.md vocabulary (no drift terms)
- [ ] Each child module passes the deletion test
- [ ] No two siblings share responsibility
- [ ] Independently testable (the Testability sentence stands alone)
- [ ] Open Questions is empty OR all entries flagged for user
- [ ] Brownfield grounding (a): every Dependencies / Boundary name tagged `→ file:line` / `(new)` / `(assumption)`
- [ ] Brownfield grounding (b): `(new)` + `(assumption)` items ≤ 50% of named items in this doc
- [ ] Size budget respected (≤ 150 lines, ≤ 5 children, ≤ 3 nested bullet levels)
```

## Rules

- **Code citations** use the `file:line @ symbol` anchor format per [../pipeline-shared/ANCHOR.md](../pipeline-shared/ANCHOR.md). Symbol is identity, line is hint. In `Code Touched`, citing `src/foo.go:42-58 @ ParseConfig` is preferred to bare `src/foo.go`.
- **No file paths in prose** outside the structured anchor format. The only links allowed are to child `design.md` files.
- **No code blocks** except schemas, state machines, or type shapes where prose loses precision (mirrors `to-prd`).
- **Use `CONTEXT.md` vocabulary** for every module/concept name. If a term isn't there yet, add it to `CONTEXT.md` at the moment of resolution — use the format in [../grill-with-docs/CONTEXT-FORMAT.md](../grill-with-docs/CONTEXT-FORMAT.md).
- **150-line ceiling.** If the doc would exceed it, the level is doing too much — extract a child.
- **Leaf modules** still fill in every section; they just write "Leaf — no children." under *Child Modules* and omit the `children/` directory on disk.
