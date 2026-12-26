# Did revising the five skills improve the answers?

This comparison tested the first revisions. [A later trial](../sensitivity/Report.md) tested a second revision of the sensitivity file.

**The two sets of skills tied.** Each earned 153.5 of 160 points. The same assistant family working without the files earned 145.5. All three conditions got all 20 main decisions right. The difference was in how much of the supporting work appeared in the reply.

[Read the replies blind](Compare.html) · Start with case 01 to see the clearest improvement, then case 09 to see why the scores are close. You can switch between runs before revealing the assignments.

| Skill | No skill | Original | Revised | Change from original |
|---|---:|---:|---:|---:|
| Model formulation | 30 | 31 | 32 | +1 |
| PD mechanism selection | 28 | 30.5 | 31 | +0.5 |
| Virtual cohort design | 31 | 32 | 32 | 0 |
| Sensitivity design | 26.5 | 28 | 26.5 | −1.5 |
| Uncertainty propagation | 30 | 32 | 32 | 0 |
| **Total** | **145.5/160** | **153.5/160** | **153.5/160** | **0** |
| **Percentage of checklist points** | **90.94%** | **95.94%** | **95.94%** | **0 pp** |

Each skill had two questions, each run twice with up to eight points per response. The revisions gained five percentage points over no instructions. They scored higher than the originals on two questions, matched them on seven and scored lower on one. The original and revised versions each received full credit from both readers on 15 of 20 responses. All responses stayed under the word limit.

| Check | No skill | Original | Revised |
|---|---:|---:|---:|
| Forward order, out of 80 | 72.5 | 78 | 76.5 |
| Reverse order, out of 80 | 73 | 75.5 | 77 |
| Reader 1, out of 160 | 143 | 153 | 152 |
| Reader 2, out of 160 | 148 | 154 | 155 |
| Mean words per reply | 122.8 | 130.7 | 126.8 |

The order and reader comparisons each reverse which set of files comes out ahead. The readers agreed on 471 of 480 binary marks. I kept both scores wherever they disagreed. The files grew by roughly a quarter in word count, but the replies with the revision averaged about four words fewer than with the originals.

## What I would keep

**01 and 06 · Event timing.** Keep the event checklist. Every session correctly questioned the test value at minute 11. Both revised replies also gave the two immediate post-event readings, 7 and 6 mg/L. One original reply and neither unaided reply gave both explicitly. That is a useful pair of test values for the coder. All six replies handled a pump running dry and restarting on refill. The independently calculated receiver mass at hour four is 1.05108 mg.

**02 and 07 · Locating a delay.** The revised replies preserved the sampling caveat and both earned full credit on the satellite experiment. All three conditions picked unbound exposure over total homogenate, so this trial does not show that the revision caused that choice. The more revealing counterexample was case 07. Once the two model equations were rewritten in the same variables, no input waveform could separate them. All six replies recognized that equivalence. Four omitted an explicit reminder that a delay below the assay's time resolution could remain.

**03 and 08 · Independent evidence.** Keep the rule about when a validation set has been used. Both versions scored full marks. The unopened 400 records in case 03 had contributed to a histogram used for selecting weights. They could not validate that selection independently. In case 08 the frozen version retained its pass, including the smaller stratum right at 17/20. Tuning the intervals afterward changed the status of the revision only.

**04 and 09 · Sensitivity.** Keep the orientation example, but make verification the next priority. Every reply accepted the valid code in case 04 and provided a correct numerical example. Both graders withheld two points per answer for omitting general identities for the reversed estimators. The question asked for a numerical test. Excluding those two rubric items would remove four possible points per condition and leave the differences unchanged.

Case 09 accounts for the entire 1.5-point drop. Both revised replies caught that (29 − 24)/5 must equal 1 on the archived rows and that 0.04 required investigation. Both fixed the formulas. Reader 1 wanted explicit verification of how each hybrid was built and, in one reply, when more runs might be needed. Reader 2 accepted both replies. I would retain the checks and try replacing the last general warning with this short instruction in a future test.

