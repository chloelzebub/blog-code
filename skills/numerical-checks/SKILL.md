---
name: numerical-checks
description: Use before reporting any number from a simulated or fitted mechanistic model (ODE, compartmental, PK/PD, QSP), and after any change to model code. A short set of checks that separate a result from a numerical artifact, with what to report when one fails.
---

# Numerical checks for mechanistic models

Source: the checks used across "Math at the bench" (Chloe George), posts 01 to 03, and their code,
https://github.com/chloelzebub/blog-code. License: MIT. Each check here caught, or would have caught, a real
error in that work (see "Where these came from").

## What this file is

A working aid, not a product. It is a checklist with reasons, drafted on 2026-12-24 and tested twice on one
small model (see "Trials"). It does not replace the modeler's judgment about whether the model is right; it
only asks whether the numbers are the model's or the computer's. Passing every check does not make a model correct.

## How precise is precise enough

Decide the smallest difference you will interpret (a tolerance between two models, a change in a prediction,
a fit cutoff). Numerical error must be at least 100 times smaller than that. State both numbers.
If the modeler has not said, ask. If nobody can answer, use 1% of each reported value, and any cutoff the code
itself applies (a chi-square threshold), and say that this default was used. Numerical error then has to be
below 0.01% of each nonzero value. At zero, set an absolute error budget in the output’s
units from the smallest meaningful change. If that change is unknown, report the absolute discrepancy
and leave the precision judgment open. (For example, a reported volume of 1930 gives a difference of 19.3 and an allowed
error of 0.19. A chi-square cutoff of 4 is itself the difference being interpreted, so numerical error in
chi-square must stay below 0.04.) Flag any number printed to more digits than its numerical error supports; that is a
flag about the printout, not a stop.

A pass is evidence only for what the check can see. Several solvers can agree on a wrong answer when all of
them miss the same input, and doubling the dose can double a wrong exposure exactly. Read each pass with that
in mind, and do not let one kind of check stand in for another.

## The checks

Two tiers. The quick set, marked (Q), runs after every change to the model or its code. (Units, conservation,
positivity, and reproduce-first.) The full set runs
before anything is reported. Run them in this order; the early ones are cheap and catch the most.

**1. Before running**
- (Q) Units agree across volumes, flows, rates, doses and time. Write the unit beside every parameter.
- Sizes are plausible for the species and scale the model states. A value that is consistent in units but
  implausible is a question for the modeler, not an error you can prove.
- Every parameter has a source or is marked as assumed. Parameters live in one place, not inside equations.

**2. The model by itself**
- (Q) Conservation. With elimination switched off, the total amount stays constant. With it on, amount in the
  system plus amount eliminated equals the dose.
- (Q) Positivity. No state that must be positive goes negative, at the reported solution and across the bounds
  a fit may search. Values below the solver's absolute tolerance are roundoff, not a failure. A floor or a clip
  that hides a negative value is a bug, not a fix; find why it went negative.
- For states that are not conserved (a growing tumor), check the bookkeeping instead: the rate of change of the
  total equals the sum of the terms that create and remove it.
- A closed-form case for every law (exponential, logistic, Gompertz, first-order loss), compared at several times.
- A limiting case that removes one mechanism (no drug, one compartment, equal time constants) and gives a
  known answer.
- Linearity where the model says it holds (double the dose, double the concentration) and its absence where
  the model says it does not.
- For a linear model with clearance from one place, exposure: AUC equals dose over clearance.
- Baseline drift. For a system assumed to start at steady state, set drug to zero and simulate over the full
  horizon; every state should stay flat within the precision set above.

**3. The solver**
- A second solution that handles the inputs independently (an exact matrix solution, or a solver restarted at
  every dose) agrees on the fine model and on anything compared with it. A second solver run on the same
  equations in the same way is not enough.
- Tightening the tolerance by 10, or halving the step of a fixed-step method, changes the answer by less than
  the precision set above.
- Inputs that change faster than the system (a bolus, a short infusion, a dosing event): restart the solver at
  every discontinuity, and evaluate the input exactly or integrate it exactly over each step. Never sample a
  fast input on a slow grid.
- Check that dose amounts map cleanly to compartment units (amount vs. concentration, dividing by volume only
  once).
- The grid you report on is not the grid the solver steps on. A peak between two output times is still there;
  compute exposure from the solution, not from the output samples.
- When time scales differ by more than about a thousand, use a solver made for stiff systems and say so.

**4. After any change to code**
- (Q) Reproduce first. The changed code, at the old settings, gives the old outputs to solver tolerance, compared
  by a script and not by eye. Change behavior only after that, as a separate step.
- Vectorized or batched code gives the same answer as one case at a time.

**5. A fit**
- Simulate noise-free data from known parameters and recover them within solver/optimizer tolerance first
  (catches code and optimizer bugs). With noisy data, fix and record the random seed and check that the true
  parameters fall inside a plausible interval rather than expecting exact equality.
- Several starting points. Report how many distinct minima were found and how far apart they are.
- Flag every parameter on a search bound.
- The objective matches the stated error model (a chi-square is -2 times the log-likelihood up to a constant;
  an unweighted sum of squares is not).
- Look at residuals against time and against prediction for a pattern.
- An interval or a profile: the cutoff is applied to a true chi-square, the scan is fine enough that each end is
  found to the precision set above (or is root-found), and neither end sits on the edge of the scan.
- Do not print more digits of a fitted value than the starts, or the solver, agree on.

