---
name: model-formulation-audit
description: Use when translating a biological diagram or verbal model into compartmental ODEs, or checking an existing flux ledger, units, observation equations and baseline before fitting.
---

# From a drawing to the equations

From *Modeling notes* by Chloe George, [M1](https://chloelzebub.github.io/notes/m1-wiring-bench.html), [M2](https://chloelzebub.github.io/notes/m2-flux-forms.html), [M3](https://chloelzebub.github.io/notes/m3-steady-states.html). MIT.

I can lose half a dose on paper by drawing one arrow twice, once in amount and once in concentration. Follow the material through the drawing before running the model.

## Trace one molecule

1. Name the question, the measured quantity and its units. Record which states are amounts, concentrations, counts or fractions. Say whether a flow represents solute clearance or bulk fluid transfer. List volumes, their units and whether they change. Distinguish “unobserved” from “absent.”
2. Make a ledger with one row per flux. Give the source, destination, rate law, units, and any influences on that rate. Include the outside. A dashed arrow changes a rate. Ask what actually moves before subtracting anything from the state at its tail.
3. Write the rate once. For a transfer of amount, enter the same rate with opposite signs. For stoichiometric reactions give the coefficients and conserved moiety. Write `dA/dt = S v`, then the observation equation. For `C=A/V` use `dC/dt=(dA/dt − C dV/dt)/V`. For a bolus record the jump. An infusion needs a rate and start and stop times.
4. Sum the amount equations, or use the conserved weights. The sum should leave exactly the declared inputs and losses. At each zero boundary, check that the vector field points inward or along it. If removal could empty a pool, specify what happens at depletion.
5. Substitute the initial state with the intervention off. If it was at equilibrium, each derivative must vanish. Otherwise compare with the intended untreated trajectory. For `dR/dt = k_in − k_out R` at equilibrium, one baseline fixes the ratio. It leaves the time scale free.

## What made it into the tube?

I can move 4 mg out of the free pool and still recover all 10 mg in the assay. Write one sample all the way from the states to the number in the file. Which forms does the assay recover? What volume did the sample come from? Does the reading cover an instant or an interval? Put the error on the scale where it was measured.

Try two states with the same total and a different split. In 2 L, moving from (10, 0) to (6, 4) mg of free and bound material takes a free reading from 5 to 3 mg/L. A total reading stays at 5. If both readings are plausible, show what each predicts before using a falling trace to estimate a loss rate.

## At the instant something changes

Give the coder an event list. End the integration step at each jump or rate switch, apply simultaneous actions in the specified order, then restart. If the order matters and the protocol is silent, show both readings. Stop a pump at depletion before a numerical step can take the amount below zero.

Give one number the coder can check. In a fixed 2 L tank containing 6 mg, an instantaneous 4 mg addition takes the concentration from 3 to 5 mg/L. A lagged monitor stays at its previous reading at that instant. Label the sample before or after the jump.

## What to hand back

Return the ledger, equations, observation map and a short balance sheet with units, boundary behavior and the untreated check. Show the first term that fails and the smallest repair. Keep alternative explanations separate when the drawing leaves a choice open. State which checks were algebraic, simulated or still pending.

## Where this breaks

An effect compartment can carry a concentration signal with negligible mass. A response in arbitrary units need not balance drug mass. Ask how the compartments are coupled if the drawing alone cannot settle this. A closed balance cannot tell whether a rate law fits.

## Trials

[Two unequal volumes and a turnover baseline](validation/check.py). The example deliberately omits one volume conversion. These are arithmetic checks on the examples. The same transfer gives two assay readings.
