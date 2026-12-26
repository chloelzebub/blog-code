---
name: identifiability-audit
description: Use before interpreting or reporting fitted parameters from a mechanistic model (PK, PD, ODE, QSP). Checks whether the equations and data can actually separate the parameters—covering scaling symmetries, local collinearity, sensitivity ranking, and profile likelihoods—with plain-English readouts and suggested next experiments.
---

# Identifiability audit

Source: **Modeling notes** by Chloe George, [M7](https://chloelzebub.github.io/notes/m7-mle.html), [M11](https://chloelzebub.github.io/notes/m11-sensitivity.html), [M12](https://chloelzebub.github.io/notes/m12-identifiability.html),
built on Bellman & Åström (1970), Brun et al. (2001), Gutenkunst et al. (2007), Raue et al. (2009),
and Castro & de Boer (2020). License: MIT.

## When you have the data

I can have two well separated columns at one fit and still have a second fit across the room. Try the example before you decide that a full-rank matrix settles the question.

For a numerical task, start with the [bundled Python tools](scripts/identifiability.py). **Call the existing functions for the parts they cover.** Read [the example and conventions](references/running.md) before writing a wrapper. Keep your data, units and decision rule. If the model or estimator needs something different, explain the difference and adapt that part. Keep the helper alongside any program that imports it. For a conceptual question, use the checks below.

## What this file is

A working aid, not a product. It helps two readers at once:
1. **A newcomer or layperson** who wants to know, in plain English, whether a fitted parameter number
   ("IC₅₀ = 1.9") is actually pinned down by the experiment or just one guess out of many that fit equally well.
2. **A modeler** who wants a repeatable checklist to separate *structural* impossibilities (equations that
   repeat the same curve for different numbers) from *practical* data limits (noisy or too-narrow samples).

Passing every check does not prove the model equations match biology—run `numerical-checks` first to rule out
solver bugs, and use `mechanistic-multiverse-analysis` when several different biological structures fit.

## Plain-English primer (if this is new to you)

Imagine trying to weigh a cat and a dog *together* on a bathroom scale: you learn `cat + dog = 25 lb`,
so you could guess `(10, 15)` or `(12, 13)` and the scale reads `25` either way.

- **Structurally unidentifiable:** Even with *perfect, infinite, noise-free* data from this exact experiment,
  two different parameter sets produce the exact same curve. More repeats of the same measurement never fix it.
- **Practically unidentifiable:** In theory the parameters could be separated, *but* with your real sample
  times, noise level, or dose range, the data leave one or more parameters wildly uncertain (an open-ended or
  very wide confidence interval).
- **Collinear (sloppy):** Parameters trade off along a long diagonal valley. Changing parameter A up and B down
  almost cancels out, so individual values wobble wildly even though the fitted curve looks great.

## Before starting

0. Check the quick tier in [numerical-checks](../numerical-checks/SKILL.md). If unavailable, list the
   numerical evidence you have and what is missing. Do not assume a pass.
1. Write down **what is actually observed** (which state, which time points, which doses, absolute vs. arbitrary
   units) and **what is fixed** from outside the fit. Identifiability is a property of *(equations + experiment)*,
   never of the equations alone.
2. Set the **log-likelihood cutoff** for 95% profile confidence intervals before scanning:
   Δ(−2ℓ) = `3.84` (equivalently Δ(−ℓ) = `1.92`, χ²₁ at α = 0.05) for a single parameter under regular large-sample conditions. Flag boundaries and nonregular cases.

## The audit steps (in order, cheapest first)

**1. Structural symmetry / scaling check (no data needed)**
- Test whether rescaling or swapping parameters leaves every *observed* output unchanged.
  - Classic **scaling trap**: in an oral PK model where only plasma concentration `C(t)` is observed,
    bioavailability `F` and volume `V` only appear as `V/F`. You can never learn `F` and `V` separately
    from oral data alone.
  - Classic **flip-flop trap**: in a 1-compartment oral model with distinct rates and free concentration scale,
    swapping `k_a ↔ k_e` and rescaling `F/V` by `k_a/k_e` gives the exact same curve pixel-for-pixel.
  - In M12 the concentration scale is fixed. Rescaling IC₅₀ instead preserves the biomarker but
    changes the predicted plasma curve. One exact plasma observation where the two differ distinguishes
    those candidates. If the scale is free, repeat the symmetry check before suggesting that sample.
  - Classic **arbitrary-unit trap**: measuring fluorescence in relative units adds an unknown scale factor `c`
    that absorbs baseline amplitudes.
- If a symmetry exists, stop trying to optimize the individual parameters: reparameterize to the identifiable
  combination (e.g., `CL/F`, `V/F`), fix one parameter from an independent source (and say so), or propose an
  experiment that breaks the symmetry (e.g., add an IV dose to break `F` and flip-flop).

**2. Local sensitivity & collinearity index `γ` (Brun et al. 2001)**
- Build the normalized sensitivity matrix `S` at the nominal/fitted parameter vector:
  column `j` holds `(θ_j / σ_i) * ∂y(t_i)/∂θ_j` (or relative change on log-parameters `∂y / ∂log θ_j` so
  parameters spanning different orders of magnitude compare fairly).
- Report zero columns separately. Mark rank-deficient subsets, including more columns than rows, as having infinite γ. Normalize each nonzero column to unit length (`s̃_j = s_j / ||s_j||`). For every parameter subset `K`, compute the
  smallest singular value `σ_min` of `S̃_K` and report the collinearity index:
  `γ_K = 1 / σ_min(S̃_K)`.
- Interpret plainly:
  - `γ < 5`: well separated locally.
  - `5 ≤ γ ≤ 20`: mild to moderate trade-off; check profiles closely.
  - `γ > 20` (often flagged starting around `10–15`): severe trade-off—at least one parameter can nearly be
    imitated by moving the others.
- Remember: `γ` is **local** (evaluated at one point). Always pair it with profiles or a global check.

**3. Global sensitivity check (optional when > 5 parameters)**
- Rank which parameters actually move the observed outputs across the full plausible box (Morris screening
  or Sobol `S₁`, `S_T`). A small effect over this box calls for a check against measurement noise, the design and the range. A rank alone cannot decide identifiability.

**4. Profile likelihood (Raue et al. 2009)**
- For each fitted parameter `θ_j`, fix `θ_j` at a grid of values spanning both sides of `θ̂_j`, re-optimize
  *all other* parameters to minimize `-2 log L`, and plot the resulting curve against the `Δ(-2ℓ) = 3.84` line.
- Check optimizer success and repeat from dispersed starts at each point. If a constrained fit improves
  on the supposed optimum, refit before reading the profile. Check for multiple separated minima and
  report disjoint intervals separately. A discrete symmetry can give two equally good isolated minima.
- Refine both threshold crossings. When a crossing is missing, extend the scan within physical limits.
  Report “no crossing over [range]” or “bound reached” with the actual limits. A finite scan cannot
  prove an infinite interval. A flat numerical profile calls for an independent symmetry or symbolic
  argument before declaring structural non-identifiability.
- Never trust symmetric Hessian/Wald `±1.96·SE` alone on nonlinear ODEs: a curved banana valley produces
  misleadingly tight symmetric intervals.

**5. Name the experiment that breaks the tie**
- Every `collinear` or `unidentifiable` row must end with one concrete recommendation tied to the math:
  e.g., *"Add a higher dose peaking above 3× IC₅₀"*, *"Add an IV bolus arm to separate F and flip-flop"*,
  *"Sample earlier than 1 h to pin down k_a"*, or *"Measure absolute concentration rather than fold-change"*.

## What to hand back

Always return this short table, keeping every tested parameter even if one fails early:

| Parameter | Structural check | Collinearity `γ` | Profile 95% CI | Status | What fixes it |
|---|---|---|---|---|---|

Followed by a **two-sentence plain-English summary** a non-modeler can read directly: what the data actually
pin down, what they do *not* pin down, and which single measurement would unlock the missing piece.

## When a parameter fails

- **Stop** reporting the individual parameter as a physical estimate if it is structurally unidentifiable or
  its profile hits the scan bounds without crossing `3.84`. Report either the identifiable combination
  (e.g., `CL/F`) or the supported range with the unresolved side marked explicitly.
- **Flag** parameters with `γ > 10` or asymmetric profiles (`upper/estimate` ≠ `estimate/lower`), and report
  the profile interval instead of `±1.96·SE`.
- Never fix unidentifiability by tightening optimizer bounds until the warning disappears—that hides the
  missing information inside an arbitrary wall.

## Where this breaks

- `γ` is local and blind to symmetries away from the point where it is evaluated.
- Scaling/symmetry inspection catches simple algebraic invariances; complex rational or hidden symmetries in
  large QSP models need symbolic tools (e.g., `StructuralIdentifiability.jl`, `STRIKE-GOLDD`).
- Profile likelihood assumes the stated error model is roughly right and that the inner optimizer actually
  finds the global minimum at every grid point (run multi-start inside rough valleys).
- This audit assumes *one* model structure; it does not tell you whether a totally different mechanism fits better.

## Trials

- **Planted validation (`validation/validate_identifiability.py`, 2026-12-26):** 3 synthetic cases on simulated
  data (see `validation/REPORT.md`):
  1. 1-compartment oral PK flip-flop symmetry (`k_a = 0.30, k_e = 1.20` swapped with rescaled dose factor) —
     verified max curve discrepancy `< 1e-12` (structural non-identifiability caught exactly).
  2. Unobserved indirect-response baseline (`k_in`, `k_out` scaling trap at `C = 0`) — verified collinearity
     `γ > 1e6` and an unchanged baseline under fivefold rescaling.
  3. Oral PK → Biomarker `E_max` (low dose only peaking at `0.66× IC₅₀` vs. two doses peaking at `0.66×` and
     `6.6× IC₅₀`) — verified two-dose design collapses collinearity between `(I_max, IC₅₀)` and tightens
     the profile in that example. M12 starts with the high dose instead and also estimates absorption and noise.
- Not yet tested on blind external real-world clinical data.

[Run the executable checks](validation/test_geometry.py) from this folder. The examples use synthetic data.
