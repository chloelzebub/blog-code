---
name: compartmental-gardening
description: Use when someone wants a smaller compartmental model (PBPK, PK/PD, QSP) extracted from a fine one for a specific question or data set. Edit the wiring diagram one step at a time, keep the fine model, and check each edit against it.
---

# Compartmental gardening

Source: "How small can a body model be?" (Chloe George, Math at the bench, post 02) and its code,
https://github.com/chloelzebub/blog-code/tree/main/posts/02-compartmental-gardening. License: MIT. The edits themselves are
established (lumping, quasi-steady-state reduction, the well-stirred liver). The six verbs are a way to
keep track of which edit was made and what it has to preserve.

## What this file is

A working aid, not a product. It was forged from one blog post and a handful of test models (see "Trials"), and
it will meet cases it has not seen. It proposes gardens and shows the evidence for each; the modeler decides which
to use and whether the fine model was right to begin with. When a case falls outside what was tested, say so.

## What gardening is for

A model should be as complex as the question needs. Gardening extracts, from a fine model, the smaller
model that the question and the data in hand can support: fewer things left uncertain, more of what
remains identifiable. The fine model is kept. Each question is answered on its own garden, and what
that garden learns goes back to the fine model (see "Sending results back").

## Two errors, kept apart

1. Reduced model against fine model: gardening error. This skill owns it.
2. Fine model against data: model error. Gardening cannot fix it. If the fine model misses the data,
   say so and stop; the cause is a law, a missing mechanism or a parameter, which is a job for shape,
   graft or a multiverse analysis, not for a better reduction.

## Before any edit

0. Check units first. Volumes, flows, clearances and Kp must be consistent (the same volume and time units,
   and Kp referenced to the same fluid as the flows) before any time constant (V * Kp / Q) is computed or any
   compartments are summed.
1. If the request already names the question and the output, restate them and go on. Otherwise ask once what
   question the model is for and which output answers it.
2. If there is no answer, let the data in hand decide. Sort every compartment:
   - measured: concentrations or amounts were observed in it
   - constrained: nothing observed in it, but observed data pin it down (plasma, mass balance). With only plasma
     sampled, unmeasured tissues are constrained as a group and unsupported one by one.
   - unsupported: no data bear on it
   Measured compartments must stay readable. Unsupported compartments are the first candidates to prune
   or mass, and anything read from them is flagged as the most uncertain. Say this default was used.
3. Separate outputs from states. The question and the data decide what the model must be able to
   output. Time scales decide what needs its own equation. A fast, measured compartment can sometimes be
   pruned as a state and still reported as an output (its concentration follows the blood), but test it
   every time: a fast tissue lags behind falling blood, and the lag can exceed the tolerance. In trial 1
   a brain with a time constant of about 1 min was 3.1% off as a readout and had to stay a state.
4. Write what reads each compartment downstream (the graft or the observation): linear, saturating, or threshold-like.
   Garden once per output and report each. The output decides how far the model collapses: in a planted
   tumor-growth test, an 8-compartment PK model judged on tumor weight went to 1 compartment (tumor within
   3%, plasma 180% off), and judged on plasma it kept 5 or 6. A garden made for one output is not valid for another.
5. Fix the error measures and limits before looking at results, and state them. Always compute both:
   - pointwise: the largest absolute relative error over every output at every time the question or the data use
   - integrated: the area of the absolute difference between reduced and fine curves, over the area under the
     fine curve, both taken on the continuous curves from the first to the last sampling time. State the window;
     one model scored 0.078 from the first sample and 0.106 from time zero, either side of the 0.09 that
     Pilari and Huisinga 2010 accept.
   They disagree. On a whole-body model sampled from 5 min, 1% pointwise allowed no reduction at all, while
   0.09 integrated passed a 2-compartment model that was 30% off at single times, and in a planted test it
   passed a model 105% off at one sample. The pointwise limit is the one a garden must pass.
   Default limit: one fifth of the data's proportional residual error (CV) where one is reported, otherwise 3%.
   Use |reduced − fine| / |fine| for the pointwise score. Keep signed errors to show direction.
   At a zero reference report the absolute error in the output’s units against a prespecified absolute
   tolerance. If no tolerance is available, leave that comparison unassessed. Never divide by a floor.
   If the fine curve has zero area, report the absolute integrated error and flag the ratio as undefined. Score only the times the data or the question use, and say which
   samples drive the result; they can be the late ones, where concentrations are small. Score only samples above
   the assay's quantification limit. If none is given, retain every sample, separate exact zeros as above and name the smallest one, so the
   modeler can see whether it decided the result.

