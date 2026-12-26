---
name: error-and-shrinkage-check
description: Use when fitting continuous PK/PD or longitudinal data and before interpreting residuals, BLQ samples, or population EBE plots. Diagnoses residual weighting (additive vs. proportional vs. combined), BLQ censoring bias (M1 vs. M3), eta-shrinkage, and Visual Predictive Checks in plain English.
---

# Error-model and shrinkage check

Source: **Modeling notes** by Chloe George, [M6](https://chloelzebub.github.io/notes/m6-error-models.html), [M13](https://chloelzebub.github.io/notes/m13-population.html),
built on Beal (2001), Bergstrand & Karlsson (2009), Savic & Karlsson (2009), Bergstrand et al. (2011),
and Nguyen et al. (2017). License: MIT.

## What this file is

A working aid, not a product. It explains **measurement error and censoring** for both a modeler
fitting data and a reader/layperson checking whether a plotted fit deserves trust. These checks can flag a poor description of scatter or unreliable individual summaries. A clean result leaves the structural model open to question.

## Plain-English primer

- **Residual (`y_obs − y_pred`):** the gap between each measured dot and the model's curve.
- **Additive vs. proportional noise:** if your lab ruler is off by `±1 unit` everywhere, noise is *additive*.
  If it is off by `±15%`, noise is *proportional* (tiny error at small numbers, huge error at big numbers).
- **BLQ (Below Limit of Quantification):** samples too faint for the lab instrument to read accurately.
  Simply deleting them (*M1*) can leave unusually high values in the tail.
- **Shrinkage (population/NLME models):** when a patient only has 1–2 sparse samples, the model leans heavily
  on the population average to guess that patient's parameters—*shrinking* their deviation η toward zero.

## The checks (in order)

**1. Residual fan check (additive vs. proportional vs. combined)**
- Compute both raw residuals `r = y_obs − y_pred` and weighted residuals `w = r / σ(y_pred)`.
- Plot `w` against `y_pred` and against `time`, and check the Spearman rank correlation between `|w|` and
  `y_pred` (plus visual inspection for a megaphone/fan shape).
- Compare the raw and standardized fans. I use ρ above 0.35 as a reason to look closer. Check sample size,
  repeated measures, dose groups, assay limits and trends over time. Compare additive, proportional
  and combined error under the full likelihood, including the log SD term when variance depends on the fit.
- A time trend can come from the mean model, event times or correlated errors. A single plot cannot
  choose among them. For NLME, name the residual definition and conditioning used.

**2. BLQ censoring check (Beal 2001; Bergstrand & Karlsson 2009)**
- Count the fraction of observations below LLOQ (`% BLQ`) overall and specifically in the late elimination phase.
- I review the terminal window even below 5% overall. Record limits by observation. Never turn a BLQ
  result into a measured zero. If any influential window is censored, compare deletion with a censored
  likelihood. Under normal errors a censored row contributes `log Φ((LLOQ − prediction)/σ)`. Evaluate
  on the modeled scale with a stable log CDF, conditional on random effects where applicable.
- Report the change in estimates. Calling it bias needs a known reference and repeated sampling.

**3. Population `η`-shrinkage check (Savic & Karlsson 2009)**
- For each random effect `η_i`, compute `shrinkage = 1 − SD(η̂_i) / ω` (using the estimated population SD `ω`).
- This is a cohort statistic. Keep negative estimates and explain when the observed SD exceeds ω.
  If ω is zero the ratio is undefined. Above 25% I flag EBE scatterplots for closer review, as in M13.
  Below that threshold a plot still needs supporting evidence. Test covariates inside the likelihood.
- Always distinguish **between-patient variability (`ω`)** from **uncertainty in the typical value (`SE` of `θ_pop`)**.

**4. Visual Predictive Check (VPC / pcVPC)**
- Simulate many datasets (≥ 500 replicates) from the fitted model including `ω` and `σ`, and overlay the
  observed 5th/50th/95th (or 10th/50th/90th) percentiles against the simulated ribbons.
- Match the observation schedule, censoring and doses. Compute the percentiles in each replicate
  and show uncertainty around each percentile. Consider stratification or prediction correction
  when doses or covariates vary. Check whether the correction itself is well defined.
- One point outside a ribbon can occur by chance. Look for patterns across bins, assess bin counts,
  then check the mean, variability, observation process and sampling design.

## What to hand back

| Check | Metric | Result | Status (PASS / FLAG / STOP) | Action |
|---|---|---|---|---|

Add a plain-English bottom line naming: (1) whether the noise assumption fits, (2) how handling BLQ samples affected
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
  2. BLQ censoring (tail below LLOQ) — compares estimation errors under deletion and censoring in one draw.
  3. 12-subject simulated cohort with real 1D Empirical Bayes (MAP) estimation — confirms dense (8 pts/pt)
     shows low shrinkage while sparse (1 pt/pt at `t = 13 h`) triggers the `> 25%` shrinkage warning.
- Not yet tested on blind clinical datasets or non-Claude assistants.
