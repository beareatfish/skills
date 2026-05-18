# Grounding Protocol — to-implementation

This skill produces concrete file:line references, command lines, and skeleton signatures that an AFK Claude Code agent will treat as authoritative. The grounding bar is **higher than design-time** — a wrong anchor wastes more agent time than a missing one.

## Mandatory pre-write actions (per leaf, before any implementation.md is drafted)

### 1. Re-verify all citations carried over from design

Every `→ <file:line>` in the leaf's `design.md` (and its parent `design.md`) — re-Read the file at that line and confirm the symbol / function / hook is still there. Stale citations get corrected before they propagate.

If the cited symbol moved, find the new location and update the implementation.md citation. Do NOT silently carry over wrong line numbers.

### 2. Locate concrete insertion points

For every modification-side entity in the leaf's design (new hook, new RPC handler, new GUC, new background goroutine, new schema migration), find a specific `file:line` where the new code plugs in:

- New hook inside an existing function → line where the hook will fire
- New RPC handler → exact line in the init / wireup code where it must be registered
- New config flag → exact line in the GUC / config registration block
- New background worker → exact line where the supervisor / bootstrap registers it

This is the most failure-prone step. If you cannot find an insertion point after 2 greps + 1 file read, **mark it `(insertion point TBD)`** in the leaf's `## Blocked on` list. Do NOT guess a plausible-looking line.

### 3. Find prior art for every new file

For each entry in `Files to Create`, grep for at least one existing file demonstrating the same pattern in this repo:

- New goroutine → grep for existing background goroutines in similar role
- New RPC → grep for existing handlers using the same RPC framework
- New table-access-method / storage hook → grep for similar registrations
- New CLI subcommand → grep for an existing subcommand of similar shape

Cite the prior art as `file:line — why similar / what differs`. "Mirror this" is the implicit contract for the implementing agent.

If genuinely no prior art exists, write the entry as `(no close prior art in this repo — first of its kind)`. That is honest and useful; speculation is not.

### 4. Tag every Build / Test / Run command

Every command line must carry exactly one tag:

- **`(verified)`** — the command was actually executed (in this session or visibly in the conversation) and it worked.
- **`(assumption)`** — inferred from `Makefile` / `package.json` / `Cargo.toml` / similar but not executed.
- **`(needs human confirm)`** — pattern-matched from convention; user must confirm before the implementing agent relies on it.

Untagged commands are forbidden. They lie by omission.

## When grounding fails

Don't write speculative anchors. The whole point of this skill is to remove the "Claude Code spends 1-2 hours rediscovering" tax. A wrong anchor sends the agent down a hallucinated rabbit hole and costs more than honest gaps.

If a leaf cannot be fully grounded:

1. Set the doc header to `## Status: partial`.
2. List every unresolved item under `## Blocked on:` with a one-line description of what's missing and why.
3. Surface at the per-leaf checkpoint so the user can either fill the gap directly or accept the partial state.

**Partial + blocked is always better than wrongly-confident.**

## Minimum grounding work per leaf

A leaf's grounding pass is considered substantive when ALL hold:

- ≥ 3 fresh greps logged in `## Code Grounding Log`
- ≥ 3 file reads (whole file or a ≥100-line range)
- ≥ 1 prior-art match identified for the `Files to Create` set
- Every existing-code citation re-verified by Read

Fewer than this → loop back, the convergence check (#1) will block at checkpoint.

## Cross-language dependency classification

When the leaf is in language A and a sibling is in language B (e.g., Go catalog server + C PG extension, or Go + codegen artifacts), the "won't link without it" test in [CONVERGENCE-CHECKLIST.md](./CONVERGENCE-CHECKLIST.md) #7 has known ambiguity. Apply these tie-breakers:

**Build-time dependency (DAG edge) — yes:**
- **Codegen artifacts**: producer leaf generates a source file or header that this leaf compiles against (e.g., `.proto` → `.pb.go` / `.pb.h`; `rpcmsg.yml` → generated struct definitions; OpenAPI → generated client). Without the producer's artifact, this leaf will not compile.
- **Shared header / include file**: a C leaf `#include`s a header produced or co-authored by another leaf.
- **Static library or shared object**: this leaf links against `.a` / `.so` / `.dylib` published by another leaf.

**Runtime pairing (NOT a DAG edge):**
- **RPC protocol agreement**: both sides build independently against their own copies of the schema and meet only at run-time over the wire. Even when both descend from one `.proto`, if neither leaf checks in the other's generated artifact, they are runtime-coupled.
- **FDB KV interpretation**: Go writes keys with format X, C reads them. Each side has its own constants. Runtime.
- **Hook / callback registration**: leaf A registers a function pointer at runtime, leaf B invokes via registration table. Runtime.
- **GUC value coordination**: one leaf reads a GUC another leaf defines; both sides build independently. Runtime.

**Litmus test (mechanical)**: hypothetically remove the producer leaf's generated/built artifacts from this leaf's build inputs. Does this leaf still compile and link its unit tests? If yes → runtime. If no → build-time.

Apply the litmus test by-symbol, not by-leaf. A leaf may be both: produce headers consumed at build-time AND register runtime callbacks — declare both relationships in the appropriate subsection.

## Foundational type ownership

When grounding reveals a new shared type that multiple sibling leaves use (e.g., a new Subspace enum, a new wrapper struct, a new KeyBuilder factory, a shared protocol constant):

1. **Grep all sibling design.md files** in the same design tree (under `docs/design/.../children/`) to find every leaf that mentions or uses the type.
2. **Identify the producer**: the leaf whose `Files to Create` will contain the type's **declaration** (not just usage). Producer ≠ consumer.
3. **If ambiguous** — two or more leaves' design.md sections claim to "introduce" or "define" the type — do NOT pick one arbitrarily. Two LLM runs will pick differently, producing inverted DAG edges. Instead:
   - Surface as an Open Item: `[ADR candidate (cross-leaf)] foundational type ownership: which leaf owns <type>?`
   - Defer to the user checkpoint.
4. **Once ownership is decided**: the producer's `Files to Create` entry marks the type with `(foundational — owned by this leaf, used by: <sibling-list>)`. Every consumer leaf cites this leaf as a build-time dependency, naming the foundational type as the imported symbol.

This rule eliminates the most common source of DAG-edge inversion between clean re-runs.
