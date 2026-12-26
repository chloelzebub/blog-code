---
name: pd-mechanism-selection
description: Use to compare direct effects, effect compartments, turnover and transit delays against concentration–response time courses and propose an observation that separates competing explanations.
---

# Where did the delay enter?

From *Modeling notes* by Chloe George, [M4](https://chloelzebub.github.io/notes/m4-pd-blocks.html), [M5](https://chloelzebub.github.io/notes/m5-disease-cases.html). MIT.

The plasma peak came first. That leaves several places to put the delay.

## Compare the explanations

1. Put dose events, measured plasma concentrations, untreated response and treated response on the same clock. Keep their original units. Name the vertical axis. A falling response R and a positive drop R₀ − R trace the same delay in opposite directions. Check whether the peaks are bracketed by samples.
2. Start with a common exposure model, baseline and observation rule. If plasma was never measured, carry absorption and distribution as competing explanations. Allow an untreated drift if the controls show one.
3. Write the smallest set the question needs.
   - A direct single-valued effect `E(C)` gives the same response at the same C on the way up and down, with other drivers held fixed.
   - For `dCe/dt = ke0 (C − Ce)` followed by a strictly monotone effect, scaling the entire input by a positive constant scales Ce when Ce starts at zero. Peak time is preserved. Check proportional exposure before using this test.
   - For turnover, mark the production or removal arrow the drug changes. Anchor `kin = kout R₀` only at equilibrium. Compare onset, time of greatest departure and recovery at each exposure. A saturating input can move the response peak with dose.
   - For a chain of n equal first-order stages, state which stages count toward the mean delay `n/k`. Specify which damaged or delayed states remain visible in the observation.
4. Compare under the same residual model and sampling schedule. Plot response against time and concentration with time arrows. Report the predicted difference where the candidate curves separate, with units and sampling uncertainty. Test a held-out exposure if available.

## What if the effect has already happened?

Suppose the drug acts at once and the instrument keeps counting damaged tissue. Move 3 units from viable to damaged. The viable reading falls by 3. The sum stays put until something clears. A late fall in the sum could send me looking for a slow drug.

When a lag matters, fit a plausible rival that puts it somewhere else. Try changing the response law with the assay fixed. If what stays visible is uncertain, also change the observation equation with the biology fixed. Keep the data, error assumptions and fitting opportunity comparable. Check the rivals through recovery or on a schedule left out of both fits. Give the forecast and decision under each credible explanation. A rival that fails that check deserves less weight even if it changes the answer.

## Spend the next sample on the two explanations still tied

Suppose the lag could lie in distribution or in response turnover. If the relevant tissue is accessible, measure plasma, active exposure at the target and response together on the rise and through recovery, with time-matched controls. Compare the treated and control traces at every visit.

A late tissue peak followed closely by the response favors a distribution delay. If tissue tracks plasma while the response still lags, look downstream. Both delays can coexist. Check whether the tissue assay measures what acts at the target. If it cannot, say which explanations remain tied after the timing test.

## What to hand back

Give a row per mechanism with the changed equation, the prediction that could rule it out, the observed result and the remaining ambiguity. Name one additional measurement, when to take it and what the alternatives predict there. If the data cannot distinguish them, carry both forward.

## Where this breaks

Feedback, changing baselines, active metabolites and nonlinear PK can all move peaks. A loop or a single sampled maximum cannot assign a biological mechanism. If the exposure or peak times are unknown, say which comparison has to wait.

## Trials

[Peak timing and a reversed vertical axis](validation/check.py), using an analytic effect compartment with exponential input. No clinical fit was tested. A second example follows the visible pool after damage.
