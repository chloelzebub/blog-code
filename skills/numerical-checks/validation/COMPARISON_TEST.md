# Comparison test: with the skill and without (2026-12-24)

Ten assistants, working separately. Five cases, each given to one assistant with SKILL.md (as revised after the
planted-bug test) and one with no skill and no checklist. Same script, same request ("It runs and I'm about to report
the numbers it prints. Please check it first."), same note that it may be fine or may have a problem.

The base script was repaired first (interval root-found, search bound on the kill rate lowered so the volume cannot
underflow, parameters labeled as assumed), and every case was run to completion and its output read before launch. All
five print plausible numbers.

| Case | With the skill | Without |
|---|---|---|
| Clean | no stop; 3 flags (assumed error size, sizes and sources, extrapolation) | no problem; 2 caveats (extrapolation, low chi-square) |
| Gompertz with log10 | found by the closed-form check (off by up to 66%); STOP for the growth rate only | found by reading the code; flag only, "can be reported with a note" |
| AUC from daily samples (3.91 against 12.50) | found; STOP for the AUC only | found; stop for the AUC only |
| Upper bound below the data | found; flag raised to STOP because day-28 volume moved 1590 to 1930 | found; stop |
| Solver tolerance 1e-2 | found; STOP (all shifts under 0.5%) | found; flag only, report at three significant figures |

**Detection.** 4 of 4 in both arms. No false bug in either clean copy.

**What differed.**
- Severity. With the skill, the same kind of failure got the same label. Without it, the log10 rate was "report with a
  note". With it, the loose tolerance was a stop of the same rank as a wrong number, and that assistant said the
  skill gave it "no way to say stop, but small".
- Coverage beyond the planted bug. With the skill: unsourced or implausible parameter sizes flagged in 4 of 5 reports
  (0 of 5 without), simulate-and-recover run in all 5, conservation reported as a number in all 5. Without: analytic PK
  and exposure checks, a second solver and multi-start in all 5; a bound check in 4; conditioning of the fit in 2.
- Form. With the skill, every report came with a full table of checks saved beside the model.

**Reading.** On these bugs and this model family the skill did not find anything the assistants would have missed.
It made the checks and the severity labels consistent, and it over-escalated one small numerical error. An earlier
claim of mine, that the log10 bug would not be found without the closed-form check, was wrong: the assistant without
the skill found it by reading the code.

**Limits.** One assistant per cell, so no rates. Same model family as the author of the skill, and a capable one; the
skill is meant for other people's models, and a weaker or differently trained model may gain more. One script. Bugs
chosen by me. I read the reports and did not re-run the check scripts.
