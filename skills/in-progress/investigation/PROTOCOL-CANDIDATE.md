# Investigation Protocol

How any pipeline skill conducts **code investigation** — reading source to build behavioral understanding, not just locate symbols. The shared method behind `decompose-design`'s brownfield survey, `to-implementation`'s grounding, the standalone `/investigate` entry point, and `/diagnose`.

Existing rules — `pipeline-shared/ANCHOR.md` (location format) and `to-implementation/GROUNDING-PROTOCOL.md` (anchor freshness, prior art, insertion points) — verify **where** code is. This protocol verifies **what it does**. The two layers are orthogonal: an anchor can be fresh AND the conclusions about behavior at that anchor still wrong.

Field experience (cdc / hashdata-enterprise iterations): the dominant cause of "investigation came back confident-but-wrong" is not stale anchors — it's that grep-window excerpts of complex control flow get **sampled** rather than **traced**, and no second pass ever challenges the read.

## Two-tier effort model

The protocol has two tiers. Default to **light**; escalate to **deep** when triggered. Uniform deep-investigation for every leaf burns budget on trivial work; uniform light-investigation is what produces the shallowness this protocol exists to fix.

### Light tier (default)

Current grep + read rules apply unchanged. See `to-implementation/GROUNDING-PROTOCOL.md` Minimum grounding work: ≥3 greps, ≥3 reads, ≥1 prior art, all citations re-verified. No behavioral artifact required — anchors + insertion points + prior art are enough.

### Deep tier (complexity-triggered)

Required for any leaf or module where **any** of the following hold:

