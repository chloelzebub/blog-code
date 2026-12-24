# Validation of the compartmental-gardening skill

Status on 2026-12-24: six models run, two dropped. Every number below was printed by a script in this folder.
The papers reached me as automatic summaries of their full text, not the text itself, so table values and
equation numbers quoted here should be checked against the papers before reuse.

| # | Model | Kind | Published number reproduced | Outcome |
|---|---|---|---|---|
| 1 | Lidocaine PBPK, Pilari and Huisinga 2010 | published pair | six lumped parameters | 2 compartments reached under the authors' criterion; nothing under 1% pointwise |
| 2 | TMDD, Peletier and Gabrielsson 2012 | published pair | Kd, R*, terminal slope | published reduction holds only while the target is saturated |
| 3 | Lidocaine minimal model, planted | planted | (same as 1) | recovered 6 of 6 where the planted model is valid, with the scaled liver rule |
| 4 | Minimal PBPK, Cao and Jusko 2012 | planted | Vss 15.4 L and 11.6 L | recovered at spreads 1 and 1.5; regrouped by time constant beyond |
| 5 | Antibody minimal PBPK, Cao, Balthasar and Jusko 2013 | planted | a ratio stated in the text | recovered at 3%; at 10% tight and leaky tissue merge |
| 6 | Tumor growth graft, Simeoni et al. 2004 | planted | none (paper not opened) | PK collapses to 1 compartment on tumor weight; stage count not recoverable |
| - | 20-drug lumping, Ryu et al. 2022 | dropped | - | parameters are in a supplement I could not read |
| - | Coagulation 62 to 5, Gulati et al. 2014 | dropped | - | parameters in earlier papers, reduced equations published as images |

Checks: on models 1, 4 and 5, clearance times AUC equals dose (mass balance) and two solvers agree to 1e-9 or better;
model 3 reuses model 1's code. Model 6 was run with one solver and checked only against the tumor model's known
properties, so it has no mass-balance or second-solver check. Trial 1's script was saved from the recorded cells and
compiles; it was not re-run from the file.

## 1. Lidocaine whole-body PBPK (Pilari and Huisinga 2010)

Script: `lidocaine_pilari2010.py`. Results: `lidocaine_result.json`.
Source: J Pharmacokinet Pharmacodyn 37:365-405, doi 10.1007/s10928-010-9165-1, Tables 1 and 4.
Human, 13 compartments, 400 mg infused over 60 min, judged on venous plasma over 8 h.

**Reproduced first.** The authors' minimal lumped parameters come out as published: Vcen 14.330 (14.33),
Vp 44.180 (44.18), Q 1.908 (1.91), Kcen 2.068 (2.07), Kp 2.242 (2.24), CL 1.095 (1.10). This needed one
inference: the tabulated flow fractions sum to 0.92 and must be renormalized to 1 to match their Q.

**The authors' own reductions, scored two ways.**

| Model | Authors' integrated residual (their limit 0.09) | Worst error at a sampled time |
|---|---|---|
| Their 4-compartment model | 0.082 | 22.9% |
| Their minimal 2-compartment model | 0.098 | 32.9% |

My residual for their 2-compartment model is just over their limit; the paper does not state the time span used,
and I used 8 h.

**The skill applied mechanically** (one edit per step, the edit with the smallest error, stop when none passes).

