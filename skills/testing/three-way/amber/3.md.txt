---
name: virtual-cohort-design
description: Use to design or review a simulated cohort, including parameter distributions, dependence, sampling designs, inclusion rules and checks against target population summaries.
---

# Who got into the cohort?

From *Modeling notes* by Chloe George, [M8](https://chloelzebub.github.io/notes/m8-sampling.html), [M13](https://chloelzebub.github.io/notes/m13-population.html). MIT.

A point in the square becomes a patient only after choosing what the two axes mean. Write down who the cohort is meant to represent before drawing the points.

## From the unit cube to the population

1. Record the target population, exposure, observation times, endpoints, inclusion criteria and intended prediction. Separate targets for selection from withheld checks. With no population data, call the output a candidate ensemble and state the assumptions.
2. For each independent input list units, distribution, scale, support and source. Distinguish differences between people from uncertainty about a population parameter. Draw dependent quantities conditionally or jointly. Derive identities such as `ke = CL/V` from a single set of draws. Ask for the dependence structure if it matters. If unavailable, compare plausible scenarios and label them.
3. Choose the design for the estimate. Ordinary random draws give an easy replication check. Latin hypercube sampling stratifies marginal probabilities. Halton and Sobol are different low-discrepancy sequences. Record algorithm, scrambling, seed, dimension, ordering and N. Use independent randomized replicates for a sampling-error estimate. Redrawing an unchanged deterministic sequence gives no new evidence.
4. Transform probabilities through the chosen distributions. Verify units, identities, marginal quantiles and dependence after transformation and again after selection. Keep candidate IDs and counts for solver failures, infeasible physiology and study exclusions separately. Do not refill or clip a tail silently.
5. Simulate the observation process on the study schedule. Compare requested means, spread, tails and associations. If weighting, give the rule and `N_eff = (Σw)²/Σw²` for nonnegative weights with positive sum. Report concentration of weights, duplicate subjects and any target outside the simulated support. Check stability at larger N and under a second randomized design.

## What is still held out?

Before opening a second center’s data, save the forecast, model version, weights, eligibility rules, endpoints and acceptance criteria. Check that the population, regimen, sampling times and assay support the comparison. Report the original result even if you revise the forecast.

If the comparison changes the model, selection, weights or choice of forecast, record those observations as development data for that revision. Keep any genuinely untouched check separate. Splitting records after seeing a summary of the whole center cannot undo that look. If nothing independent remains, say so and name the next test.

## What to hand back

Return a sampling recipe, a counts table, target versus achieved summaries, held-out comparisons and the prediction that moved most under a change in assumptions. Call missing comparisons unassessed. Preserve the draws and weights when permitted.

## Where this breaks

Matching separate means can pair the wrong people. Acceptance can destroy the original stratification. Weight-based effective size measures concentration of weights and says nothing about unrepresented biology.

## Trials

[Strata, dependence, selection and weights](validation/check.py) on a synthetic cohort. The test has no clinical target.