- The leaf inherits a **`Q11a` (lifecycle)** or **`Q11d` (concurrency)** flag from its parent's stress-test.
- The leaf carries a `[cross-leaf]` or `[foundational]` invariant per `ADR-TRIGGERS.md`.
- The leaf modifies a function with **fan-in or fan-out > 5** (counted via LSP `find-references` if a language server is configured, else `grep -rn` for the symbol).
- The leaf touches a state machine, a lock-acquiring path, a hook-registration point, an RPC handler, or a persistent-key encoder.
- `/diagnose` is invoked (always deep — bugs in simple code don't survive to diagnosis).
- User invokes `/investigate` directly.

If borderline, default to light and surface as `## Open Question` rather than guessing.

## Behavioral artifact (deep tier output)

Deep investigation writes a **behavioral note** alongside the anchors. Minimum fields, per investigated symbol or subsystem:

```
### <subsystem or symbol> — behavioral note

**Anchor:** <file:line @ symbol>   (per ANCHOR.md)
**Call chain (in):** <all callers, 2 hops — enumerate, do not sample>
**Call chain (out):** <all callees, 2 hops>
**Invariant preserved:** <one sentence; what would break if this code stopped holding>
**Error / concurrency path:** <what happens on the unhappy path or under contention>
**Surprising finding:** <one line; the thing a future reader would not predict from the name>
```

Tool choice for the call-chain fields is described in **Tracing rules** below — LSP `find-references` / `go-to-definition` preferred when a language server is configured; `grep -rn <symbol>` + `Read` the validated fallback. The template describes the *goal* (enumerate callers / callees, 2 hops), not the tool.

If `Surprising finding` is empty, the investigation was probably shallow — surface as Open Question rather than ship the empty field. "Nothing surprising" is rarely true in code that earned the deep tier.

Behavioral notes live in:

- `CODEBASE-SURVEY.md` — system-level notes (3-7 entries, the seam the feature plugs into)
- `implementation.md` `## Code Grounding Log` — per-leaf notes (1-3 entries, the leaf's primary modified region)
- `docs/design/investigations/<slug>.md` — standalone `/investigate` output (no length cap; user-driven scope)
- `/diagnose`'s repro section — bug-specific notes (per its own format)

## Tracing rules

The "excerpt sampling" failure mode is what this section fixes. Three enforced rules:

**Rule 1 — Primary modified file: `Read` in full.**
Whatever file the leaf will write into, read the whole file (Read tool reads complete files by default). Do not rely on grep-windows for the file you are about to edit. Excerpts are fine for neighbors; the modified file gets full context.

**Rule 2 — Neighbors: traverse callers and callees, do not sample.**
Walk the actual call graph from the primary symbol, bounded to **2 hops**. The point of the rule is exhaustive enumeration — not "this symbol appears in 12 files" but "these 3 functions actually invoke it, these 4 things it actually calls".

Tool choice (preferred → fallback):

- **LSP `find-references` / `go-to-definition`** when a language server is configured for the target language. Semantic resolution, follows imports, handles overloads. Preferred.
- **`grep -rn <symbol>` + `Read`** as the validated fallback. Field validation (see below) showed that aggressive grep, paired with the Falsifier discipline rules (counter-example search + enumeration trap), caught the same call-graph errors LSP would have. The two tools differ in confidence (semantic vs textual), not in whether the protocol works. For polyglot codebases where setting up LSP for one of the languages is expensive (e.g., C/C++ needs `compile_commands.json`), grep is the pragmatic primary tool.

The 2-hop bound is the canonical depth; widen only when the leaf demonstrably requires it, and record the widening in the behavioral note.

**Rule 3 — "Reused at X" claims demand exhaustive caller enumeration.**
When a grounding log says "we reuse the existing wipe path at startup" / "this is a startup-only handler" / "this hook only fires during bootstrap", deep tier MUST enumerate **every** caller of the named function. The same handler often has both a static caller (the startup site investigators name) AND a runtime dispatcher (an RPC handler / message router / message-queue worker). Light-tier grounding routinely names one and assumes the other doesn't exist.

Field validation: this pattern produced the highest-severity finding in three-leaf calibration — `ProcessInvalmsgResetRequest` was claimed startup-only but is also dispatched from `bgworker_rpc.c:457` as a runtime RPC handler, meaning the entire spill cache silently depends on no backend ever sending the RPC during normal operation (an undocumented cross-leaf invariant; see Field validation below).

Tool-agnostic: LSP makes this rule cheaper (`find-references` lists every caller in one call); grep makes it tractable (one `grep -rn <symbol>` over the tree). The discipline is the same.

### What LSP cannot trace (honest limits)

LSP resolves **static** symbols. Some coupling in pipeline-fed codebases is **runtime-only**, and no static analysis follows it. Per `to-implementation/GROUNDING-PROTOCOL.md` Cross-language dependency classification, runtime coupling includes:

- Hook / callback registration (function pointer stored at runtime, invoked via registration table)
- RPC over the wire (both sides build independently against their own schema copies)
- FDB / KV key-format agreement (one side writes, another reads; each has its own constants)
- GUC value coordination (one leaf defines, another reads)
- Plugin / dynamic-loader entry points

For these, neither LSP nor grep can produce a call graph — the producer and consumer are connected only at run time. Deep investigation MUST trace the coupling **by behavioral reasoning**: identify the producer's write site, the consumer's read site, and the implicit contract they share. Cross-check against existing ADRs (`docs/adr/`) — runtime coupling is exactly the category ADR-TRIGGERS.md categories 1, 2, 4 are designed to lock down.

(Note: "Reused at X" claims — covered in Rule 3 above — are NOT in this category. LSP and grep both trace them perfectly well; the failure mode there is the investigator forgetting to enumerate, not a tool limitation.)

## Falsification (deep tier only)

After the behavioral note is written, run an **independent adversarial re-derivation**.

Mechanism: spawn a subagent (`general-purpose` preferred — `Explore` reads excerpts, which is the failure mode this protocol exists to fix; the falsifier needs full Read access). Input: **the conclusions + the anchors only, NOT the investigator's reasoning**. Task: re-trace independently and find **one concrete reason any conclusion is wrong**. Cost is one subagent run; catch rate compounds across leaves.

### Three falsifier discipline rules (battle-tested)

These three rules are what separates a falsifier that catches real errors from one that rubber-stamps. The first version of this protocol learned them by running the falsifier against three `status: done` leaves in the catalog-region-cache tree — see Field validation below.

**1. Enumeration trap.** When the investigator's claim names a range AND claims a complete enumeration ("all 11 functions in `:50-294`", "3 call sites at `:32/75/90`", "the 4 entry points"), the falsifier MUST counter-enumerate. Listing N items is a claim of "exactly N". `grep -c` the symbol and compare. Light-tier grounding routinely reads a range and reports a sample as if exhaustive.

**2. Absolute language demands counter-example grep.** Any claim using "single" / "only" / "never" / "all" / "no X exists" / "doesn't go through Y" requires the falsifier to **actively search for what would falsify it**, not just confirm the named site. "I checked the named site and it matches" is NOT enough to CONFIRM an absolute claim — only enough for a non-absolute one.

**3. CANNOT VERIFY ≠ WRONG.** When the falsifier's evidence is incomplete (grep coverage gap, pre-leaf state unverifiable, ambiguous symbol resolution), the verdict is **CANNOT VERIFY**, not WRONG. WRONG requires concrete contradicting evidence. Conflating the two produces false positives and erodes user trust in the protocol. Mechanically: WRONG → must cite contradicting `file:line @ symbol`; CANNOT VERIFY → must state what evidence is missing.

### Falsifier prompt skeleton

```
FALSIFICATION pass. Independently re-derive each claim from the code; find
one concrete way any claim is wrong, OR confirm each with `file:line @ symbol`
evidence YOU personally read.

Repo: <absolute path>

DO NOT trust the line numbers — symbols may have moved. Grep for the symbol
name first. Treat lines as hints, not contracts.

Bias toward skepticism. For claims using "all" / "single" / "never" / "no X
exists" / "only" — grep aggressively for counter-examples before confirming.
"I checked the named site" is NOT enough for an absolute claim.

When the investigator claims a complete enumeration ("N functions in this
range" / "K call sites"), counter-enumerate via grep; do not sample.

Claims (no reasoning, no context):

  C1. <claim with anchor>
  C2. <claim with anchor>
  ...

For each, report exactly one of:
  - CONFIRMED with `file:line @ symbol` evidence YOU personally read
  - WRONG: precisely what's wrong, with contradicting `file:line @ symbol`
  - CANNOT VERIFY: what's missing / ambiguous (NOT used as a soft WRONG)

Lead with WRONG findings if any. Cap response ≤500 words.
```

**Resolution rule**: if falsifier disagrees with investigator on any field, **surface the disagreement** in `## Open Question` — do NOT auto-resolve by majority, second-opinion, or "investigator looks more thorough". Disagreement on a behavioral claim is exactly the signal the protocol exists to surface; auto-resolving it defeats the purpose.

CANNOT VERIFY verdicts also surface — they invite the user to provide the missing evidence (e.g., a grep the falsifier couldn't run, a git history check) rather than asserting falsehood. Field validation found CANNOT VERIFY caught one false positive that WRONG would have asserted incorrectly.

This is the same insight `GROUNDING-PROTOCOL.md` already encodes for foundational-type ownership ("two LLM runs will pick differently → surface"). Falsification generalizes it.

## Artifact freshness

Behavioral notes carry the same `spec-version` frontmatter as the doc that hosts them (per `SPEC-VERSION.md`). One extra subtlety:

- **Anchors stale** when symbol moves or is renamed → drift matrix in ANCHOR.md catches it.
- **Behavioral notes stale** when the *meaning* changes without the symbol moving — semantics drift faster than fingerprints. A function keeps its name but starts holding a different lock; an error path narrows; a hook fires under new conditions.

There is no mechanical detector for semantic drift. Convention:

1. When `/to-build` updates a soft-drifted anchor, it MUST also flag every behavioral note attached to that symbol with `(behavioral note may be stale — re-verify before relying)`. The note is not auto-invalidated; it's marked for re-check.
2. When `/diagnose` runs against a symbol that already has a behavioral note, the note is read first and explicitly accepted or revised in the diagnosis output. Stale acceptance is a diagnosis failure.

## Per-skill integration

| Skill | Calls protocol when | Scope | Output location |
|---|---|---|---|
| `decompose-design` brownfield pre-step | Always for brownfield root; light tier for the survey, deep tier for any subsystem the feature plugs into | System-level | `CODEBASE-SURVEY.md` (adds Behavioral notes section) |
| `to-implementation` grounding | Always light; **deep when leaf matches complexity triggers above** | Leaf-local, 2-hop call graph | `implementation.md` `## Code Grounding Log` |
| `/investigate` (standalone, optional) | User invocation; always deep | User-defined scope | `docs/design/investigations/<slug>.md` |
| `/diagnose` | Always deep | Bug repro path | Diagnosis report's repro section |
| `/to-build` consumer-time | Verifies anchors per ANCHOR.md; flags stale behavioral notes; **does NOT re-investigate** | Per anchor touched | In-place flag on note |

Skills MAY light-tier additional invocations beyond what the triggers strictly require; they MUST NOT skip deep tier when triggered. Skipping deep tier on a triggered leaf is a convergence failure — the host skill's checklist should refuse to converge.

## What this protocol does not do

- Does not replace `ANCHOR.md` — anchors are still the location citation format; behavioral notes attach **to** anchors.
- Does not replace `GROUNDING-PROTOCOL.md`'s prior-art / insertion-point rules — those are about *writing* new code; this protocol is about *understanding* existing code.
- Does not specify when to investigate vs. when to ask the user — that decision lives in each host skill's checkpoint logic.
- Does not produce ADRs — but it routinely surfaces ADR candidates (especially runtime-coupling ones LSP cannot trace). Tag per `ADR-TRIGGERS.md` and route through `/grill-with-docs`.

## Why two tiers, not three

Tempting to add a "medium" tier (e.g., light + falsification, no behavioral artifact). Resist. Field experience: the falsification step is **only valuable when there is a written claim to falsify**. Without the behavioral artifact, the falsifier has nothing to attack. A two-tier model — anchors-only vs. anchors+behavior+falsification — keeps the protocol legible and the trigger decision binary.

## Field validation (2026-05-28 — retroactive falsification against `status: done` leaves)

The protocol was first validated by running its falsifier step against `status: done` leaves whose original grounding was light-tier only — three leaves from `catalog-region-cache` (`hashdata-enterprise-umbrella`) plus one cross-repo data point from `cdc/replication-applier` (`hashdata-enterprise-umbrella2`). This was **retroactive falsification**: the falsifier was run against the post-`/to-build` code state, not the pre-build code the grounding originally examined. That form has a known methodological confound, called out explicitly below.

### Methodological confound: retroactive falsification mixes two failure classes

When the falsifier disagrees with a grounding-log claim after build has run, the disagreement falls in one of:

- **A-class — pre-build grounding error**: the grounding log misread or sampled the code at grounding time; the claim was wrong when written. **This is what the protocol's during-grounding falsification step is designed to catch.**
- **B-class — build-introduced design-implementation drift**: the grounding log was correct when written; `/to-build` (this leaf's or a sibling's) then modified the code in a way that invalidated the grounding's claim. This is real but is `/design-review`'s territory, not this protocol's.
- **C — code-level bug**: incidental defect the falsifier surfaces while re-tracing (e.g., spelling). Independent of grounding quality.

The full protocol — falsification run during grounding, against the same pre-build code the investigator saw — can only surface A. Retroactive falsification surfaces all three indistinguishably; classification requires re-examining each catch against `git log` or against what the leaf itself was supposed to modify.

### Catches surveyed

| Leaf | Repo | Triggers | Disagreement rate (raw) | Cost |
|---|---|---|---|---|
| `freshness` | umbrella / catalog-region-cache | concurrency + hook + cross-leaf + runtime coupling | 4/6 = 67% | ~100s |
| `region-page-spill` | umbrella / catalog-region-cache | concurrency (D-rp5) + cross-process pipe + 7-file change | 3/6 = 50% | ~85s |
| `storage-backend` | umbrella / catalog-region-cache | persistent-key encoder | 2/6 = 33% | ~106s |
| `replication-applier` | umbrella2 / cdc | RPC handler + state machine + lifecycle + cross-leaf | 3/6 = 50% | ~77s |

Raw disagreement counts above include all three classes mixed.

### Classification

**A-class catches (real grounding errors — protocol's target failure mode)**: 4 across 4 leaves.

- `region-page-spill` — IDDC said "global 不经函数指针" (global doesn't go through function pointers), but `index_cache_shm_impl.c:246-247` assigns the stubs to `cxt->page_spill` / `cxt->page_readfrom`. Pre-existing code misread at grounding time.
- `storage-backend` — grounding log enumerated 11 functions in `rocksdb.c:50-294`; actual count is 12 (missed `meta_rocksdb_destroy` at `:78`, pre-existing in the same read range investigators reported reading).
- `storage-backend` — IDDC said "wipe is reused at startup only"; `ProcessInvalmsgResetRequest` (pre-existing infrastructure) is also dispatched as a runtime RPC handler from `bgworker_rpc.c:457`. Caller not enumerated at grounding time.
- `replication-applier` — three drift entries blamed an `access ↔ replication/*` import cycle for deferring `gpdb-mirror` namespace registration; the actual comment in `cluster_instance.go:455-460` (pre-existing) cites role-based deployment (`Roles=["object","lock","archive"]` skip leader role). Architectural rationale fabricated.

**B-class catches (build-introduced drift — `/design-review`'s territory, NOT this protocol)**: 4-5.

- `freshness` — `metacache_inval.c` claimed 3 `MetaCachePageOutdate` sites, actual 5. freshness modifies that file; the extra sites were likely added by freshness's own build.
- `freshness` — second `RequestCatalogDeleteRegion` call at `metacache_mgr.c:747` (freshness's modified file).
- `replication-applier` — 11 wrappers in `GetPRCWrapper` vs the grounded 8. Sibling leaves added 3 namespaces post-grounding.
- `replication-applier` — `MirrorMeta` 16 fields vs the grounded 14. The IDDC itself said "extends with FULL union"; build added 2 more (`SourceRPCAddr`, `SourceToken`).
- `freshness` — `bgworker_rpc.c:252` calling `MetaCachePageOutdate`. Pre-existing or sibling-added? Requires git log; unclassified.

**C — code-level bug**: 1.

- `bgwokrer_load_result` typo (region-page-spill's own field — the leaf introduced the misspelling).

### Three failure-mode patterns — all A-class evidence holds

The Falsifier discipline rules were derived from concrete A-class catches above:

1. **Incomplete enumeration within a claimed-read range** — driven by `storage-backend` `meta_rocksdb_destroy` (A-class: missed function in pre-existing range investigators reported reading). Falsifier rule **1 (enumeration trap)**.
2. **Misleading absolute language hiding a partial truth** — driven by `region-page-spill` "global 不经函数指针" vtable misread (A-class: pre-existing assignment) and by `replication-applier` fabricated import-cycle rationale (A-class: pre-existing comment said something else). Falsifier rule **2 (absolute language demands counter-example grep)**.
3. **Untraced runtime dispatch under a "reused at X" claim** — driven by `storage-backend` `ProcessInvalmsgResetRequest` (A-class: pre-existing RPC dispatcher not enumerated). Tracing rule **3 (Reused at X claims demand exhaustive caller enumeration)** — NOT a runtime-coupling case; both LSP and grep list every caller if asked.

### Calibration signals (interpreted under A/B classification)

- Disagreement rate trend (67% → 50% → 33%) across catalog-region-cache leaves still suggests complexity triggers are differentiating, but the trend includes B-class noise. **The classification cleans the signal**: A-class catches occur on 4 of 4 leaves regardless of disagreement rate. The "complexity-trigger filters correctly" claim still holds but on weaker evidence than the raw 67/50/33 trend suggested.
- Cross-repo (umbrella2/cdc) data point shows that A-class catches generalize — `replication-applier` had richer grounding (12+ greps, retrofit pass, explicit drift catalog) and still produced a clear A-class architectural-narrative error. Suggests A-class failure modes are systematic, not idiosyncratic to one investigator or one tree.
- Zero false-WRONG assertions across 24 claims (4 leaves × 6 claims). CANNOT VERIFY used 2 times (region-page-spill C5 pre-leaf state; freshness C6 grep coverage gap), both correctly. Rule **3 (CANNOT VERIFY ≠ WRONG)** is load-bearing — without it, retroactive falsification would have produced false positives.
- Per-leaf cost stabilized at 77-106 seconds, 14-20 tool uses — predictable, sub-2-minute overhead.

### Conclusion (recalibrated)

The retroactive form of this validation conflates A, B, and C catches. After classification, **4 clear A-class catches across 4 `status: done` leaves** is the evidence that supports the protocol's value claim:

- Pre-existing code misreads (vtable assignment, function enumeration in claimed-read range)
- Untraced pre-existing callers under "reused at X" claims
- Architectural rationale fabrication (the IDDC tells a story the code's existing comment doesn't support)

These are exactly the failure modes the Falsifier discipline rules and Tracing rule 3 target. The protocol's during-grounding falsification step (which sees only A-class) is inferred to address them from the retroactive evidence — not directly measured. **A future calibration during a live `/to-implementation` run, with the falsifier invoked at grounding time against pre-build code, would directly measure A-class catch rate without the B-class confound.**

B-class catches the retroactive form also surfaced (drift between grounded state and built state) are real but outside this protocol's scope; they belong to `/design-review` if anywhere. Surfacing them as a side-effect of retroactive falsification is not a feature of this protocol — just a confound of how the validation was conducted.
