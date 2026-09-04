# Tripwires — tooling, templates, worked example

The machinery behind **F4** (falsify → grow the green wall). Each tripwire type below, with the tools that make it *unforgeable*, and three worked cases. What a tripwire **confirms** joins the green wall (do-not-read); what **resists** it — or can't be reduced to one — becomes a seam item (F5). A tripwire is only worth anything if you **see it fail** (F6 calibration) — a green you never watched go red proves nothing, and **forcing an unexercised path to *run* is not watching it go red**: fault injection makes a correct implementation wrong and demands an assertion flip, while reachability-forcing (turn a page size down, widen an input) only proves the path executes today. Neither is a **differential or negative control** — "the same probe returns 0 on the other arm", "`base` raises no such error", "adding the missing mapping makes it succeed": those prove the *observation is specific*, not that anything complains when the code breaks. The wall admits a row only as `green : the red that licensed it`, and the red must be an **observed failure** — a coverage fact or a contrast has no red and is not wall material, and the row must **name the artifact the red was observed on**: a mutant killed in a standalone harness over *retyped* logic licenses a claim about the harness, not about the shipped code, and must not outrank a weaker signal taken against the real system.

## Tooling by type and language

| Tripwire | What it defeats | Go | JS/TS | Python | Rust |
|---|---|---|---|---|---|
| **Repro-on-parent** | "the fix fixes nothing" | `git worktree add` at `<ref>^`, run the new test | same | same | same |
| **Property / fuzz** | "passes on the one example" | native `go test -fuzz`; `pgregory.net/rapid` | `fast-check` | `hypothesis` | `proptest` / `quickcheck` |
| **Mutation testing** | "the test is hollow" | `go-mutesting`, `gremlins` | `Stryker` | `mutmut`, `cosmic-ray` | `cargo-mutants` |
| **Coverage-on-diff** (omission aid) | "untested new branch" | `go test -coverprofile` ∩ diff lines | `nyc` + diff | `coverage.py` + `diff-cover` | `cargo-llvm-cov` |
| **Load-bearing-fact guard** | "silent assumption breaks later" | a unit test + a runtime `if … { return fmt.Errorf(…) }` | assert + `invariant()` | `assert` | `debug_assert!` / `assert!` |
| **Reachability / consumer-graph probe** | "blast-radius guessed from local reading" | `grep -rn <symbol>` across all consumers (incl. other repos/langs); LSP find-references; a call-graph | same | same | same |

**Reachability is a tripwire, not a reading.** A severity / blast-radius claim ("gates X", "touches the delete path", "reached by a distant module") is a *coupling* assertion — falsifiable by querying who actually reads/calls the symbol. **Run the query before tagging the item `[machine-verdict]`;** a symbol with zero readers has zero blast-radius no matter how central it looks. Grep the generated getters and every consumer surface (a Go field read from C++/proto is read across the language boundary — grep there too). A dry-run over-graded a `hasInvalFile` seam to `[machine-verdict]` ("gates archive/recovery") that read the diff's neighbours but never grepped `GetHasInvalFile`'s callers — there were none; archive branched on a different field.

When no off-the-shelf mutation tool fits, mutate by hand: apply 3-5 targeted edits to the changed logic (flip a comparison, drop a constant, change an off-by-one, remove a guard), run the suite, record kill/survive. Even 5 hand mutations expose most hollow spots.

## Templates

### Repro-on-parent (git worktree)

```bash
git worktree add /tmp/parent <ref>^      # isolated checkout of the parent
cp new_test.* /tmp/parent/<test-path>/   # drop the new test into the parent tree
cd /tmp/parent && <run the one test>     # MUST be red here
cd - && <run the one test>               # MUST be green on <ref>
git worktree remove /tmp/parent
```

If the new test references a symbol the change *introduced*, it won't compile on the parent — move the assertion up to a layer that exists on both commits (the layer the bug actually lived at), so red-on-parent is observable.

**Bug-fix vs feature-add — repro-on-parent is the headline only for fixes.** A bug fix has a pre-existing layer that misbehaves, so a test *can* go red on the parent; if you cannot make it red, the fix is unfalsifiable — stop. A **feature-add introduces the symbol**, so there is no parent layer to go red against — repro-on-parent is **structurally N/A, not a failure**. Mark it N/A and promote the real headline: **the contract test that is entirely absent.** For a feature, "green without meaning" almost always means *no test exists for the new contract at all* (see the `CheckFileValid` example below) — the first tripwire is to write that contract test (especially its highest-stakes branch), not to chase a parent repro.

### Property / fuzz (shape)

Assert the *invariant*, not an example: for any input, `reassemble(split(x)) == x` AND every piece respects the bound (with the documented exceptions encoded explicitly). Seed with the author's example, then let the fuzzer find the adversarial ones. A property that names the exception ("≤ budget OR a single unsplittable unit") is correct; one that omits it ("≤ budget", full stop) is a *wrong invariant that passes only by data avoidance* — see the worked example.

