# Can I trust the ranking without rerunning the model?

The unused input passed its check. A different column was still wrong. In the first question a row meant to replace y had replaced z as well. The new instructions earned all 16 points across two replies to that question. In both, the assistant rebuilt the row, checked every column against the source inputs and traced the output by run ID.

**Across the five questions there was no clear winner.** Every reply got the main decision right. The current version scored 78 of 80, the same as working without a skill. The first revision scored one point higher and the original one point lower.

[Compare the four replies blind](Compare.html) by downloading the raw HTML file and opening it in a browser. Start with question 01, then try 04. Switch runs before revealing the assignments.

| Question | No skill | Original | First revision | Current |
|---|---:|---:|---:|---:|
| 01 · A hybrid copied one column too many | 15 | 14 | 15 | 16 |
| 02 · Reversed estimators | 16 | 15 | 16 | 15 |
| 03 · Four randomized scrambles | 16 | 16 | 16 | 16 |
| 04 · Recover the archive after a sort | 15 | 16 | 16 | 15 |
| 05 · A paired difference with correlated estimates | 16 | 16 | 16 | 16 |
| **Total out of 80** | **78** | **77** | **79** | **78** |
| Forward order, out of 40 | 39 | 39 | 39 | 39 |
| Reverse order, out of 40 | 39 | 38 | 40 | 39 |
| Mean words per answer | 113.7 | 119.8 | 113.8 | 124.6 |

Both readers agreed on all 320 binary marks. All 40 replies stayed within the word limit. The first run was a four-way tie. The small differences between totals came from the reverse run.

## Where the current file lost points

**02 · R28.** The reply got both complement effects right, 0.53 and 0.88. It repaired both formulas and explained how to verify the saved inputs. It did not explain sampling variation or give a stability check. For independent random rows, one useful check would be to resample complete matched rows and examine the corrected effects together.

**04 · R24.** The reply explained how to recover the archive, including matching checksums and run IDs. It stopped there. The rubric also asked whether precision justified more simulation. The colleague had asked whether to discard the archive, so this is a demanding criterion. It cost one unaided reply the same point. Recovering every row can restore the estimates while leaving the order of two close effects unresolved.

The two missed points were omissions. No arithmetic error changed a decision. The revised replies averaged about eleven words more than the first revision. I would watch that cost before adding further instructions. A useful follow-up would give someone an actual damaged archive and check the rows they recover, the estimates they report and the simulator calls they save.

## What changed

The first revision explained why a reversed formula can produce a plausible number. It left a reader to work out how to check the archived inputs. The [current skill](../../sensitivity-design/SKILL.md) asks for a reconstruction from the two base rows, a comparison of every column and a join to the output by run ID. It separates recovering an estimate from deciding whether two estimates differ enough to matter.

The [runnable example](../../sensitivity-design/validation/check.py) checks both directions of the swap on an interacting model. A second example has a good spare-column check and a bad hybrid for a different input. The test catches the extra swap and also checks missing and duplicated IDs.

## How to read this test

Five new [questions](cases.md) were each answered twice in four conditions. Eight fresh assistant sessions worked in batches of five, one in each order per condition, with a limit of 145 words per answer. Each saw only the questions and, when assigned, one version of this file. No validation scripts, previous answers, answer keys or outside research. The copies preserve the [original](jade.md.txt), [first revision](onyx.md.txt) and [current revision](opal.md.txt) exactly as supplied.

The questions and [eight checks per question](key.md) were fixed before collecting replies. Two independent readers scored the [shuffled replies](packet.txt) without the assignments. The writers knew what they received. The readers could have guessed from wording. They used the same model family as the writers. Each score averages the two marks. The first check is the main decision. The other seven cover reasoning, calculations and checks. A missing explanation can lose a point even when a decision is sound.

The questions deliberately stress the parts that changed. Reversing order repeats the questions. Five distinct problems cannot establish a general effect on other tasks, models or people. Earlier trials had different questions and scoring guides.

[Plan](plan.md) · [All scores and reasons](scores.csv) · [First reader](reader1.tsv) · [Second reader](reader2.tsv)

Run `python3 score.py` in this folder to reconstruct the results from the two readers and the saved assignment. Run `python3 arithmetic.py` to check the numbers in the examples. Both use the standard library.