## The six verbs (these apply to any compartmental model, linear or not)

| Verb | Edit | What must be preserved |
|---|---|---|
| Arrange | choose which compartments are in the model | every output the question or the data need |
| Prune | cut a compartment's arrows, keep its storage in a neighbor | the storage; the compartment as a readable output if it was measured |
| Mass | merge compartments into one | summed volume, storage and flow |
| Divide | split a compartment (rim and core) | total volume and total exposure |
| Shape | change the law on an arrow | stated as an assumption; the time course will change |
| Graft | attach a module the model drives | which compartment's concentration drives it |

## Procedure

1. Use time constants to propose edits and simulation to decide them. Time constants say what to try first;
   they do not prove an edit safe (in one test the best merges were adipose with skin and bone with muscle,
   which their time constants would not have suggested).
2. At each step, try every allowed single edit, score each against the fine model, and take the one with the
   smallest pointwise error. Stop when no edit passes the limit. The allowed edits are:
   - prune one compartment into the compartment it exchanges with
   - mass two compartments that exchange with the same compartment
   - merge a feeder into what it feeds: a compartment whose outflow enters another organ before returning to
     blood (gut and spleen into liver, a tissue into lymph). This arises only when the model has compartments
     in series; with every tissue in parallel it does not.
3. Always compare with the fine model, never with the previous step, so errors cannot accumulate unseen.
4. Repeat for a ladder of pointwise limits: the default limit and at least one looser one (for example 3% and
   10%). Choose each edit by smallest pointwise error, whatever the limit. Report the integrated error for every
   row. A row at an integrated limit (0.09) is optional, for comparison with published lumping, and is never the
   recommended row.
   A merged group is a compartment like any other: it can be massed again or pruned.
   The step-by-step search is not guaranteed to find the smallest model. With about ten compartments or fewer,
   also score every grouping and say whether it agrees.
   The automated search covers Arrange, Prune, and Mass only. Divide, Shape, and Graft change model
   assumptions; never run them automatically during a reduction. Ask the modeler first or run them as separate
   side-by-side branches.
5. A published grouping is not a fixed answer. Which group a tissue belongs to depends on the sampling
   window: in a planted test, a tissue with a 5 min time constant, assigned to a peripheral group whose
   time constant was 52 min, merged into the central group when samples started at 15 min, and the result
   passed its limit. Report the grouping found and the window it was found on.
6. Groups form by time constant, not by label. When planted tissues were split unevenly, parts of different
   tissues with similar time constants (21 and 27 min) merged with each other before merging with their own
   tissue. That is the correct garden for the data; say so instead of forcing the anatomical grouping.
7. A garden can go past a published model. At a 10% limit a published antibody model's tight and leaky
   tissues merged into one (7 to 8% off on plasma); at 3% they stayed apart. Report this as "plasma at this
   limit does not support the distinction", not as an error in the published model.

## What to hand back: the ladder

Do not hand back one reduced model. Hand back a table with one row per limit: compartments, which tissues are
grouped, pointwise error, integrated error, and the time and dose window it was scored on. The modeler picks
the row their question can live with, and returns to the fine model when the question changes.

For each row also give the lumped parameter values, so the row can be run, and the time of the worst error.
If two limits give the same model, list both rows and say so. Use this table:

| Limit (ptw) | States | Grouping | Pointwise err (worst t) | Integrated err (window) | Lumped params | Window / dose |
|---|---|---|---|---|---|---|