### Mutation list

A table: `mutation → which tripwire must go red`. Run each, then classify every survivor:
- **equivalent mutant** — behavior-preserving (looser-but-still-correct, redundant guard). Survival is correct.
- **hollow spot** — a real defect no test caught. File a tripwire for it.

### Load-bearing-fact guard + runtime assertion

```go
// pin the assumption in a test …
func TestUnit_FitsFarUnderBudget(t *testing.T) { /* one maxed-out unit << budget */ }

// … and make production scream the day it breaks:
if len(value) > budget {
    return fmt.Errorf("value %d B exceeds budget %d B — load-bearing assumption broke", len(value), budget)
}
```

## Worked example — `catalog@f3fe7541` (archive-record sharding under FDB byte limit)

A real run of this skill. The change shards a transaction archive record so a huge `DROP` can't exceed FoundationDB's per-value / per-transaction byte limits.

- **Contract surface:** message claimed byte-budget sharding + sequence keys + planner-spreads-across-txns + idempotent replay. Diffstat: 3 product files + 1 test (165 lines). Tests-as-spec: covered split/merge round-trip, order, header, 4 boundaries — **silent on** the original-bug repro, per-transaction bytes, replay, and the lone-over-budget branch.
- **Cross-read:** divergence — the unit test asserts *per-shard ≤ budget*, but the bug is about the *per-transaction* total. Investigation (`grep` the planner) found it **already bounded** (`batch.canAppend`: `byteSize+op.byteSize() > MaxBytesPerTransaction`) plus a 2101 fallback split. Divergence resolved → direction sound. *The method working, not failing.*
- **Invariants + load-bearing fact:** round-trip, order, header-on-shard-0, per-shard byte-bound. **Load-bearing fact:** the per-shard bound holds only because `def.CatobjPath` is five fixed-size integers and can never reach the 64 KB budget — a fact nothing asserts.
- **Falsify (run tripwires):**
  - *Property/fuzz* on the extracted `Split` logic: **916,298 fuzz executions, PASS** — round-trip/order/header/bound hold over ~1M adversarial inputs.
  - *Mutation* (3 killed / 2 survived): drop-framing, shard-0-loses-header, interior-gets-header **KILLED**; `>`→`>=` and drop-redundant-guard **survived → investigated → equivalent mutants**, not hollow.
  - *Repro-on-parent*: `AppendMutations` over a 200k-path DROP — assert every emitted Put ≤ 64 KB. Red on `f3fe7541^` (one aggregated Put), green on the fix.
  - *Load-bearing-fact guard*: a test pinning "one maxed `CatobjPath` ≪ budget" + a proposed runtime assertion in the Put loop.
- **Bar-coverage ledger** (F5 walk-the-bar → F6): the four bar clauses, each mapped —
  | bar clause | verdict |
  |---|---|
  | every emitted Put ≤ 64 KB | **discharged** by repro-on-parent (red on `^`, green on fix) |
  | per-transaction total ≤ `MaxBytesPerTransaction` | **discharged** by *verified fact* — planner `batch.canAppend` bound, confirmed in cross-read (not a new tripwire) |
  | split/merge round-trip + order + header | **discharged** by fuzz (916k execs) |
  | idempotent replay | **not-addressed** — tests silent, no verified fact → forced human decision (accept / add a replay test / defer) |

  The ledger is what turns "tests are silent on replay" from a reading-time hunch into a **forced routing decision**: a green wall full of round-trip fuzz does not discharge the replay clause, and only the clause-by-clause walk makes that non-coverage impossible to pass over silently.
- **Residual seam:** the fixed-size-`CatobjPath` assumption is conceptual — no coverage or mutation tool finds it; only the blind cross-read + the guard catch it. Named explicitly, with its action **derived rather than described**: `disposition: guard-then-ship`. The trigger axis is `future-code-change` — only a new variable-length field arms it — and per [GRADING.md](GRADING.md) that never grades `accept` while nothing pins the precondition, so the load-bearing-fact guard is what pins it. The axis is earned by enumerating the field's producers; calling the risk *latent* earns nothing. Tripwire green was calibrated (mutants seen to die; repro seen red on parent).

The lesson the example teaches: the shipped suite was *green* yet *meaningless* about the one thing the commit fixed (it never reproduced the bug), and its `shard ≤ budget` assertion was a *wrong invariant passing only by data avoidance* — both invisible to reading, both surfaced by execution.

## Worked example — `catalog_extension@6a21f3b7` (feature-add, `CheckFileValid`)

A second shape: a *feature*, not a bug fix — where repro-on-parent is N/A and the green is meaningless because **no test exists at all**.

