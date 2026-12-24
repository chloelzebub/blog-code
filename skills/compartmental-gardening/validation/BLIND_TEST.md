# Wording test of SKILL.md (2026-12-24)

Two assistants, working separately, were each given only SKILL.md (as it stood before this test; that version is
not kept in the repository) and one fine model, and told not to open other files or ask questions.

**Model.** The amoxicillin minimal PBPK model (Cao and Jusko 2012) hidden in a finer one at spread 1.5, seed 1
(`planted_mpbpk_cao2012.py`): plasma and seven tissues, renamed A to G in shuffled order. 1000 mg i.v. bolus,
plasma sampled at 5 to 360 min. Request: a smaller model that predicts plasma at the sampling times; no residual error.

**Result.**

| Limit | Script | Assistant 1 | Assistant 2 |
|---|---|---|---|
| 3% pointwise | 4: plasma+C, {A,D,F}, {E,G}, {B}; 1.58% | same, 1.58% | same, 1.58% |
| 10% pointwise | 3: plasma+C, {A,D,F}, {B,E,G}; 4.79% | same, 4.79% | same, 4.79% |
| 0.09 integrated | same as 10% | same | same |

Both made the same edits in the same order as the script, handed back a ladder with both error measures, and chose
the same lumping formulas without being given them. Both added an exhaustive search over all 4,140 groupings: 4 and 3
compartments are the true minima at 3% and 10%. Both found a 2-compartment model the step-by-step search cannot
reach that passes the integrated limit (0.0775 from the first sample, 0.1064 from time zero) while 24.2% off at one sample.

**Unclear points both raised, fixed in SKILL.md.** No formulas for mass and prune; integrated error without a time
window, without "absolute", and without saying continuous or sampled; how to choose edits on an integrated limit; the
integrated row against "the pointwise limit is the one a garden must pass"; step-by-step search not optimal; whether a
group can be edited again; "early samples drive the result" when late ones did; lumped parameters missing from the
hand-back; rate matrix in amounts.

**Raised and settled with Chloe the same day.** Score only samples above the quantification limit, and name the
smallest sample when no limit is given; unmeasured tissues with only plasma sampled are constrained as a group and
unsupported one by one; two solvers must agree at least 100 times more closely than the limit; "residual error" means
the proportional (CV) part; do not ask for the question when the request states it.

**Limits of this test.** One model, linear, every tissue in parallel, one output. Both assistants are the same model
family as the one that wrote the skill, so shared habits can hide unclear wording. The assistants' reports were read by
me; their code was not re-run.
