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
- Note from Check 2: all 4 chains happened to sit in the same basin so `split-Rhat` alone stayed close to
  `1.006`, while acceptance (`0.030`) and ESS (`226`) caught the sticky sampler—showing why `R̂` must never
  be read without `n_eff` and acceptance rate.
- Does **not** test HMC/NUTS divergences, multimodal posteriors, or high-dimensional ODEs.
