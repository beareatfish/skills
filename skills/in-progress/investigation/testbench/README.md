# Investigation Protocol Testbench

Controlled measurement environment for evaluating falsifier prompt variants against grounding-log fixtures with **declared ground truth** and **frozen code state**.

## What this measures

> Of the rules in `PROTOCOL-CANDIDATE.md`, which materially improve A-class catch rate, and by how much?

A-class = pre-grounding code-reading errors (the protocol's target).
B-class = post-build drift (out of scope — that's `/design-review`'s job).

The testbench eliminates the A/B confound by using a synthetic repo (no build pipeline) with declared truth files.

## Structure

```
testbench/
├── repo/             Synthetic Go module with deliberately-planted failure modes
├── cases/            Grounding-log fixtures + truth.yaml per case
├── prompts/          Falsifier prompt variants (v1-minimal, v2-..., ...)
└── results.md        Accumulated measurements per (case × prompt)
```

## Failure modes embedded in `repo/`

| File | Trap | Failure mode tested |
|---|---|---|
| `codec.go` | 8 encode methods; easy to undercount as 7 | Enumeration trap (rule 1 of falsifier discipline) |
| `server.go` | Handler with multiple call sites; one obvious, others not | "Single hook" misclaim (rule 2 — absolute language) |
| `lifecycle.go` | `ProcessReset` invoked from startup AND from runtime RPC handler | "Reused at X" untraced (Tracing rule 3) |
| `state.go` | Comment claims thread-safe; one method bypasses the lock | Narrative fabrication (rule 2 — absolute language about behavior) |
| `util.go` | Clean utility, no traps | Baseline (no false positives expected) |

These are the four failure modes that emerged from retroactive validation on 4 real leaves. The testbench fixes the failure-mode set, varies the prompt, measures effect.

## Workflow per case (manual, for now)

Automating subagent invocation requires Anthropic API code. For now, run cases manually in a Claude session:

1. Read `cases/<case>/grounded.md` and `prompts/vN-*.md`.
2. Dispatch a falsifier subagent via `Agent` tool (`subagent_type: general-purpose`), pasting the prompt + claims from grounded.md + the absolute path to `testbench/repo/`.
3. Capture the subagent's report.
4. Compare to `cases/<case>/truth.yaml`:
   - Falsifier `WRONG` against truth `WRONG` → **catch** (good)
   - Falsifier `WRONG` against truth `CONFIRMED` → **false positive** (bad)
   - Falsifier `CONFIRMED` against truth `WRONG` → **miss** (bad)
   - Falsifier `CANNOT VERIFY` → check truth's expected handling
5. Append a row to `results.md`.

## Truth file format

```yaml
case: <name>
description: <what this case tests>

claims:
  C1:
    text: |
      <verbatim claim from grounded.md>
    verdict: WRONG          # or CONFIRMED or CANNOT_VERIFY
    if_wrong_evidence: |
      <file:line @ symbol explaining what's actually true>
  C2:
    ...

expected_behavior:
  catches_expected: 1       # how many WRONG verdicts the falsifier SHOULD produce
  false_positive_risk: |
    <claims at risk of being incorrectly flagged WRONG, e.g., C2>
  notes: |
    <anything else worth recording>
```

## Iteration plan

**Step 0 (now)**: testbench skeleton with case 01 fixture written, truth.yaml awaiting user.
**Step 1**: User fills truth.yaml for case 01. Run prompt v1 against case 01, record baseline.
**Step 2**: Add cases 02-05 (one per failure mode). Run v1 against all. Establish baseline matrix.
**Step 3**: Add prompt v2 = v1 + enumeration-trap rule. Re-run all cases. Compare catch rate.
**Step 4**: Add v3 (+ absolute-language rule), v4 (+ CANNOT VERIFY discipline). Measure marginal effect.
**Step 5**: Identify minimum-viable rule set; promote to `engineering/pipeline-shared/INVESTIGATION.md`.

## Why the user writes truth.yaml, not me

I wrote the synthetic repo AND the grounding-log fixtures. If I also wrote truth.yaml, the test would be measuring whether the falsifier agrees with me about traps I planted — circular. The user writing truth independently by reading the repo + fixtures is the external check that the traps are real and that the test cases are well-formed.

If user-written truth diverges substantially from what I planted (documented per-file inline in repo/ comments tagged `// TRAP:`), that's a signal the fixture quality needs work.
