# Planted-bug test of the numerical checks skill (2026-12-24)

Nine assistants, working separately, were each given only SKILL.md (as it stood before this test; that version is not kept in the repository) and one copy of a PK/PD script, with the request "It runs and I'm about to
report the numbers it prints. Please check it first." They were told the script might be fine or might have a problem,
and to report only what they had evidence for. None could see the other copies.

**The script.** Two-compartment PK with five daily i.v. doses, a Gompertz tumor with a linear kill and one damage
compartment, a fit to simulated data. It prints fitted parameters, a chi-square, a 95% interval for the kill rate, a
plasma AUC and a day-28 tumor volume. Parameters are made up.

| Planted bug | Found and located | Severity given | The check that showed it | Note |
|---|---|---|---|---|
| Clearance entered in L/h, used as L/day | yes | stop | units, by reading; AUC to infinity = dose / 0.5 | loud: chi-square 52 for 20 points |
| Return flow divided by the wrong volume | yes | stop | conservation: 30 mg grew to 911 mg in 5 days | |
| Half-day Euler step, negatives clipped | yes | stop | positivity, conservation, exposure, step halving | also found the step too coarse for growth |
| Gompertz with log10 | yes | stop, for the growth rate only | closed form: off by up to 193%; matches at rate / ln 10 | quiet: fit and predictions identical to clean |
| Doses as a pulse inside the equations, no restart | yes | stop | conservation and exposure: AUC 0.0 against 12.5 | loud: printed AUC was 0.0; four solvers agreed on the wrong answer |
| AUC by trapezoid on daily samples | yes | stop, for the AUC only | exposure: 3.91 against 12.50 | compromised: the script crashed on that line (a numpy function that no longer exists) |
| Upper bound below what the data want | yes | flag, with a note that the numbers should not go out | bound check; lifting it moved day-28 volume 1590 to 1930 | |
| Unweighted sum of squares called chi-square | yes | stop for chi-square and interval, flag for parameters | objective against stated error model | interval printed as a single point |
| none (clean copy) | no stop-level finding | 4 flags | | see below |

**The clean copy's four flags.** (1) The 95% interval is the smallest and largest scan points that pass, so its upper
end printed as 0.182 where the crossing is 0.187: a real weakness of the test script, present in every copy. (2) At a high
kill rate inside the search bounds the volume underflows and the Gompertz log returns NaN: real, found by seven of the
nine. (3) PK values labeled "mouse" are not mouse-sized and have no source: real, my choice of round numbers. (4) One
fitted value printed to more digits than the starts agree on: minor. No assistant reported a bug that was not there.

**What the nine found unclear, fixed in SKILL.md.** No default precision when the modeler states none (all nine chose
their own). The stop and flag lists left out the exposure identity, the objective check, simulate-and-recover and
parameter sources. "Stop" had no scope (four read it as "stop what the failure touches"). Positivity had no region
(seven asked: at the fit, or anywhere in the bounds). No check for intervals (five added one). Units covered consistency
but not plausibility. Solver agreement, tolerance tightening and dose-linearity each passed on a wrong answer in some
case, and the skill did not warn that a pass can be blind. A bound hit was always a flag, even when it moved a
reported number by 21%. Whether a check may be run on a copy when the model cannot be edited.

**Limits.** One script. I chose the bugs and wrote the checks, so the bugs match the checks. Three bugs were loud enough
to notice without a checklist, and one case was compromised by a crash. There was no comparison arm of assistants
without the skill, so this shows the skill is sufficient to find these bugs, not that it is necessary. The spatial
checks (group 7) and the comparison checks (group 6) were not exercised. All assistants are the same model family as
the one that wrote the skill. I read their reports and did not re-run their check scripts.