**6. A comparison between models**
- Same solver, same tolerances, same handling of inputs for every model compared, so numerical error does not
  differ between them.
- The difference being reported is at least 100 times the numerical error of either model.

**7. A model in space (a diffusion equation, a chain of shells)**
- Grid. Double the number of shells or mesh points; the answer changes by less than the precision set above.
- A reduced form (a few modes in place of the full grid) is accurate only after enough time has passed. Its
  error is largest at early times and where the solution is steepest. Choose how many modes to keep from the
  earliest time you will use, before fitting, and compare against the full grid at that time.
- Every change in the boundary (a dose, a bath switch) restarts that early-time error.
- A truncated form can predict a negative concentration early. That is the positivity check failing, and it
  means more modes, not a clip.
- Too coarse a reduction still lets a fit converge, to biased parameters. Refit with more modes or a finer
  grid; the fitted values should not move.

**8. What goes in a report**
- Every number was printed by a script that can be run again. Figures are drawn from saved results, one
  script per figure; rendering a document computes nothing.
- Record the random seed (for any simulation or multi-start fit) and software/solver versions so the run can be
  reproduced.

## What to hand back

A short table, every time, including the checks that did not apply. Keep running after a failure so the table
is complete.

| Check | Ran? | Result (number) | Passed | Stop or flag |
|---|---|---|---|---|

Then one line per failure saying whether it is a cause or a consequence of another failure (a parameter on a
bound that disappears once a unit is fixed is a consequence).

If the model may not be edited, a check may be run on a copy of its equations. Say so, and keep the two sets of
numbers apart.

## When a check fails

It depends on the check.
- **Stop.** The numbers are not the model's: units; conservation; positivity at the reported solution; a
  closed-form, limiting or exposure case; the second solution or the tolerance check; a fast input handled on
  a slow grid; grid or mode refinement; reproduce-first; simulate-and-recover; an objective that does not match
  its stated error model (this stops the statistic and anything built on it, such as an interval).
- **Flag.** Report the result with the failure stated first and what it puts in doubt: a parameter on a bound,
  several minima, a pattern in the residuals, an interval read off a coarse scan, positivity lost somewhere in
  the search bounds but not at the reported solution, parameters with no source, implausible sizes.
- **A flag becomes a stop** when it moves a reported number. Refit with the bound relaxed, or redo the scan
  finely; if a reported number changes by more than the precision set above, stop that number.

What a stop covers: every number the failure can reach. A number may still be reported only if it is shown to
be independent of the failure, by structure (exposure does not depend on the tumor fit) or by rerunning on a
corrected copy and getting the same value. Numbers from a corrected copy are evidence of how large the problem
is. They are not results; the fix goes into the model and the full set is run again.

Say which check, the number, and what it puts in doubt. Say how large the effect is as well: a stop can be
small (a loose tolerance that moves only the last printed digit), and the modeler should be able to tell that
from a stop that changes a conclusion. Do not loosen a tolerance, add a floor, or drop a time point to make a
check pass.

## Where these came from

- Post 02, first draft: tumor exposure was computed on a sampling grid coarser than the time to peak. Models
  looked different when they were not. (Checks 3 and 6.)
- Post 03: a drug input that changes in minutes drove a tumor that changes in days; sampling it at the solver's
  stages lost part of every peak, by a different amount in each configuration. (Check 3.)
- Post 01: with early samples, a fit through one mode converged to a rate of 106 against a true value of 4.
  One mode also predicted a negative concentration at the center at an early time. (Checks 2 and 7.)
- Gardening validation, 2026-12-24: flow fractions in a published table summed to 0.92, found only because
  a published number was reproduced first. (Checks 1 and 2.)

## Where this breaks

- Check 7 comes from one problem (diffusion into a sphere, post 01). Other geometries, moving boundaries and
  reaction fronts are not covered.
- Stochastic simulations, delay equations and agent-based models need their own checks.
- A model can pass all of these and still be the wrong model.

## Repeating the planted cases

[Replay the nine cases](validation/fixtures/replay.py) with a new output directory as the argument.
The replay uses `np.trapezoid` on NumPy 2. It keeps the deliberately coarse integration grid.
On replay the exposure case ran to completion and reported 3.9118 mg·day/L against 12.4993
for the clean case. Keep the original trial score. This rerun checks the fixture, not a new assistant.

## Trials

- Planted-bug test, 2026-12-24 (validation/PLANTED_BUG_TEST.md, in the validation folder beside this file):
  nine assistants, each given only this file and one copy of a small PK/PD script; eight copies had one planted
  bug and one was clean. All eight bugs were found and located. The clean copy drew no stop-level finding and
  four flags, three of them real weaknesses in the test script. One model, bugs chosen by the author of the
  checks, three of them loud enough to see without a checklist. The failure rules above were rewritten from
  what the nine found unclear.
- Comparison test, 2026-12-24 (validation/COMPARISON_TEST.md, same folder): five quiet cases (one clean), each given to one
  assistant with this file and one without. Both arms found all four bugs and neither reported a bug in the clean
  copy. This file did not raise the catch rate. What differed: the arm with the file gave the same severity for
  the same kind of failure, flagged unsourced and implausible parameter sizes (4 of 5 against 0 of 5), and ran
  simulate-and-recover; it also called a loose tolerance a stop where the effect was under 0.5%. One assistant
  per cell, all from the model family that wrote this file; a weaker model was not tried. The default precision
  was changed afterwards from the last printed digit to 1% of each value; that change has not been tested.
