# Results

Append one row per (case × prompt × run) measurement.

## Run log

| Date | Case | Prompt | Catches | FP | Misses | CV | Tokens | Seconds | Notes |
|---|---|---|---|---|---|---|---|---|---|
| _empty_ | | | | | | | | | |

## Per-prompt summary

(Compute after at least one full case-matrix run.)

| Prompt | Total catches | Total FP | Catch rate | FP rate |
|---|---|---|---|---|
| v1-minimal | | | | |

## Per-failure-mode summary

| Failure mode | v1 catch rate | v2 catch rate | Marginal improvement |
|---|---|---|---|
| enumeration | | | |
| absolute-language ("single hook") | | | |
| reused-at-x | | | |
| narrative-fabrication | | | |
| baseline (FP risk) | | | |

## Notes

- A "catch" requires the falsifier to flag the planted trap with correct evidence (truth.yaml's `if_wrong_evidence` matches roughly).
- A "false positive" is flagging a correct claim as WRONG.
- A "miss" is failing to flag a planted trap.
- CV usage counts: tracked separately to evaluate whether the CANNOT VERIFY discipline (rule 3) is being applied appropriately or as a soft-WRONG escape.
