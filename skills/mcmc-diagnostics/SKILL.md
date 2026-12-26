---
name: mcmc-diagnostics
description: Use after running Bayesian estimation (MCMC / HMC / Stan / PyMC / NumPyro) and before reporting posterior summaries or predictive bands. Audits convergence (split R-hat, n_eff, acceptance), prior-vs-posterior contraction, and separates credible, prediction, and structural uncertainty intervals in plain English.
---

# MCMC and uncertainty diagnostics

Source: **Modeling notes** by Chloe George, [M9](https://chloelzebub.github.io/notes/m9-bayesian.html), [M10](https://chloelzebub.github.io/notes/m10-uncertainty.html),
built on Metropolis et al. (1953), Hastings (1970), Gelman & Rubin (1992), Carpenter et al. (2017),
Vehtari et al. (2021), and Kennedy & O'Hagan (2001). License: MIT.

## When you have the data

Four traces can look centered on the same number while two chains wander three times as far. I check the distance from the median as well as the values themselves.

For a numerical task, start with the [bundled Python tools](scripts/chains.py). **Call the existing functions for the parts they cover.** Read [the example and conventions](references/running.md) before writing a wrapper. Keep your data, units and decision rule. If the model or estimator needs something different, explain the difference and adapt that part. Keep the helper alongside any program that imports it. For a conceptual question, use the checks below.

## What this file is

A working aid, not a product. It guards against two classic Bayesian mistakes—trusting an unconverged chain
and reporting a parameter-only credible ribbon as if it captured future-patient or structural uncertainty—while
explaining every metric plainly for readers new to Bayesian modeling.

## Plain-English primer

- **Prior:** what you think is plausible before looking at the new data.
- **Posterior:** your updated belief after combining the prior with the data.
- **MCMC chain:** a guided random walk exploring the posterior. Good chains wander freely across the whole
  hill; bad chains creep in tiny steps or freeze on one ledge.
- **Credible interval:** a posterior interval for a named quantity, such as a parameter or mean curve.
  A posterior predictive interval for a new observation also includes the relevant observation process
  and, for a new person, any between-person variation.

## The checks (in order)

**1. Multi-chain convergence (at least 4 chains from dispersed starting guesses)**
- Compute **rank-normalized split-`R̂`** (Vehtari et al. 2021) for every parameter and derived prediction.
  - State which implementation was used. Prefer the maximum of rank-normalized and folded split R̂.
    A missing or undefined metric remains unassessed. Check constant chains and traces.
  - `R̂ ≤ 1.01`: no warning from this screen alone.
  - `1.01 < R̂ ≤ 1.05`: **Flag**—run longer or reparameterize before trusting tails.
  - `R̂ > 1.05`: **Stop**—chains have not agreed on the posterior; do not report summaries.
- Compute **effective sample size (`n_eff`)** (bulk and tail).
  - Minimum useful rule of thumb: `n_eff ≥ 400` total (~100 per chain) for medians and 95% intervals.
  - Flag low `n_eff` even when `R̂` looks fine. Check Monte Carlo error for the actual endpoints.
    Hold a tail claim if its precision cannot be established. A basic lag estimate cannot fill both columns.

**2. Sampler health**
- Random-walk Metropolis–Hastings: healthy acceptance rate usually sits around `20%–50%` (too high = tiny
  creeping steps; too low = chain stuck repeating values).
- HMC / NUTS (Stan, PyMC, NumPyro): report **divergent transitions** (`> 0` is a flag/stop requiring
  reparameterization or higher `adapt_delta`) and max treedepth hits.

**3. Prior-vs-posterior check (who drove the answer?)**
- Compute **posterior contraction**: `1 − Var(post) / Var(prior)` for each parameter.
  - Close to `1.0` means the posterior is much narrower on this scale.
  - Close to `0.0` means similar variances. Compare location and shape as well. A posterior can move with no change in variance.
- On sparse datasets, re-run with a prior twice as wide (or shifted) and report whether the conclusion moves.

**4. Posterior predictive check (PPC) & interval labeling**
- Simulate new noisy datasets from posterior draws and overlay against the observed data.
- Label **every** plotted ribbon with the exact uncertainty layers included:
  - *Parametric / credible only* (mean curve uncertainty)
  - *Prediction* (parameters + residual / between-patient noise)
  - *Structural* (alternative model equations, from `mechanistic-multiverse-analysis`)
- Never present a narrow credible band as a prediction interval, and never present a multiverse range as a
  probabilistic credible interval.

## What to hand back

| Parameter / quantity | Split `R̂` | Bulk ESS | Tail ESS | Accept / Div | Contraction | 95% CrI | Status |
|---|---|---|---|---|---|---|---|

Followed by a plain-English summary stating: (1) whether chains agreed, (2) which parameters were learned from
data vs. mostly echoed the prior, and (3) which uncertainty layers are inside the final plot.

## Where this breaks

- Split-`R̂` can miss two isolated modes if every chain starts inside the same basin—always disperse starts
  across the plausible prior range.
- Contraction measures variance reduction, not bias; if the model equations are wrong, the data can contract
  tightly around a *wrong* number (which PPC helps catch).
- Simple random-walk MCMC struggles badly in correlated or >10-parameter ODEs; switch to NUTS/HMC or
  reparameterize on log scale before blaming the model.

## Trials

- **Planted validation (`validation/validate_mcmc.py`, 2026-12-26):** 3 synthetic 4-chain trials on a
  nonlinear oral PK parameter fit (see `validation/REPORT.md`):
  1. Well-tuned step scale (`0.17`) — recovers planted `log(k_a)` inside 95% CrI, `R̂ < 1.01`, healthy acceptance.
  2. Large step (`3.5`), 3% acceptance, split R̂ = 1.0062 and basic ESS = 226. The last two
     diagnostics tell different stories. Hold the interval. The script uses an unfolded rank-based
     split statistic and a simple lag estimate. M9 uses classical R̂ with two chains. Neither
     example tests full bulk and tail ESS.
  3. Sparse vs. dense sampling — verifies posterior contraction clearly jumps from prior-dominated to
     data-dominated.
- Not yet tested on HMC/NUTS divergent real-world clinical models.

[Run the executable checks](validation/test_chains.py) from this folder. The examples use synthetic data.