| Criterion | Garden reached | Residual | Worst pointwise |
|---|---|---|---|
| 1% at every sampled time from 5 min (the skill's default) | no reduction passes; massing vein, artery and lung alone is 5.7% off at 5 min | 0.012 | 5.7% |
| 3% at sampled times from 15 min | 6 compartments | 0.022 | 2.5% |
| 10% at sampled times from 15 min | 3: central, {adipose, bone, muscle, skin}, liver | 0.058 | 9.7% |
| Authors' residual below 0.09, liver storage scaled by (1 - E) | 2: central, {adipose, bone, muscle, skin} | 0.074 | 29.2% |
| Authors' residual below 0.09, full liver storage | 3: liver could not be merged | 0.058 | 22.2% |

**Recovery.** Under the authors' own criterion the skill reaches a 2-compartment model, as they do. Their
peripheral group is {adipose, bone, muscle}; the skill's also takes skin. The skill's route to 4 compartments
differs from theirs.

**What this teaches.**
- The error measure decides everything. A 1% pointwise default allows no reduction of a whole-body model
  sampled from 5 min; an integrated 9% allows two compartments that are 30% off at single times.
- The authors scale a merged liver's storage by (1 - hepatic extraction) (their Eq. 24). With that rule the
  liver merges; with full storage it does not. Trial 1 pointed the same way.

## 2. Target-mediated drug disposition (Peletier and Gabrielsson 2012)

Script: `tmdd_peletier2012.py`. Results: `tmdd_result.json`.
Source: J Pharmacokinet Pharmacodyn 39:429-451, doi 10.1007/s10928-012-9260-6, Table 3 and Eq. 42.
The paper's data are simulated, so this is a published reduction with known parameters, not a model validated on real data.

**Reproduced first.** Kd 0.0110 mg/L (paper 0.011), R* 36.7 mg/L (paper 36.7), terminal slope of ligand
0.00300 per h (paper: about 0.003).

**Time scales.** Binding 0.92 h; target turnover 112 h; complex loss 250 h; ligand elimination 667 h. The complex
is slow. The skill's rule (prune what is fast) therefore says not to prune it.

**Edits tested on free ligand, eight starting concentrations from 0.3 to 900 mg/L.**
- Pruning the complex (quasi-steady state) failed at every dose: 99% to 300% off. In the terminal phase it is
  wrong by a factor of 4, because there the complex is the slow variable.
- The paper's Michaelis-Menten model (Vmax = kin, KM = Kd) held only where the target is saturated: within 2.8%
  up to 1344 h at 900 mg/L, 4.2% off at the first hour at 300 mg/L, 13.6% at 100 mg/L, 53% at 30 mg/L.

**Recovery.** The paper says the Michaelis-Menten model is a good approximation over a specified time interval.
The skill's simulation check finds that interval and rejects the reduction outside it.

**What this teaches.** For a nonlinear model, list every time scale before choosing what to prune, and report the
dose and time window in which a reduction holds.

## 3. Planted: the lidocaine minimal model

Script: `planted_lidocaine_minimal.py`. Results: `planted_results.csv`.
The 2-compartment model of section 1 is hidden in a finer one: the peripheral compartment becomes three tissues
with time constants spread by a factor s, and the central one gets two fast side tissues and a separate liver.
Three seeds per spread; samples from 15 min.

The planted model against the fine model: 3.7% (s = 1), 5.6% (1.5), 32% (3), 145% (10) at the worst sample. It is
a valid answer only at s = 1 and 1.5.

| Limit | Full liver storage (old rule) | Storage scaled by (1 - E) (new rule) |
|---|---|---|
| 10% pointwise | recovered 0 of 6, stops at 3 compartments | recovered 6 of 6 |
| 0.09 integrated | 6 of 6 | 6 of 6 |
| 3% pointwise | 0 of 6 (correct: the planted model is itself 3.7 to 5.6% off) | 0 of 6 |

At s = 10 a peripheral part with a 5.2 min time constant (group: 52 min) merged into the central compartment in
all three seeds, 6.7 to 7.9% off, inside the limit. With samples from 15 min that is the right garden.

## 4. Planted: minimal PBPK, Cao and Jusko 2012

Script: `planted_mpbpk_cao2012.py`. Results: `planted_cao2012_results.csv`.
Source: J Pharmacokinet Pharmacodyn 39:711-723, doi 10.1007/s10928-012-9280-2, Table 1. Amoxicillin, Model II
(plasma and two tissues), 70 kg man, i.v. bolus. Time constants 64 and 9.0 min.

**Reproduced first.** Vss = Vp + sum(Kp Vt): 15.41 L (published 15.4); cefazolin 11.62 L (published 11.6). This
confirms Vp = 5.2 L and V2 = 18.2 - Vp - V1, which the page did not state outright.

Each tissue split in three, one fast side compartment (0.5 min), three seeds, samples from 5 min (my choice of times).
The planted model against the fine model: 1.4% (s = 1), 5.5% (1.5), 33% (3), 72% (10).

| Limit | s = 1 | s = 1.5 | s = 3 | s = 10 |
|---|---|---|---|---|
| 3% pointwise | recovered 3 of 3 | 4 compartments, no crossing | 5, parts with 21 and 27 min merged across tissues | 4, regrouped by time constant |
| 10% pointwise | 3 of 3 | 3 of 3 | 3 to 5, regrouped | 4, regrouped |
| 0.09 integrated | 3 of 3 | 3 of 3 | 3, regrouped, 19% at worst sample | 3, regrouped, 105% at worst sample |

**What this teaches.** Groups form by time constant, not by tissue label. The integrated measure passed a model
that is 105% off at one sample.

## 5. Planted: antibody minimal PBPK, Cao, Balthasar and Jusko 2013

Script: `planted_mab_cao2013.py`. Results: `planted_cao2013_results.csv`.
Source: J Pharmacokinet Pharmacodyn 40:597-607, doi 10.1007/s10928-013-9332-2, Table 2, Model A, adecatumumab in man.
Plasma, tight tissue, leaky tissue and lymph, linked by convection. Time constants 254, 67 and 43 h.

**Reproduced first, weakly.** The only derived statement available to me was that clearance is five to ten-fold
below the transcapillary escape rate; for the two mouse antibodies I get 9.7 and 10.0. No curve value was checked.
Lymph volume is "equal to blood volume" in the paper with no number; I used 5.2 L from the 2012 paper.

Tight and leaky tissue each split in three, one fast side compartment (0.3 h), samples from 1 h to 8 weeks.
The planted model against the fine model: 0.3% (s = 1), 1.9% (1.5), 10% (3), 50% (10).

| Limit | s = 1 | s = 1.5 | s = 3 | s = 10 |
|---|---|---|---|---|
| 3% pointwise | recovered 3 of 3 | 2 of 3 | 5 compartments, regrouped | 6 to 7 |
| 10% pointwise | 3 compartments: tight and leaky merged (7.2%) | same (8.5%) | 4 to 5, regrouped | 4 |
| 0.09 integrated | 3 compartments: tight and leaky merged | same | same (19%) | 4 (20%) |

**What this teaches.** A garden can go past the published model. At 10% on plasma the tight and leaky tissues
are one compartment; the distinction needs the 3% limit or tissue data.

## 6. Planted: tumor growth graft, Simeoni et al. 2004

Script: `planted_tgi_simeoni2004.py`. Results: `planted_simeoni2004_results.csv`.
Source: Cancer Res 64:1094-1101, doi 10.1158/0008-5472.CAN-03-2524. I could not open the paper. The tumor parameters
(paclitaxel, experiment 1 of its Table 2) come from the nlmixr2lib model library, and a PAGE 2008 poster from the
same group gives the same k1 and k2. **The PK model, dose, schedule and starting tumor weight are assumed**, so this
tests the skill on the published structure and does not reproduce the paper's curves.

**Checks on the model's known properties.** Without drug the late growth rate is 0.8140 g/day (lambda1 = 0.814).
At a constant concentration 10% below lambda0/k2 = 434 ng/mL the tumor grows (day 40 over day 30: 1.31); 10% above,
it shrinks (0.76).

**PK gardened under three judges** (8-compartment fine PK, three doses of 30 mg/kg, 3% limit).

| Judged on | Compartments kept | Plasma error | Tumor-weight error | Tumor error at 60 mg/kg |
|---|---|---|---|---|
| plasma | 5 to 6 | 0.0 to 2.9% | 0.00% | 0.00 to 0.01% |
| tumor weight | 1 to 2 | 80 to 181% | 0.9 to 2.8% | 2.1 to 4.9% |
| both | 5 to 6 | 0.0 to 2.9% | 0.00% | 0.00 to 0.01% |

The planted 3-compartment PK was 26 to 50% off on plasma (first sample 14 min after a dose) and 0.5 to 1.5% off on tumor weight.

**The damage chain** (3 stages, judged on tumor weight).

| Edit | 10 mg/kg | 30 mg/kg | 60 mg/kg |
|---|---|---|---|
| 3 stages to 2 | 1.2% | 3.4% | 7.8% |
| 3 stages to 1 | 3.2% | 9.3% | 27.4% |
| prune the chain | 14.8% | 42.9% | 74.4% |

**Planted chain.** Each stage split in two; the garden merges neighbors. At 3% it stops at 5, 4 or 3 stages
(spread 1, 3, 10); at 10% always at 2. Three equal stages are themselves 5.2% off a chain of six equal stages, so
there is no exact-split case for compartments in series.

**What this teaches.** The output decides how far a model collapses. A stage count is set by the limit and the dose.

## 7. Dropped

- **Ryu et al. 2022** (doi 10.3389/fphar.2022.964049). Tissue volumes, flows and drug parameters are in supplementary
  tables I could not read. The lumping scheme is fixed in advance (central, non-eliminating tissues, four organs kept)
  and accepted within 2-fold on AUC, CL and volumes, a far looser criterion than any used here.
- **Gulati et al. 2014** (doi 10.1038/psp.2013.67). The 62-state model's parameters are in earlier papers and the
  5-state model's equations and estimates are images. Their criterion was fibrinogen within 20% at all time points.
  The skill is untested on reaction networks.

## What the skill does not yet have behind it

- An assistant given only SKILL.md. Every run here was a script applying the procedure.
- Real data. All curves are simulated from published or assumed parameters.
- A model where the target feeds back on the body, and any reaction network.
- Trial 1's script is saved as `trial1_illustrative_model.py` (the three cells as run).
