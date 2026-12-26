---
name: sensitivity-design
description: Use to design or audit a sensitivity analysis when deciding which inputs drive a particular prediction. Covers local derivatives, one-at-a-time changes, Morris screening and Sobol indices.
---

# Which parameter matters for this prediction?

From *Modeling notes* by Chloe George, [M11](https://chloelzebub.github.io/notes/m11-sensitivity.html), [M12](https://chloelzebub.github.io/notes/m12-identifiability.html). MIT.

“Which parameter matters most?” leaves out half the question. The same offset that cancels out of a drop can matter a great deal for the nadir.

## State the comparison

Write the observable, summary, time window, dose, units and size of change that matters. Record the nominal vector, plausible ranges, distributions and constraints. If a quantity is derived, perturb its independent inputs and recompute it. Keep the same output and simulator settings across methods.

- **Near one fit.** Use a centered difference. For positive inputs try equal steps on the log scale. Halve the step and compare with solver error. Keep the sign and physical units. Near zero output report an absolute change instead of dividing by it.
- **A finite change.** Perturb one input up and down at a time and give both departures from baseline. This can miss interactions. Check that each perturbed point remains feasible.
- **Many candidates.** For Morris screening, use several randomized trajectories on the stated scale. Report mean absolute elementary effect and its spread. Large spread can come from curvature, interactions or both.
- **Variance across a specified population.** For independent inputs with finite nonzero output variance, use matched A and B designs. Replace column j of A with B's column j. With C the hybrid, estimate `S₁ = mean(fB × (fC − fA))/V` and `S_T = mean((fA − fC)²)/(2V)`. Keep row pairings when resampling. Check stability over larger designs or independent randomized replicates. Report raw estimates, including impossible orderings from sampling error. If inputs depend on each other, swapping columns can invent patients. Use meaningful independent drivers, a conditional design or a dependence-aware method and explain what its effects refer to.

## What to hand back

Give the ranked effects with the design, ranges, sampling uncertainty and cost. Include solver failures and a zero-effect control if available. Repeat for a second scientifically relevant output or condition and state which conclusion changed. If a deterministic output is independent of a swapped column, the paired outputs must agree row by row. Check row pairing, code, rounding and simulator randomness before attributing a failed control to sampling error. If ranks are unresolved, say so. A ranking alone cannot establish identifiability or justify fixing a parameter.

## Where this breaks

A peak can move between grid points. Thresholds and events can make a derivative meaningless. Refine the output grid or report a finite change. With constant output a variance fraction is undefined.

## Trials

[An additive, an interacting and an unused input](validation/check.py). The exact finite example checks the hybrid convention. It does not estimate sampling error.