## Formulas for the edits (linear, flow-limited tissues)

Storage of a tissue is V * Kp. Time constant is V * Kp / Q, for a group too.
- Mass tissues that exchange with the same compartment: V = sum of V, Q = sum of Q, Kp = sum(V * Kp) / sum(V).
- Prune a tissue into the compartment it exchanges with: add its V * Kp to that compartment's volume and drop
  its flow. Clearance from that compartment is unchanged. (A clearing organ is different; see "Where this breaks".)
- Merge a feeder into the organ it feeds: V = sum of V, storage = sum of V * Kp, and the flow stays the
  receiving organ's total flow (the feeder's flow was already part of it).
- In a model where every tissue exchanges with plasma only, any two tissues may be massed; "same place in the
  flow" matters when tissues sit in series or behind another organ.
- Mass balance is checked on the rate matrix written in amounts.

## How to know an edit was safe (this depends on the model)

**Linear model (flows and partitioning, first-order clearance): exact checks exist.**
- Time constant tau = V * Kp / Q. Use it to decide what to try first, not what to allow. Tissues whose tau
  is a fifth of the earliest sample or less are the likeliest prunes (in trial 1 those passed; tau close to
  the earliest sample failed by 16%), and tissues with similar tau that exchange with the same compartment
  are the likeliest merges. Every edit is still tried, and the simulation decides.
- Exposure is never enough to pass an edit. An edit can leave AUC unchanged and still move an early
  concentration by a third. Judge on every output at every time the question or the data use.
- Merging a clearing organ into blood: convert the clearance, CL_blood = Q_h * CL_int / (Q_h + CL_int).
- With linear, first-order clearance from one organ only (no extrahepatic or target sink, IV dose or
  bioavailability F = 1, and Kp referenced to the same fluid as the clearance: blood with CL_blood, plasma with
  CL_plasma), AUC_tissue = Kp_tissue * Dose / CL_blood holds for every non-clearing tissue, whatever the other
  compartments are. Use it as an exact check after every edit.

**Nonlinear model (saturable clearance, binding, target-mediated disposition): no exact check.**
- Time scales depend on concentration. Judge "fast" over the whole dose range of interest, not at one dose.
- Compare reduced and fine models by simulation at the lowest and highest doses of interest, and state that range.
- A garden that is safe at one dose can fail at another. Treat dose range like the question: when it
  changes, go back to the fine model.
- List every time scale first (binding, turnover, elimination of each species) and prune only what is fast
  against all of them. In a published TMDD model the complex was the slow variable; pruning it was wrong by a
  factor of 4 in the terminal phase, and the Michaelis-Menten form held only while the target was saturated.
- Report the dose and time window in which a reduction holds, not a single pass or fail.
- Compartments in series (a transit or delay chain) behave differently from tissues in parallel. Massing
  stages is never exact, even for equal stages, so there is no exact-split check. The number of stages a
  garden keeps follows the limit and the dose, not the mechanism: on a published tumor growth model, 3 stages
  to 2 cost 1.2% at a low dose and 7.8% at a high one, and a planted 3-stage chain came back as 5, 4, 3 or 2
  stages depending on the limit. Do not read a stage count as biology, and do not prune a delay chain
  (15 to 74% off).
- Not tested in the post; tested on one published TMDD model and one published tumor growth model. Say so
  when you use this part.

## What the post found (observations, not laws)

- A linear effect read only the exposure, and three compartments matched fifteen. A saturating effect
  read the shape of the curve near EC50 and needed more. As a working guess, the more nonlinear the
  thing that reads a compartment, the more detail that compartment needs. Check it; do not assume it.
- A choice about the target tissue itself (perfusion- or permeability-limited, rim and core) moved the
  answer more than removing twelve body compartments. When that happens, do not pick one: finish the
  reduction under each choice and report them side by side.
- Massing slow tissues with very different time constants (a lipophilic drug in adipose) was harmless
  for a linear effect and not for a saturating one.

## Sending results back to the fine model

