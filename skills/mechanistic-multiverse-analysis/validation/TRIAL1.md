# Trial 1 of the mechanistic-multiverse-analysis skill (2026-12-24)

The original run used `trial1_tgi_multiverse.py`. I kept its results in `trial1_results.csv`.
See [the replay](#repeating-the-three-noise-draws) for what changed on a second run.

**Model.** The tumor growth inhibition structure of Simeoni et al. 2004 (doi 10.1158/0008-5472.CAN-03-2524), which I could
not open; tumor parameters as carried by the nlmixr2lib library. The PK model, doses, schedule and the saturating kill
parameters are assumed. Data are simulated: a control arm to day 30 and a treated arm (30 mg/kg every 4 days, three
doses) to day 40, every 2 days, 10% log-normal noise, 37 points.

**Switchboard, 24 configurations.** Growth law (exp-linear, logistic, Gompertz); kill law (linear, saturating); damage
stages (1, 3); PK detail (1 or 3 compartments, fixed). Planted truth: exp-linear, saturating, 3 stages, 3-compartment PK.
The modeler's default differs from it in kill law and PK.

**Search.** Three starts per configuration, then two parameters profiled at four points each. 204 to 216 members per
noise draw. Cutoff ladder 2, 4, 10 on the chi-square difference. Shared band 1.25.

**Results over three noise draws.**

| | Draw 1 | Draw 2 | Draw 3 |
|---|---|---|---|
| Best-fitting configuration | exp-linear, saturating, 3, 1-cpt PK | the true one | logistic, saturating, 1, 3-cpt PK |
| True configuration above the best | 0.43 | 0.31 | 0.80 |
| Configurations in set at 2 / 4 / 10 | 5 / 8 / 8 | 4 / 6 / 8 | 12 / 16 / 16 |
| Q1 day-40 weight, dose in the data | shared (x1.01 to 1.02) | shared (x1.00 to 1.03) | shared (x1.24) |
| Q2 double dose | split on kill (x1.37 to 1.46) | split on kill (x1.34 to 1.46) | split on kill (x1.29 to 1.42) |
| Q3 daily schedule | split on kill (x1.40 to 1.47) | split on kill (x1.28 to 1.32) | split on kill (x1.27 to 1.42) |
| Q4 day 60, no drug | shared (x1.02 to 1.12) | shared (x1.01 to 1.12) | split on growth (x2.70 to 2.94) |
| Best fit alone, worst prediction | 10% off | 2% off | 61% low on Q4 |

- The true configuration was in the set at every cutoff in every draw.
- 15 shared verdicts; the true value was within the 1.25 band of the set in all 15, and inside the set's own range in 3.
- Every split contained the true value inside its range, and named kill law or growth law, which are the assumptions
  that differ in kind for those questions.
- No verdict changed along the cutoff ladder. Q4 changed with the noise draw.
- PK detail never mattered, in line with the gardening test on the same structure.

**Screening (fit 6, cross what moved), judged on best fits.** Draws 1 and 2: growth, kill and stages moved; 12
configurations crossed; same verdicts as the full run. Draw 3: only growth moved; 3 configurations crossed; Q2 and Q3
were called shared where the full run split them on the kill law.

**Limits.** One model. Simulated data from a configuration that is on the board. Profiles are coarse, so the sets are
narrower than a thorough search would give. The solver was restarted at each dose and the drug concentration was
evaluated exactly; no second solver was run. Part 1 of the skill was not tested: I wrote the board myself.


## Repeating the three noise draws

From the repository root run
`python skills/mechanistic-multiverse-analysis/validation/reproduce.py > replay.csv`.
The driver calls the original functions with seeds 1, 2 and 3. For one draw put the seed after
the script name. Each draw gives 12 rows for the full board and 12 after screening. Compare
`seed`, `loop`, `cutoff` and `question` first.

On replay with Python 3.15.2, NumPy 2.5.5 and SciPy 1.18.1, the verdict and named split agreed
in all 72 rows. The numbers did not reproduce exactly. The member count differed in 52 rows,
the configuration count in 8 and the planted-truth band check in 2. For seed 1, full board, cutoff 2,
Q1 had 13 members on replay and 15 originally.

Both changes in the band check came from doubling the dose (Q2, seed 3, cutoff 10).
The planted value was 15.689. Divide it by 1.25 and you get 12.551. The lowest prediction
was 12.278 in both original runs. On replay it was 12.557 on the full board and 12.573
after screening. Both crossed that boundary. The full board still split on kill and screening
still missed the split. I haven't pinned down why the fits changed.
