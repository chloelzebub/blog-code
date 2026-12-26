# Trying the skills blind

Each round starts with the same question for everyone. Some assistants have the instructions and others work without them. Two more assistants read the shuffled replies and score them without knowing who had which file.

| Round | What changed | Replies | Read the answers |
|---|---|---:|---|
| [First comparison](initial/Report.md) | Five original skills, then five more open-ended requests | 60 + 20 | [Focused](initial/scores.csv) · [Open](initial/open/scores.csv) |
| [Three-way comparison](three-way/Report.md) | Ten harder reviews with the originals, the first revisions and no files | 60 | [Scores](three-way/scores.csv) |
| [Sensitivity follow-up](sensitivity/Report.md) | A second sensitivity revision alongside both earlier versions and no file | 40 | [Scores](sensitivity/scores.csv) |

## Try the questions yourself

For an offline comparison, choose a viewer below. On GitHub use **Download raw file**, then open the HTML in a browser. Read the answers before revealing the labels.

- [First comparison](initial/Compare.html)
- [Three-way comparison](three-way/Compare.html)
- [Sensitivity follow-up](sensitivity/Compare.html)

For a fresh attempt open only a round’s `cases.md`. The rubric and results contain the answers.

## Recheck the arithmetic

In each round, including `initial/open`, run `python3 score.py` from that folder. The script joins the two sets of marks to `assignment.csv` and regenerates `scores.csv`. Read each grade as a string of zeros and ones in the order given in `key.md`. Use a text editor if a spreadsheet drops leading zeros. The later rounds include `arithmetic.py` for numerical checks.

Each `frozen.txt` records the hashes of the materials fixed before answer collection. Copies of the instructions have an extra `.txt` extension in this archive so they display as text. The filenames in the hash lists reflect that extension. The contents are unchanged. In the first two rounds files 1 through 5 cover formulation, PD, cohorts, sensitivity and uncertainty, respectively.

These synthetic trials measure the replies from one assistant family. A repeated question is still one question. The scores from different rounds use different scales and should stay separate.
