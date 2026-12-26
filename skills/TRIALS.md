# Trying the five new files

[Read the testing archive](testing/README.md) for the blind comparisons, questions, replies and scoring scripts.

## First pass

A separate assistant received the five instruction files and one small question per file. It had no answer key or validation scripts. The arithmetic checks are separate and can be run from the links below. This was one pass with the files. There was no comparison without them, so the exercise says little about how much the files helped.

| Question | What the assistant returned | Check |
|---|---|---|
| In two fixed boxes of 2 and 5 L, can I put equal and opposite changes in concentration for a transfer of 18 mg/h? | The changes are −9 and +3.6 mg/L/h. With 50% inhibition they become −4.5 and +1.8. The total amount stays fixed. | [Volumes](model-formulation-audit/validation/check.py) |
| Does a clockwise loop for a falling biomarker identify turnover? | Plotting the drop reverses the loop. Compare times of greatest departure at proportional exposures and check recovery. The mechanism remains open. | [Timing](pd-mechanism-selection/validation/check.py) |
| Can I fix kₑ, draw clearance and volume independently and call the result calibrated after matching both means? | Check CL = kₑV for every draw. Matching two means leaves the joint distribution and observed responses unchecked. | [Cohorts](virtual-cohort-design/validation/check.py) |
| A common offset cancels from a drop. I get first-order and total indices of 0.16 and 0.10. Can I fix the offset? | Check the paired outputs first. The offset cancels for the drop and still changes the nadir. | [Sensitivity](sensitivity-design/validation/check.py) |
| What is the expected peak of equally likely paths [1,3] and [3,1]? Can I give a future measurement interval? | The expected peak is 3. The mean path peaks at 2. The observation model and population information are missing. | [Forecasts](uncertainty-propagation/validation/check.py) |

Two clarifications followed. The formulation file now asks whether a flow changes the volumes. The sensitivity file distinguishes sampling variation from a failed zero-effect control. These questions and the numerical checks are synthetic.

## Did the instructions help?

The [first comparison](testing/initial/Report.md) left very little room for improvement. On 15 focused questions asked twice,
the replies earned 149 of 150 checklist points without the files and 150 with them. On five more
open-ended reviews asked twice, the scores were 90 of 100 and 96.5. Most of that difference came
from one question about where a delay entered the model. Both unaided replies proposed measuring
tissue exposure. Both aided replies left that out. I kept the timing test and added the measurement.

## After the first revisions

The [three-way comparison](testing/three-way/Report.md) used ten fresh reviews, two per file. One question had two events at the same time. A withdrawal followed
by a spike gave 7 mg/L. Reversing them gave 6 mg/L. Both revised replies gave the coder both test
values. One of the two replies with the original file did too.

| Skill | Without a file | [Original](https://github.com/chloelzebub/blog-code/tree/14ca12a274240d072275d94f6eba43956aa4e4cd/skills) | Revised |
|---|---:|---:|---:|
| Model formulation | 30 | 31 | 32 |
| PD mechanisms | 28 | 30.5 | 31 |
| Virtual cohorts | 31 | 32 | 32 |
| Sensitivity | 26.5 | 28 | 26.5 |
| Uncertainty | 30 | 32 | 32 |
| Total out of 160 | 145.5 | 153.5 | 153.5 |

Six fresh assistant sessions each answered the ten questions, once in each order per condition.
The assisted sessions saw all five files of the assigned version and knew which one to use.
Two readers scored the shuffled answers without seeing those assignments. Each answer could earn
one point for the decision and seven for the reasoning and checks. The table averages their marks.
They agreed on 471 of 480 items. All 60 main decisions were correct.

The revised files gained a little on formulation and PD and lost as much on sensitivity.
Both revised sensitivity replies caught the spreadsheet error. One reader wanted more about
checking the hybrid rows before reusing the runs. The other accepted both replies.
The questions were synthetic, the readers and respondents came from the same model family,
and reversing the order repeated the same questions. I cannot tell from this whether the
revisions help a person build a better model.

## One more look at sensitivity

Can a check on an unused input pass when the wrong column moved somewhere else? Yes.
I added an example to [sensitivity design](sensitivity-design/SKILL.md) and asked for the input
and output records to be checked together before reusing a simulation.

The [follow-up](testing/sensitivity/Report.md) used five new questions, twice in each condition.

| No skill | Original | First revision | Current |
|---:|---:|---:|---:|
| 78/80 | 77/80 | 79/80 | 78/80 |

All 40 replies got the main decision right. Both current replies caught the extra column and
checked the output IDs. In two other questions a reply omitted a check on precision. The new
file earned full marks on the damaged row but showed no clear overall advantage in this small test.