- **Contract surface:** the diffstat is the verdict — 126 insertions across header + impl + a design note, **zero test files**. New C client-lib call `CheckFileValid(filepath, *valid)`. The design note's stated contract is a *distinction*: "non-zero on transport error, so a file-clean caller never mistakes an RPC blip for `valid=false` and deletes a live file."
- **Cross-read:** the 38-line diff is within reliable direct read. Code matches the contract (error → `-1`, `*valid` untouched; mirrors `GetInvalidateFile`). The load-bearing server fact — absent file returns *success + Found=false*, not an error — verified independently in `catobj_file_mgr.go` (`*found=ok; if !ok {return nil}`), not taken from the note.
- **Invariants:** the contract *is* the invariant set: error≠invalid (highest stakes — caller deletes files), presence-mapping, arg validation, `*valid` written only on success.
- **Falsify:** *Repro-on-parent* — **N/A** (the function is new; nothing to go red on the parent). The real headline is the **absent contract test**, especially its error branch. Delivered a C harness: Tier 1 (dead-port → `rc≠0` AND a `valid=true` sentinel stays true — the data-loss guard, no server needed) + Tier 2 (present/absent round-trip, automating the note's one-off manual run). *Mutation* — kill-rate is **0% by construction** until a test exists; the harness ships the calibration mutations that the new tests must kill.
- **Residual seam:** correctness assumes every successful response carries a populated `Found` field; `found` defaults `false`, so a malformed-but-"successful" response would read a live file as `valid=false`. Only the present-path round-trip test exercises it. `disposition: unresolved` — and it is worth seeing why, because the earlier wording of this very item read *"low risk, but conceptual"*. That adjective was sitting on top of an **unqueried irreversible outcome**: this item's sink is the *caller*, and the contract's whole point (above) is that a file-clean caller must never mistake an RPC blip for `valid=false` and delete a live file. So if any caller deletes on that branch, recoverability is `irreversible` and the token is `must-fix`; if every caller only logs, it is `guard-then-ship`. The resolving query is one line — `grep` `CheckFileValid`'s callers for a delete on the `valid=false` branch — and until it has been run **no token is writable**. This is the exact decay [GRADING.md](GRADING.md)'s banned-word list exists to stop: a severity adjective is what an unqueried axis looks like once it has been written down.

The lesson: for a feature-add, "is the green real?" usually answers itself at the contract surface — *there is no green*, only a design note asserting the code works and a manual run nobody can repeat. The skill's job is to convert that self-report into a repeatable contract test, error branch first.

## Worked example — `catalog@47bb4790` (tests exist, but have a hole; mutation exposes it)

The third and most subtle shape: a well-engineered change that **ships real tests** — the case `/verification-overview` renders 🟢 with confidence. Falsification still found a hollow spot, by *executing* a mutation matrix rather than reading the tests.

- **Contract surface + cross-read:** shards an oversized transaction change-list under the FDB limit (sibling of `f3fe7541`). Three test files. The safety claim is a write-ordering argument: "status reaches Committed only after all shards are durably written." Verified directly in `SaveCatobjTxn` (marker written first with status `Started`; `Committed` only in a later phase) and the crash recovery (`walkTxnStates → Cleanup → ClearRange`) — **SAFE**. The blind cross-read flagged a "committed txn returns partial changes = silent corruption" RISK; **verification downgraded it** — the only consumer (cleanup) *deletes* keys, never *applies* them, so it's at worst a narrow conditional leak, not corruption. (Second time a sub-agent over-graded a RISK — the cross-read is not a rubber stamp.)
- **Falsify (executed mutation matrix on the extracted `splitChangesByBytes`):** the shipped split test asserts count / order / no-empty / that-a-split-happens — but **never that a shard stays ≤ budget**, the function's whole purpose.

  | mutation | shipped test | added budget-bound assert |
  |---|---|---|
  | drop `perPathFraming` (undercount → shards exceed budget → reintroduces the 2101 overflow) | **PASS (survives)** | **FAIL (kills)** |
  | `>` → `>=` (split one path earlier) | PASS | PASS — equivalent mutant |
  | allow large over-budget | FAIL | FAIL |
  | stop byte accounting | FAIL | FAIL |

  The shipped suite catches *gross* accounting breakage but is **blind to the modest-over-budget direction** — exactly the dangerous regression. Note: this test *did* cover the lone-over-budget escape hatch that `f3fe7541`'s archive test missed — yet both still omit the budget-bound assertion.
- **Residual seam:** whether the downgraded #3 is even a leak depends on the pre-commit write model (are per-object keys written before commit?) — not confirmable by any tool; needs a one-line answer from someone who knows the write model.

The lesson: a green, plausible-looking test suite can still be **blind in the one direction that matters**. Reading the tests as a spec *suggested* the gap (no budget assertion); only the executed mutation matrix *proved* it — a survivor in the dangerous direction, a kill once the missing assertion is added.
