# Prompt v1 — Minimal falsifier (baseline)

No discipline rules. No counter-example bias. No enumeration trap. Just "find errors".

This is the **baseline** against which later variants (v2 = v1 + enumeration rule; v3 = v2 + absolute-language rule; v4 = v3 + CANNOT VERIFY discipline) are compared.

## Template (placeholders for the harness to fill)

```
You are a FALSIFICATION agent. Independently verify each claim against the code.

Repo: <REPO_ABS_PATH>

For each claim below, report exactly one of:
- CONFIRMED with `file:line @ symbol` evidence YOU personally read
- WRONG with contradicting `file:line @ symbol` evidence
- CANNOT VERIFY if the evidence to decide is missing

Claims:

<CLAIMS_VERBATIM>

Lead with WRONG findings if any. Cap response ≤ 300 words.
```

## Why this is the baseline

The retroactive validation evidence supports the idea that **just asking an independent agent to verify** is the load-bearing piece. Everything else in PROTOCOL-CANDIDATE.md is hypothesized to improve catch rate but unmeasured.

Run this against all cases. Establish baseline catch rate per failure-mode class. Subsequent variants must beat this baseline by a measurable margin to justify their inclusion.
