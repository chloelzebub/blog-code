# Did the five skill files help?

**The main decisions were correct with and without the files.** The clearest difference came when a colleague asked for a second opinion on a figure. The PD file prompted both assistants who used it to check whether exposure really scaled with dose. They explained why two doses can share a response minimum without identifying the mechanism. Both unaided replies proposed measuring tissue exposure directly, an idea worth keeping.

[Try the blind comparison](Compare.html) · Start with case 17, then switch runs. Read both answers before revealing the files and scores.

| Test | Without instructions | With instructions | Main decisions correct in each condition |
|---|---:|---:|---:|
| 15 focused questions, twice | 149/150 | 150/150 | 30 of 30 |
| 5 open reviews, twice | 90/100 | 96.5/100 | 10 of 10 |

The first test left almost no room for improvement. The second tested what an assistant volunteered when the request gave fewer hints. These scores measure coverage of a checklist. They do not establish that a person learned more, worked faster or made a better decision.

## Open reviews

One review per skill, twice. Ten points per reply. The two blind readers agreed on 199 of 200 marks. They differed over whether one reply adequately addressed timing uncertainty. The table averages their grades.

| Skill and viewer case | Without, out of 20 | With, out of 20 | Change |
|---|---:|---:|---:|
| Model formulation · 16 | 19 | 20 | +1 |
| PD mechanism selection · 17 | 11 | 16.5 | +5.5 |
| Virtual cohort design · 18 | 20 | 20 | 0 |
| Sensitivity design · 19 | 20 | 20 | 0 |
| Uncertainty propagation · 20 | 20 | 20 | 0 |

With the files, the first run gained 3 points out of 50 and the reverse run gained 3.5. Mean length went from 144 to 146 words. Remove the PD question and the comparison is 79/80 versus 80/80. I would prioritize the PD edit and keep the other four short.

**What the scores miss.** In case 17 the low-dose drops from vehicle at 1, 3 and 8 hours were 14, 26 and 6 percentage points. At the higher dose they were 28, 52 and 12. All four replies missed the last pair in their discussion. The aided replies checked conditions for the timing argument. The unaided replies offered a potentially more discriminating experiment. The scoring guide gives points for the former and no extra credit for tissue sampling. In case 20 the readers accepted numerical checks on solver or peak stability for the last item even when posterior precision was implicit. The perfect scores obscure a difference in the checks recommended.

## Where I’d revise each file

**PD mechanism selection · Keep the timing test and improve the last question.** In both open reviews the unaided reply proposed measuring target-tissue exposure. Both aided replies used the proportional-input argument, but neither directly proposed tissue measurements. In one, the next study distinguished a direct effect from delay, leaving the two delayed explanations unresolved. The rubric rewards the timing argument more than the value of that measurement. I’d keep both strengths.

> Which two explanations are still tied? If the decision turns on distribution versus turnover, sample plasma, tissue exposure if accessible, and response together on the rise and through recovery. Does the lag sit between plasma and tissue, or between tissue and response? If tissue is unavailable, say which alternatives the timing test leaves open.

**Uncertainty propagation · Put failed simulations on the same scale as the interval.** Both aided answers explicitly checked quantile precision. One unaided reply made a valuable comparison that neither aided reply included. Losing 3% of the draws matters when each tail has only 5%. That comparison tells the reader why the failures deserve attention.

> Compare the failure fraction with the probability in each tail. Bound the endpoint ranks by putting unresolved draws first below, then above all successful values. Report what conclusions survive both orderings.

For the central 90% interval in this case, letting all missing values fall on either side puts the lower endpoint between roughly the 2.1st and 5.2nd percentiles of successful solves. The upper lies between their 94.8th and 97.9th percentiles. This is a sensitivity bound on ranks, not a replacement for recovering the failed draws. It assumes equally weighted draws.

**Virtual cohort design · Give the reader a reason to protect the validation set.** Both groups found the same effective size of 300 and the 35% weight share held by 40 people. The useful safeguard in both unaided replies was what happens after opening the registry.

> Before opening the second center, save the forecast and acceptance criteria. If its results change the model, selection rules or weights, mark that data as used for development. Identify what independent check remains.

**Sensitivity design · Explain why the wrong formula can look plausible.** All four open replies corrected the column convention. One unaided reply went further and asked why the spare column gave 0.03 when the wrong formula should have targeted one. That discrepancy is a reason to inspect the spreadsheet even after repairing the estimator.

> For independent A and B, if C copies just j from B into A, then A and C share the complement. The swapped first-order formula using A × (C − B) targets 1 − S_T,j in expectation. For an unused input, compare that target with the reported result. Inspect pairing, cell references and variance normalization before trusting a recalculation.

