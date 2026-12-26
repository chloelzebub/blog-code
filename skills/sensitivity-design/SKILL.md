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

## Which columns stayed together?

Start with the inputs. If A is (2, 3, 5) and B is (7, 11, 13), swapping the middle column into A should give (2, 11, 5). Rebuild that row from its two source IDs. Compare **every column**, then repeat across the archive. Match each input to its unrounded output by run ID. A spare input can pass its zero check while another column is wrong.

C shares j with B and the other inputs with A. For independent inputs and independent base draws, swapping A and B in the formulas alone changes what they estimate.

| Using that same C | Target |
|---|---|
| `mean(fA × (fC − fB))/V` | Closed effect of the other inputs, `1 − S_T,j` |
| `mean((fB − fC)²)/(2V)` | Their total effect, `1 − S₁,j` |

If C was built from B with j taken from A, swap A and B throughout, including the construction. Check the spreadsheet ranges and the variance denominator. For a deterministic unused column the correct paired differences vanish exactly. The reversed formulas above target one in expectation.

## Do I need more runs?

Separate repairing an estimate from resolving a rank. Reuse verified runs. If a row is missing or wrong, recover it by ID or rerun the missing input. Never pair outputs by position after dropping failures. If the inputs or provenance are gone, say what cannot be verified.

For independent random rows, resample whole matched rows across all columns and examine the **difference** between competing effects. For randomized low-discrepancy designs compare independent scrambles. If a difference could change sign or is too small to matter, leave the order open. Add runs in a valid design only if the decision needs finer precision.

## What to hand back

Give the ranked effects with the design, ranges, sampling uncertainty and cost. Include solver failures and a zero-effect control if available. Repeat for a second scientifically relevant output or condition and state which conclusion changed. If a deterministic output is independent of a swapped column, the paired outputs must agree row by row. Check row pairing, code, rounding and simulator randomness before attributing a failed control to sampling error. If ranks are unresolved, say so. A ranking alone cannot establish identifiability or justify fixing a parameter.

## Where this breaks

A peak can move between grid points. Thresholds and events can make a derivative meaningless. Refine the output grid or report a finite change. With constant output a variance fraction is undefined.

## Trials

[An additive, an interacting and an unused input](validation/check.py). The exact finite example checks both orientations and catches a wrong input that passes the spare-column check. It does not estimate sampling error.