> Rebuild one hybrid row from the two source rows and check every column. Reuse verified runs to fix the estimates. If the order still changes across resamples, leave it unresolved or collect more runs.

**05 and 10 · Missing forecasts.** Keep the worked rank example. Both aided versions scored full marks. In case 05 every completion put the 95th percentile between 12.1 and 13.8, so the project hold was robust for the supplied draws. In case 10 the 90th percentile stayed at 14 even with arbitrarily high missing exposure. It was the lower endpoint that could block release. Both unaided answers in case 05 explicitly distinguished the finite draw set from the underlying posterior. One grader wanted a proposed precision check too. This is another place where the checklist may understate a sound answer.

## What this trial supports

The strongest case for the revisions is the extra test a reader can run at a discontinuity. The new files produced more complete replies than the unaided sessions on six questions and tied on four. There is no consistent gain over the originals. A useful next test would measure whether a modeler can repair a broken implementation and pass unseen tests. The scores here measure what the assistant said.

## What changed before the test

The [original files](https://github.com/chloelzebub/blog-code/tree/14ca12a274240d072275d94f6eba43956aa4e4cd/skills) matched the copies used in the first trial byte for byte. The links here open the exact instructions shown to the assistants.

| Original | Revision | What the new section asks |
|---|---|---|
| [Formulation](slate/1.md.txt) | [At the instant something changes](amber/1.md.txt) | Split integration at events, define left and right readings and give a numerical test. |
| [PD](slate/2.md.txt) | [Spend the next sample on the two explanations still tied](amber/2.md.txt) | Contrast distribution with downstream delay using active exposure and a timed measurement. |
| [Cohort](slate/3.md.txt) | [What is still held out?](amber/3.md.txt) | Record when outside data changed the forecast, preserve the original result and identify the next independent test. |
| [Sensitivity](slate/4.md.txt) | [Which columns stayed together?](amber/4.md.txt) | Trace the hybrid matrix and use a known unused input to diagnose a swapped estimator. |
| [Uncertainty](slate/5.md.txt) | [Could the failed solves move the endpoint?](amber/5.md.txt) | Bound a quantile using the ranks or probability mass of unresolved predictions. |

## How to read the comparison

Each of the ten questions was answered twice under each condition. Six fresh assistant sessions each handled a batch of ten, one per condition in each order. Each aided session saw all five files of its assigned version with an explicit question-to-file mapping. No session was given the original trial answers, the answer key, executable checks or the other conditions. Sessions used reasoning alone. This tests how well supplied instructions work when routed correctly. It does not test skill discovery.

The same assistant family generated and graded the responses. Two fresh graders independently scored the shuffled replies without seeing the assignments or skill files. Wording could reveal the condition. The answering assistants knew what materials they received. Each review earned up to eight points, one for the main decision and seven for the reasoning, calculations and checks. The two readers' grades were averaged. No response was discarded. The cases and scoring guide were written with knowledge of the files, so the trial favors the intended tasks. It is possible to give a useful answer that misses a checklist item.

There are two distinct questions per skill. Reversing their order gives another run on the same questions. Neither a small score increase nor a perfect decision count demonstrates improved human learning or performance in another model. The earlier trial used different questions and a different scale. Its scores are separate.

## Inspect or repeat the scoring

[Plan](plan.md) · [Questions](cases.md) · [Scoring guide](key.md) · [Anonymous packet](packet.txt) · [All answers, marks and reasons](scores.csv)

In the score file, read the eight digits in each grade from left to right against the scoring guide. The first digit is the decision. The response IDs match those in the viewer. The saved assignment maps every shuffled answer back to its source. Use `python3 score.py` in this directory to regenerate the scores from the assignments and both TSV files. Run `python3 arithmetic.py` for the numerical spot checks. File hashes in `frozen.txt` cover both versions, both question orders, the plan and the rubric. Only the instruction text went into the test. The snapshots are plain text so you can read exactly what each assistant received. Validation links in those snapshots are relative to the original skill directories.
