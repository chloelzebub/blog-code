---
name: uncertainty-propagation
description: Use when constructing or auditing a forecast interval from fitted parameters, posterior draws, patient variability, observation noise or competing model structures. Distinguish mean curves, future observations and model disagreement.
---

# What went into the band?

From *Modeling notes* by Chloe George, [M9](https://chloelzebub.github.io/notes/m9-bayesian.html), [M10](https://chloelzebub.github.io/notes/m10-uncertainty.html), [M13](https://chloelzebub.github.io/notes/m13-population.html). MIT.

I can draw two quite different bands around the same fitted curve. One asks where the curve lies. The other asks where the next observation will fall.

## Trace one simulated observation

1. Write down the target, population, units, time grid, intervention, conditioning data and requested coverage. Is this the same person again, a new person or a population mean? Distinguish pointwise intervals from simultaneous coverage of a trajectory.
2. Identify the source of parameter uncertainty. Keep the full vector together in a posterior draw or bootstrap refit. Preserve covariance, transformations and constraints. If all that remains is a set of marginal errors, name the missing joint information before making any independence assumption. For MCMC check chain diagnostics and precision of tail quantiles first.
3. For each draw solve the model. For a population mean with nonlinear random effects, average over the population within each draw. Setting all random effects to zero generally gives a typical individual. For an existing subject use their conditional distribution. For a new one draw a fresh set of effects once per subject and retain it across time.
4. Add measurement noise only for a measured outcome. Use the fitted scale, correlation, censoring and sampling schedule. Preserve the latent trajectory separately. Derive a peak or area on each complete trajectory before taking quantiles.
5. Summarize each layer separately. For alternative structures keep the individual predictions visible. A min–max envelope without probability weights describes disagreement. State what evidence would justify any weights before mixing distributions.
6. Repeat with more draws or another seed. Count failed solves and investigate whether they remove a tail. Check calibration on withheld outcomes when available, including the denominator and any subgroup with poor coverage.

## Which side did I miss?

For a central 80% interval I expect about 10% below it and 10% above it with continuous observations. I can get 80 out of 100 inside and miss all 20 on the high side. Show both counts, the denominator and the width. Look again by visit, especially during recovery, and by group. For ties or censoring, state the counting rule and compare with the expected counts under the observation model.

Match the check to the forecast. For a new regimen, leave one whole regimen out at a time when the data allow it. Redo fitting and any tuning inside the training split. Keep each person's history intact and resample people together with all their visits when checking precision. For a decision based on several visits, check the event frequency as well. Pointwise coverage cannot tell you how often the same person crosses twice. Once a check changes the band, save fresh data for the next test.

## Could the failed solves move the endpoint?

Compare the failed fraction with the probability in each tail. For N equally weighted draws, m missing predictions and the empirical quantile at p, take rank `k = ceil(p N)` counting from one. Sort the successful predictions. Put all missing values below them, then above them. The endpoint can run from successful rank `k − m` to rank `k`. A rank outside the successful list leaves that side unresolved unless the model supplies a bound.

For 100 draws with three failures, the 95th percentile could be the 92nd through 95th successful value. State whether the decision changes. For weighted draws move the missing probability mass instead of counting rows. Retry the failed draws and check the precision of the recovered quantiles separately.

## What to hand back

Give each interval a caption naming the estimand, interval type, level, included and omitted layers, pointwise or simultaneous scope and number of usable draws. Report what changed when each layer was added. A proposed analysis with missing draws must stay labelled as a plan.

## Where this breaks

Independent noise can widen an interval for the next measurement even with well estimated parameters. A new measurement also need not represent a new patient. More draws reduce Monte Carlo error while leaving the information in the study unchanged.

## Trials

[Paired draws, a noisy observation and a peak](validation/check.py). The tiny example checks the order of operations. It cannot establish calibration. Two intervals with identical coverage miss on different sides.
