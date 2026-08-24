# investigation/ — in-progress protocol candidate

Code-investigation protocol that was developed in retroactive form (against `status: done` leaves) and surfaced unmeasured risk. Demoted from `engineering/pipeline-shared/` until a testbench can drive evidence-based iteration on what is load-bearing vs scaffolding.

## What's here

- **PROTOCOL-CANDIDATE.md** — the protocol as drafted. Contains the two-tier model, behavioral note template, three falsifier discipline rules, prompt skeleton, and a Field validation section. Treat as draft: the **falsifier-subagent + three discipline rules** mechanism has retroactive evidence; everything else (the two-tier formalization, the behavioral note template, the multi-skill integration table, the artifact-freshness section) is **inferred, not measured**.
- **testbench/** — controlled measurement environment for evaluating which parts of the protocol are load-bearing. See `testbench/README.md`.

## Why demoted

Retroactive falsification on 4 `status: done` leaves surfaced 4 A-class catches (the protocol's target failure mode) and 4-5 B-class build-introduced drift signals (which is `/design-review`'s territory), mixed indistinguishably. Without controlled A/B, we cannot answer "does adding rule N improve catch rate by how much" — only "do current rules collectively catch something".

The full integration into 4 consumer skills (`decompose-design`, `to-implementation`, `diagnose`, `/to-build`) was reverted; only the protocol candidate + testbench remain in this folder.

## Promotion path

1. Run testbench cases against prompt v1-minimal (no discipline rules). Establish **baseline catch rate** per failure-mode class.
2. Add one rule at a time (v(N+1) = vN + one rule). Measure **marginal catch rate improvement** and **false positive rate** on each case.
3. Drop rules with marginal improvement ≈ 0 OR false positive rate > some threshold.
4. Once a minimum-viable rule set is identified, validate on a real in-vivo `/to-implementation` invocation against a triggered leaf (NOT retroactive — falsifier runs during grounding, against pre-build code).
5. Promote the measured subset to `engineering/pipeline-shared/INVESTIGATION.md`; re-integrate into consumer skills **only where the evidence-base supports it**.

The current PROTOCOL-CANDIDATE.md probably contains more than the measured subset will. Expect to drop the behavioral note template and the two-tier formalization unless testbench shows they pay rent.
