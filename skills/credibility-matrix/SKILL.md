---
name: credibility-matrix
description: Use when planning or reviewing model evidence for a decision (internal ranking, study design, or regulatory submission). Frames the decision and assembles a risk-based evidence table with measured or outstanding checks.
---

# Model credibility matrix

Source: **Modeling notes** by Chloe George, [M14](https://chloelzebub.github.io/notes/m14-credibility.html),
aligned with ASME V&V 40-2018, U.S. FDA (2023), Kuemmel et al. (2020), Musuamba et al. (2021),
and ICH M15. License: MIT.

## What this file is

A working aid, not a product. It turns abstract credibility jargon into a concrete, decision-scoped plan
that a project lead, regulator, or newcomer can read in two minutes—and connects directly to your technical
skills (`numerical-checks`, `identifiability-audit`, `error-and-shrinkage-check`, `mcmc-diagnostics`).

## Plain-English primer

- **Context of Use (CoU):** one crisp sentence naming the *exact decision* this model informs (e.g.,
  *"rank three candidate molecules for a preclinical study"* vs. *"replace a Phase 3 dose-finding arm"*).
- **Verification:** *Did we solve the equations right?* (units, mass balance, solver step/tolerance, bugs.)
- **Validation:** *Did we solve the right equations?* (comparison against real data *not* used to fit.)
- **Model Risk:** combines two questions:
  1. **Consequence:** how bad is it if the model is wrong? (Low / Medium / High)
  2. **Influence:** how much does the decision rely on this model alone? (Low / Medium / High)

## Step-by-step workflow

**1. State the Question of Interest & Context of Use (before choosing checks)**
- Write one sentence each: *Question of Interest*, *Context of Use*, *Data used for fitting*, and *Data held
  out for validation*. Never label a model "validated in general"—credibility belongs strictly to one CoU.

**2. Explain how the two ratings combine**

This is the M14 teaching example. Document the reasons for both ratings, how they combine and where
the decision team would depart from this table. See [ICH M15 sections 2.1.3–2.1.5](https://www.ema.europa.eu/en/documents/scientific-guideline/ich-m15-guideline-general-principles-model-informed-drug-development-step-5_en.pdf#page=8).

| Consequence \ Influence | Low influence | Medium influence | High influence |
|---|---|---|---|
| **High consequence** | Medium risk | High risk | High risk |
| **Medium consequence** | Low risk | Medium risk | High risk |
| **Low consequence** | Low risk | Low risk | Medium risk |

**3. Match rigor to Model Risk (do not over- or under-engineer)**
- **Low risk** (internal ranking, early exploration): start with the [numerical-checks quick tier](../numerical-checks/SKILL.md), document assumptions clearly, and run a basic sensitivity check.
- **Medium risk** (trial design, dose prioritization): run full `numerical-checks`, `identifiability-audit`,
  `error-and-shrinkage-check` or `mcmc-diagnostics`, plus out-of-sample checks against held-out doses/arms.
- **High risk** (pivotal dose selection, replacing clinical data, safety decisions): all of the above, plus
  independent code verification, multi-structure uncertainty (`mechanistic-multiverse-analysis`), formal
  uncertainty quantification (`M10`), full validation against external clinical data, and peer/regulatory review.

**4. Separate evidence from the plan**

Before a baseline check state the intended untreated trajectory. Require flatness only for an
equilibrium start without other drivers. Test a progressing disease against its expected course.
For step size compare two solutions at common times with the tolerance set before looking.
- **PASS** requires a completed check, a criterion and recorded evidence.
- **NOT ASSESSED** covers missing results or proposed checks. An unresolved essential check prevents a positive recommendation.
- **NOT APPLICABLE** requires a reason tied to this model and question.
- **STOP** blocks reporting *every number the failure can touch* (examples: unit mismatch, mass leak, coarse
  solver step moving the answer, negative state hidden by a clip, broken baseline at zero drug).
- **FLAG** allows reporting with the caveat stated first (examples: parameter on a bound, high shrinkage,
  missing parameter citation).
- Never silence a STOP by adding a floor, loosening a tolerance, or dropping inconvenient data points.

## What to hand back

1. A 3-line **Decision & Risk header** (`CoU`, `Consequence × Influence → Risk tier`, `required rigor`).
2. The unified **Credibility evidence table** (`Factor · Check · Criterion · Observed result · Evidence source · Status`).
3. A **plain-English go/no-go sentence** explaining whether the package is ready for *this specific decision*
   and which gaps remain and which matters most.

## Where this breaks

- It organizes evidence; it cannot judge whether a clinical consequence is "medium" or "high"—that belongs
  to the clinical/regulatory team, not the modeler alone.
- Regulatory expectations evolve (check the latest ICH M15 adopted text and FDA/EMA guidance for any real
  submission). This skill is an educational working checklist, not regulatory advice.

## Trials

- **Planted verification harness (`validation/validate_credibility.py`, 2026-12-26):**
  - Verifies the 3×3 risk tier classifier on all nine cells.
  - Verifies automated STOP gates catch five planted failures (`coarse_dt`, `mass_leak`,
    `placebo_drift`, `negative_flow`, `negative_state`) while passing the clean reference model.
- Not yet tested on a real regulatory submission briefing package.
