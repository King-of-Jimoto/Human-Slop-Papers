# Example Paper or Operator Title

> [!WARNING]
> **AI-generated / not human-reviewed (not a definitive claim):** Treat this write-up, interpretation, and reproducer as a candidate lead to verify against the primary source.

**One-sentence summary of the candidate discrepancy or boundary condition.**

[Source reference](https://arxiv.org/abs/0000.00000) · [Index (EN)](../../README.en.md) · [Index (JA)](../../README.md)

<!-- AUTO-CASE-META:START -->
<!-- Run `python3 scripts/update_readme.py` after filling in case.json. -->
<!-- AUTO-CASE-META:END -->

## Claim / Expected Property

State the exact equation, algorithm step, or API invariant from the pinned reference.

## Minimal Counterexample

Describe the minimal input and the exact numeric discrepancy observed.

## Matched Control

Describe the control condition (e.g. exact arithmetic, FP64 reference, or fixed code) that isolates the cause.

![Verification plot](verification.svg)

## Scope and Limitations

State clearly what this check does **not** claim (e.g. production incidence, published model rankings, or author intent).

## Verification Artifacts

[case.json](case.json) · [reproduce.py](reproduce.py) · [expected.txt](expected.txt) · [verification.svg](verification.svg)

Run `python3 reproduce.py` (or `python3 scripts/validate.py --case "<your-folder>"` from the repository root).

<!-- AUTO-CASE-DETAILS:START -->
<!-- Run `python3 scripts/update_readme.py` after filling in case.json. -->
<!-- AUTO-CASE-DETAILS:END -->
