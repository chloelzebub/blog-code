# Skills that go with the posts

Each folder holds one `SKILL.md`: instructions an AI model can follow to apply a method from
[Math at the bench](https://chloelzebub.github.io) to someone else's model, with the checks that kept the posts
honest. They are plain Markdown with a short header (name, description), so any assistant that reads
instruction files can use them. License: MIT, as for the rest of this repository.

These are working aids, not products. Each proposes and shows its evidence; the modeler decides. Each file says
what it was tested on and where it stops, under "Where this breaks" and "Trials". Keep those sections when
editing.

The summaries below are for people choosing a skill. They are kept out of the skill files on purpose, so an
assistant reads the full instructions and not a shortened version of them.

| Folder | From | What it is for | Tested on |
|---|---|---|---|
| `compartmental-gardening/` | post 02 | reduce a compartmental model for one question | 2 published reductions, 4 planted models, 1 wording test |
| `mechanistic-multiverse-analysis/` | post 03 | keep assumptions on a switchboard and report which predictions depend on them | 1 planted-truth trial, 1 wording test of Part 1 |
| `numerical-checks/` | posts 01 to 03 | separate a result from a numerical artifact before reporting it | 1 planted-bug test, 1 comparison with and without the file |
| `prior-work-check/` | how the posts were written | find the relatives of an idea before a write-up says "I propose" | 1 known-answer test |
| `identifiability-audit/` | notes M7, M11, M12 | check whether equations and data can separate fitted parameters | 3 planted-truth cases (flip-flop, turnover scaling, 1- vs. 2-dose E<sub>max</sub>) |
| `error-and-shrinkage-check/` | notes M6, M13 | audit residual weighting, BLQ censoring (M1 vs. M3), and `η`-shrinkage | 3 planted-truth cases (fan test, BLQ bias, dense vs. sparse EBEs) |
| `mcmc-diagnostics/` | notes M9, M10 | check split-`R̂`, `n_eff`, acceptance, contraction, and interval labels | 3 synthetic 4-chain RWMH cases |
| `credibility-matrix/` | notes M14 | frame Context of Use, 3×3 risk tier (V&amp;V 40 / ICH M15), and STOP/PASS gates | 5 risk-matrix cases + 4 planted verification bugs |

The tests and what each one failed to show are written up in the `validation/` folder inside each skill, with the
scripts that produced the numbers and the scripts that build the test cases. The check scripts written by the
test assistants themselves were not kept.

## Running the scripts

The scripts use relative paths and find their neighbors from their own location, so they run from a fresh clone
from any working directory: `python skills/compartmental-gardening/validation/lidocaine_pilari2010.py`, and so
on. They need Python with numpy, scipy and pandas (with uv: `uv run --group skills python ...`). Each was run this way
from a clean copy on 2026-12-24.
Three exceptions:
- `trial1_illustrative_model.py` writes one CSV into the directory it is run from.
- `mechanistic-multiverse-analysis/validation/trial1_tgi_multiverse.py` holds the model, the fit and the scoring
  functions but no main block; the loop over noise draws that produced `trial1_results.csv` was run from a
  session and is described in `TRIAL1.md`.
- `numerical-checks/validation/fixtures/make_planted_bug_cases.py` is kept as it was run and has a known crash
  in one case; its header says why. `make_comparison_cases.py` beside it runs cleanly.

## Compartmental gardening

Extract the smallest compartmental model a specific question and dataset can support, one recorded edit at a
time, while keeping the fine model intact. Sort compartments by what the data see, judge every candidate edit
by pointwise error (never AUC or integrated error alone) against the fine model at each step, and hand back a
ladder of models across error limits rather than a single pick. The automated search covers Arrange, Prune,
and Mass; linear models have exact checks (mass balance, clearance conversion, AUC) and time constants to
suggest which edits to try first, while nonlinear models and transit chains rely on simulation across the full
dose range. Treat a fine model that misses the data as a model error, not a gardening problem.

## Mechanistic multiverse analysis

Log every judgment call in a mechanistic model on a switchboard (switches, notches, sliders) before
hard-coding it, then fit every defensible configuration, or a stated subset when there are too many, instead
of picking one. Keep all configurations and parameter sets within a pre-set cutoff ladder, and report each
prediction (especially outside the data) as shared or split along with the exact ratio and the assumption
responsible. Never average the set or report only the best fit, and never present the set's range as a
confidence interval: it measures disagreement between assumptions, not noise. When a prediction splits, it
names what to measure next.

## Numerical checks

Run a fixed set of cheap, ordered checks before trusting any simulated or fitted number, to separate real
model behavior from computer artifacts. Require numerical error to be at least 100 times smaller than the
smallest difference you will interpret (default: 1% of each value, so error below 0.01%). After every code
change, run the quick tier (units, conservation, positivity, reproduce-first); before reporting anything, run
the full set (including independent solver verification, dose-event restarts, simulate-and-recover, and
bound/residual checks) and return the full pass/fail table. Failures are marked **stop** (the numbers are not
the model's) or **flag** (reported with caveats), and nothing is hidden with a floor or loosened tolerance.

## Prior-work check

Before a write-up names a method or says "I propose", describe the idea without its name, search each
ingredient under the words other fields would use, and take every identifier from a source and resolve it.
Record how each paper was read, and let that decide what a sentence may claim: a specific finding needs the
full text and a quote, an abstract supports only a pointer. Then say plainly what is and is not new, and
list what was not read or not searched.

## How they fit together

Numerical checks sits under the other two: both ask for mass balance, an independent solution and exact handling
of fast inputs, and it is the fuller statement of those. Gardening hands off to the multiverse skill when the
fine model itself misses the data, since that is a question about assumptions and not about reduction.

## How these were made

Built on 2026-12-24 by Chloe George with drafting assistance from Claude (Anthropic), from the Math at the bench
posts and their code, and revised over a day of tests Chloe directed and judged: published models reproduced before
use, planted answers, and fresh assistants given only the file. Every rule that cites a number traces to a post or to
a write-up in a `validation/` folder. The tests are small: most used one model, simulated data, and assistants from
the same model family that helped draft the files; none used real data, and none used a model from another company.