A parameter fitted on a garden is usually a combination of fine-model parameters (a massed compartment's
Kp constrains a volume-weighted sum, not each tissue). Record, for every garden, what each fitted
quantity constrains in the fine model. Do not write a lumped value back as if it were a single tissue's.

## Checks before you report

The numerical-checks skill in this repository (../numerical-checks/SKILL.md) is the fuller statement of the
numerical items here; use it when it is available.

- Mass balance holds (columns of the rate matrix sum to zero outside clearing compartments, for a linear model).
- Two solvers agree, on the fine model and on each row, at least 100 times more closely than the limit.
  Report the difference.
- The driving concentration is evaluated exactly, or with an adaptive solver restarted at each dose. A
  fixed sampling grid coarser than the time to peak loses exposure and makes models look different when
  they are not. This happened in the first draft of the post.
- For each step: verb, compartments left, change in the output, inside tolerance or not.
- Which defaults were used (data-in-hand sorting, tolerance) and, for a nonlinear model, the dose range.

## Where this breaks

- When a clearing organ is merged into blood, scale its storage by (1 - E), where E is its extraction ratio
  (Pilari and Huisinga 2010, Eq. 24). With full storage the lidocaine liver could not be merged under the
  authors' criterion; with scaled storage it could.
- A clearing organ is the hardest thing to merge. In trial 1 (saturable liver clearance), putting the
  liver into blood missed by 38 to 46% at both doses, even with the liver at quasi-steady state. Scaling
  its storage by the liver's outflow-to-blood concentration ratio helped at late times and still failed.
  Expect to keep the clearing organ, and never carry a low-dose clearance over to a high dose.
- "Unsupported by data" does not mean "safe to remove". In trial 1 an unmeasured gut could not be merged.
- Targets that feed back on the body model (a growing tumor that changes its own volume or flow).
- The post tested a linear body with a nonlinear graft. The nonlinear rules here have been run on three
  models only (trial 1, one TMDD model, one tumor growth model).
- Not tested on large reaction networks. A 62-state coagulation model with a published 5-state reduction
  (Gulati et al. 2014) was on the test list and could not be coded: its parameters are spread over earlier
  papers and its reduced equations are published as images. The verbs were written for flows between
  compartments, and nothing here shows they transfer to reaction networks.
- Planted tests can only show the procedure is consistent with itself. The fine models were built with the
  same code that gardens them.
- Parameters in the post are illustrative round numbers. Do not reuse them as physiology.

## One reduction, two answers

In the [planted tumor example](validation/planted_tgi_simeoni2004.py) the eight-compartment PK model
could lose seven compartments if I judged it by tumor weight alone. The largest error in tumor weight
was under 3%. The plasma error reached 180%. If plasma matters too, keep it on the scorecard from the start.

## Trials

- Trial 1 (2026-12-24): a 10-compartment illustrative model with saturable liver clearance, plasma and
  brain data at two doses, tolerance 2.6%. Result: 7 compartments with samples from 2 min, 5 with samples
  from 15 min. One model, made-up parameters, synthetic data.
- Validation, 2026-12-24 (validation/REPORT.md; every script is in validation/, a folder beside this file
  in the same repository):
  - published pairs: lidocaine PBPK (Pilari and Huisinga 2010) and a TMDD model (Peletier and Gabrielsson 2012)
  - planted tests: the lidocaine minimal model, a minimal PBPK model (Cao and Jusko 2012), an antibody minimal
    PBPK model (Cao, Balthasar and Jusko 2013), and a tumor growth model grafted onto a PK model (Simeoni et al. 2004)
  - dropped, not reproducible from what could be read: a 20-drug lumping set (Ryu et al. 2022) and a coagulation
    model (Gulati et al. 2014)
  The mechanical procedure was run by a script.
- Wording test, 2026-12-24 (validation/BLIND_TEST.md): two assistants given only this file and one 8-compartment
  linear model reached the script's models at 3% and 10% with the same errors. They listed 22 unclear points
  each; the ones that could change an answer were fixed here. One model, linear, plasma only: the nonlinear and
  graft sections have had no wording test.
