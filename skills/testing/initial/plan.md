# Test design

Two matched runs of the same fifteen questions, one run forward and one in reverse. Each run uses a fresh assistant per condition. Both get the same questions, a limit of 120 words per answer and no outside research, scripts, validation material, prior chat or answer key. The aided assistant also gets the five unchanged files and the mapping of cases to files. The other assistant gets no skills. The assistant knows what it can read. This tests explicit use with correct routing. It cannot measure automatic discovery.

Order | Without | With
---|---|---
Forward | birch | elm
Reverse | oak | pine

The question order cycles through formulation, PD, cohorts, sensitivity and uncertainty. Each assisted session can see all five skills. All sessions use the same model family. Fifteen cases are the units of comparison. Repeating a prompt does not create another independent case.

Fix the rubric before collecting responses. Randomize the 60 responses together and replace the source with a code. Two independent assistants read the questions, the criteria and the masked responses only, without access to the assignment or the skill texts. Use the average of the two grades, keep disagreements, and inspect the missed criteria. One point each for five binary criteria. Count words by whitespace excluding the case ID. A difference within a case is the mean score with instructions minus the mean without, averaged over orders and graders. Report decision correctness separately. These are descriptive comparisons. A small difference could be run or grader variation.
