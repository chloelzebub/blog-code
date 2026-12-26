# Validation report: `mcmc-diagnostics`

Run date: 2026-12-26.
Script: `validate_mcmc.py` (Python + numpy/scipy; zero external data).

## Command and output

```text
python skills/mcmc-diagnostics/validation/validate_mcmc.py

=== Check 1: Well-tuned 4-chain RWMH ===
acc=0.46, split-Rhat=1.0002, ESS=1902, 95% CrI=[-1.313, -1.024] (truth=-1.204)   PASS=True

=== Check 2: Sticky poorly tuned chain (step=3.5) ===
acc=0.030, split-Rhat=1.0062, ESS=226   PASS=True

=== Check 3: Posterior contraction (dense vs sparse) ===
dense=0.991, sparse=-0.005   PASS=True

ALL VALIDATION CHECKS PASSED.
```

## What this proves and what it does not

- Confirms rank-normalized split-`R̂`, lag-autocorrelation ESS, acceptance rate, and posterior contraction
  behave sensibly across healthy, sticky, dense, and sparse 1D random-walk chains.
- In check 2 the split statistic was 1.0062, acceptance 0.030 and basic ESS 226.
  The acceptance rate and estimated efficiency flagged the problem. The script does not compute
  folded R̂ or separate bulk and tail ESS. M9 uses two chains and classical R̂ for illustration.
- Does **not** test HMC/NUTS divergences, multimodal posteriors, or high-dimensional ODEs.