**Model formulation audit · Make a handoff easy to test.** Both assisted replies stated that the monitor tracks a signal and that the tank volume assumption depends on what the pump removes. Both unaided replies explicitly told the coder to split integration at all three event times. One aided reply supplied a complete numerical trace. I’d ask for both event handling and a tiny test case.

> Stop and restart at known jumps and rate switches. Specify whether a reading at the same time is before or after the event. Give one expected reading and one quantity that stays continuous.

Here the post-injection tank concentration is about 3.715 mg/L at hour one. The monitor stays continuous. Tank mass jumps by 3 mg and the tube mass stays fixed.

## A better next comparison

The next test I’d run would give a reader a flawed model handoff and a fixed time budget. Ask them to repair it, then check the result on hidden inputs. Count wrong decisions, missed defects, false alarms and time to a usable correction. Keep these 20 cases for regression checks. Use fresh cases for estimating benefit after edits. A small trial with modelers would be needed to claim a learning benefit.

## Test conditions

I tested the [five new instructions as published](https://github.com/chloelzebub/blog-code/tree/14ca12a274240d072275d94f6eba43956aa4e4cd/skills). The copies in `aids/` are numbered in this order.

1. Model formulation audit
2. PD mechanism selection
3. Virtual cohort design
4. Sensitivity design
5. Uncertainty propagation

Each test used four fresh assistant sessions. Two worked through the same prompts in forward order, one with the files and one without. Two more worked in reverse order. Each responding session got only the questions, the same formatting and length constraints, and, in the assisted condition, the five complete files with a routing list. No answer keys, prior conversation, web searches, validation scripts or other sessions' answers. Each session answered a batch, so a response could be influenced by earlier cases in its own session or by another supplied file. All assistants used the same model family.

I wrote the cases and the scoring guide after reading the skills and fixed them before collecting answers for each round. A new random shuffle mixed the replies within each round. Two separate assistant graders saw the prompts, rubric and shuffled answers without the skill files or assignment. They scored each item as present and correct or missing or incorrect. Their grades were averaged, including disagreements. The grading was blind. An assistant reading instructions obviously knows it has them. The wording might also reveal the condition to a reader.

## Focused questions

Three questions per skill, two runs. Each answer could earn five points, one for the main decision and four for supporting reasoning and checks. There were six answers per condition per skill. Both graders agreed on all 300 item scores.

| Skill | Without, out of 30 | With, out of 30 | Average words without → with |
|---|---:|---:|---:|
| Model formulation | 30 | 30 | 82.7 → 101.3 |
| PD mechanisms | 29 | 30 | 87.8 → 103.2 |
| Virtual cohorts | 30 | 30 | 86.2 → 98.3 |
| Sensitivity | 30 | 30 | 85.3 → 101.7 |
| Uncertainty | 30 | 30 | 93.0 → 103.5 |
| Total | 149/150 | 150/150 | 87.0 → 101.6 |

Both conditions got all 30 decisions right. The entire difference came from the second run of case 02. The unaided answer gave a useful numerical counterexample and asked for densely sampled plasma profiles. It left denser response sampling implicit. The aided answer explicitly asked for controls and treated responses around both possible minima and through recovery. A reader who accepts the implicit timing check could reasonably score this a tie. The files added about 15 words per reply on average.

## Reading the evidence

Use [the comparison viewer](Compare.html) to make up your own mind before revealing the assignments. The original study files are [the questions](cases.md), [rubric](key.md), [scored replies](scores.csv) and [test design](plan.md). The separate [open-ended prompts](open/cases.md), [rubric](open/key.md) and [scored replies](open/scores.csv) use their own IDs 01–05, shown as 16–20 in the viewer.

Run `python3 score.py` in this folder and again from `open/` to reconstruct the scores from the saved assignments and both readers' marks. In each CSV the grading strings follow the rubric from left to right. The first digit is the decision. The shuffle is saved in `assignment.csv`. Each folder includes the shuffled packet and the original mapping. Word counts split on whitespace, excluding the case ID. Copies of the prompts, keys and five files can be checked against the recorded SHA-256 hashes in `frozen.txt` and `open/frozen.txt`.

These are synthetic questions. The test measures the immediate effect of handing a capable assistant the right file. It says little about novice learning, real project outcomes, automatic skill selection or use with a different model. Repeating questions does not increase the number of distinct cases. The rubrics favor explicit checks, and they do not price the attention a longer answer costs. No changes were made to the tested files.
