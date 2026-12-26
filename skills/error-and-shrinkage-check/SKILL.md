---
name: error-and-shrinkage-check
description: Use when fitting continuous PK/PD or longitudinal data and before interpreting residuals, BLQ samples, or population EBE plots. Diagnoses residual weighting (additive vs. proportional vs. combined), BLQ censoring bias (M1 vs. M3), eta-shrinkage, and Visual Predictive Checks in plain English.
---

# Error-model and shrinkage check

Source: **Modeling notes** (`M6`, `M13`) by Chloe George (https://chloelzebub.github.io/notes/),
built on Beal (2001), Bergstrand & Karlsson (2009), Savic & Karlsson (2009), Bergstrand et al. (2011),
and Nguyen et al. (2017). License: MIT.

## What this file is

A working aid, not a product. It explains **noise and missing-bottom diagnostics** for both a modeler
fitting data and a reader/layperson checking whether a plotted fit deserves trust. Passing these checks does
not prove the structural model is right—it only confirms the noise model and individual-level summaries are
not misleading you.

## Plain-English primer

- **Residual (`y_obs − y_pred`):** the gap between each measured dot and the model's curve.
- **Additive vs. proportional noise:** if your lab ruler is off by `±1 unit` everywhere, noise is *additive*.
  If it is off by `±15%`, noise is *proportional* (tiny error at small numbers, huge error at big numbers).
- **BLQ (Below Limit of Quantification):** samples too faint for the lab instrument to read accurately.
  Simply deleting them (*M1*) throws away the lowest values and tilts the tail of the curve artificially high.
- **Shrinkage (population/NLME models):** when a patient only has 1–2 sparse samples, the model leans heavily
  on the population average to guess that patient's parameters—*shrinking* their estimate toward zero.

## The checks (in order)

**1. Residual fan check (additive vs. proportional vs. combined)**
- Compute both raw residuals `r = y_obs − y_pred` and weighted residuals `w = r / σ(y_pred)`.
- Plot `w` against `y_pred` and against `time`, and check the Spearman rank correlation between `|w|` and
  `y_pred` (plus visual inspection for a megaphone/fan shape).
- Decision rule:
  - Clear fan (`|r|` grows strongly with `y_pred`, Spearman `ρ > 0.35`): **Stop** using unweighted/additive
    error; switch to proportional (`σ = b · y_pred`) or combined (`σ = sqrt(a² + (b · y_pred)²)`).
  - Funnel narrows on the right: check for log-transformation mismatch or ceiling/floor effects.
  - Weighted residuals still trend up-and-down across *time*: that is a **structural** misspecification
    (not an error-model problem)—hand off to `mechanistic-multiverse-analysis` or add the missing mechanism.

**2. BLQ censoring check (Beal 2001; Bergstrand & Karlsson 2009)**
- Count the fraction of observations below LLOQ (`% BLQ`) overall and specifically in the late elimination phase.
- If `% BLQ < 5%`: note it explicitly; M1 vs. M3 rarely moves estimates much.
- If `% BLQ ≥ 5%` (especially ≥ 10% in the tail):
  - **Stop** dropping BLQ points (M1) or blindly substituting `0`.
  - Use **M3** (exact censored likelihood: add `log Φ((LLOQ − y_pred) / σ)` for each BLQ sample) and compare
    the estimated elimination rate `k_e` (or `CL`) against M1 to show how large the bias was.

**3. Population `η`-shrinkage check (Savic & Karlsson 2009)**
- For each random effect `η_i`, compute `shrinkage = 1 − SD(η̂_i) / ω` (using the estimated population SD `ω`).
- Thresholds:
  - `< 20%`: EBEs reflect individual data well.
  - `20%–30%`: caution—interpret EBE scatterplots carefully.
  - `> 25%–30%`: **Flag** every EBE-vs-covariate plot (e.g., weight, age) as unreliable. Test covariates
    directly inside the NLME likelihood instead of hunting for trends in shrunk dots.
- Always distinguish **between-patient variability (`ω`)** from **uncertainty in the typical value (`SE` of `θ_pop`)**.

**4. Visual Predictive Check (VPC / pcVPC)**
- Simulate many datasets (≥ 500 replicates) from the fitted model including `ω` and `σ`, and overlay the
  observed 5th/50th/95th (or 10th/50th/90th) percentiles against the simulated ribbons.
- Use **prediction-corrected VPC (pcVPC)** (Bergstrand et al. 2011) whenever doses or covariates vary across
  patients.
- If observed outer lines sit outside the simulated band, the variability model (`ω` or `σ`) is misspecified
  even if the median curve looks perfect.

## What to hand back

| Check | Metric | Result | Status (PASS / FLAG / STOP) | Action |
|---|---|---|---|---|

Add a plain-English bottom line naming: (1) whether the noise assumption fits, (2) whether BLQ samples biased
the tail, and (3) whether individual patient estimates are safe to plot against covariates.

## Where this breaks

- Small datasets (`n < 15`) have noisy Spearman correlations and ragged VPC percentiles—read plots visually
  alongside metrics and widen bins rather than over-interpreting one point.
- M3 censoring assumes the assay error model is right below LLOQ (often an additive floor is needed inside a
  combined error model so `σ` does not collapse to zero as `y_pred → 0`).
- Shrinkage assumes `ω` itself was estimated accurately; a badly underestimated `ω` can mask poor individual data.

## Trials

- **Planted validation (`validation/validate_error_shrinkage.py`, 2026-12-26):** 3 synthetic checks (see
  `validation/REPORT.md`):
  1. Proportional-error PK dataset (15% CV) — detects megaphone fan under additive weighting and flattens it
     under proportional weighting.
  2. BLQ censoring (tail below LLOQ) — quantifies upward bias in tail / downward bias in `k_e` under M1 drop
     and verifies M3 likelihood recovers `k_e` accurately.
  3. 12-subject simulated cohort with real 1D Empirical Bayes (MAP) estimation — confirms dense (8 pts/pt)
     shows low shrinkage while sparse (1 pt/pt at `t = 13 h`) triggers the `> 25%` shrinkage warning.
- Not yet tested on blind clinical datasets or non-Claude assistants.
