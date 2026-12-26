# Validation report: `error-and-shrinkage-check`

Run date: 2026-12-26.
Script: `validate_error_shrinkage.py` (Python + numpy/scipy; zero external data).

## Command and output

```text
python skills/error-and-shrinkage-check/validation/validate_error_shrinkage.py

=== Check 1: Residual fan test (15% proportional CV) ===
Spearman(|r|, y_pred): additive=0.601, proportional=-0.049   PASS=True

=== Check 2: BLQ censoring (M1 drop vs M3 likelihood) ===
BLQ=45.3% | ke_true=0.350, M1=0.299 (err 14.5%), M3=0.329 (err 6.1%)   PASS=True

=== Check 3: 12-subject EBE eta-shrinkage ===
Dense (8/pt)=0.03, Sparse (1/pt @ 13h)=0.48   PASS=True

ALL VALIDATION CHECKS PASSED.
```

## What this proves and what it does not

- Confirms the residual fan check distinguishes additive vs. proportional weighting cleanly.
- In this draw, deletion gave 14.5% error and censoring gave 6.1%. This comparison alone cannot
  estimate bias over repeated studies. The repeated experiment in M6 uses a different observation model.
- Confirms real 1D Empirical Bayes estimation produces low shrinkage on dense sampling (`0.03`) and crosses
  the warning threshold on sparse single-sample data (`0.48`).
- Does **not** test full multivariate NLME fits, pcVPC binning edge cases, or real clinical datasets.
