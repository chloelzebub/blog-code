# Skills for the posts and Modeling notes

Each folder holds one `SKILL.md`: instructions an AI model can follow to apply a method from
[Math at the bench](https://chloelzebub.github.io) to someone else's model, with the checks that kept the posts
honest. They are plain Markdown with a short header (name, description), so any assistant that reads
instruction files can use them. License: MIT, as for the rest of this repository.

These are working aids, not products. Each proposes and shows its evidence; the modeler decides. Each file says
what it was tested on and where it stops, under "Where this breaks" and "Trials". Keep those sections when
editing.

[Compare the replies blind](testing/README.md) or read the [trial summary](TRIALS.md).

## Try one

Open the linked file, give the full text to an assistant that can read instructions and add the question.
For instance, with [MCMC diagnostics](mcmc-diagnostics/SKILL.md) and the [four-chain example](mcmc-diagnostics/validation/REPORT.md),

> My random walks accepted 3% of proposals. Split R̂ was 1.0062 and basic effective size was 226.
> Can I report a 95% interval? What would you check next?

I would hold the interval. The chains agree on one summary but move rarely. Inspect the traces, retune,
run again and check the effective sizes in the bulk and tails and the precision of the endpoints.
A single effective size cannot answer all three questions. [M9](https://chloelzebub.github.io/notes/m9-bayesian.html)
lets you change the step size on a simpler, two-chain example.

## Choose a skill

The summaries below are for people choosing a skill. They are kept out of the skill files on purpose, so an
assistant reads the full instructions and not a shortened version of them.

| Folder | From | What it is for | Tested on |
|---|---|---|---|
| [`compartmental-gardening`](compartmental-gardening/SKILL.md) | post 02 | reduce a compartmental model for one question | 2 published reductions, 4 planted models, 1 wording test |
| [`mechanistic-multiverse-analysis`](mechanistic-multiverse-analysis/SKILL.md) | post 03 | keep assumptions on a switchboard and report which predictions depend on them | 1 planted-truth trial, 1 wording test of Part 1 |
| [`numerical-checks`](numerical-checks/SKILL.md) | posts 01 to 03 | separate a result from a numerical artifact before reporting it | 1 planted-bug test, 1 comparison with and without the file |
| [`prior-work-check`](prior-work-check/SKILL.md) | how the posts were written | find the relatives of an idea before a write-up says "I propose" | 1 known-answer test |
| [`identifiability-audit`](identifiability-audit/SKILL.md) | notes M7, M11, M12 | [check sensitivity columns and refit profiles](identifiability-audit/references/running.md) | scaling, hidden columns, disjoint regions and scan limits |
| [`error-and-shrinkage-check`](error-and-shrinkage-check/SKILL.md) | notes M6, M13 | audit residual weighting, BLQ censoring (M1 vs. M3), and `η`-shrinkage | 3 planted-truth cases (fan test, BLQ bias, dense vs. sparse EBEs) |
| [`mcmc-diagnostics`](mcmc-diagnostics/SKILL.md) | notes M9, M10 | [check split and folded R̂, bulk and tail ESS and contraction](mcmc-diagnostics/references/running.md) | matched chains, unequal spreads, repeated draws and frozen chains |
| [`credibility-matrix`](credibility-matrix/SKILL.md) | notes M14 | record the decision, explain risk and separate evidence from planned checks | 9 matrix cells and 5 planted failures |
| [`model-formulation-audit`](model-formulation-audit/SKILL.md) | notes M1–3 | trace amounts through the equations and into the assay | two volumes, a baseline, a spike and free vs. total readings |
| [`pd-mechanism-selection`](pd-mechanism-selection/SKILL.md) | notes M4–5 | ask where the delay entered the measured response | peak timing, a reversed axis and damage that stays visible |
| [`virtual-cohort-design`](virtual-cohort-design/SKILL.md) | notes M8, M13 | [generate dependent draws and check who responds twice](virtual-cohort-design/references/running.md) | joint distributions, exclusions, weighting and repeated visits |
| [`sensitivity-design`](sensitivity-design/SKILL.md) | notes M11–12 | [run sensitivity analyses](sensitivity-design/references/using-the-tools.md) and check which choices change the call | interactions, damaged runs and two decision reversals |
| [`uncertainty-propagation`](uncertainty-propagation/SKILL.md) | notes M9–10, M13 | build a forecast band and check both tails | paired draws, peaks, noise, failed solves and one-sided misses |

Open the `validation/` folder next to a file for its examples. The original blog trials include write-ups
of what the assistants missed. Their own check scripts were not kept.

## Running the scripts

From the repository root use `uv run --group skills python` followed by the script path. For example,

```sh
uv run --group skills python skills/identifiability-audit/validation/validate_identifiability.py
uv run --group skills python skills/mechanistic-multiverse-analysis/validation/reproduce.py 1 > replay.csv
uv run --group skills python skills/numerical-checks/validation/fixtures/replay.py new-cases
```

For all three multiverse draws omit the 1. See [the replay comparison](mechanistic-multiverse-analysis/validation/TRIAL1.md)
for the differences from the archive. The numerical replay needs a fresh directory. It preserves the original
broken generator for the record. The gardening script `trial1_illustrative_model.py` writes a CSV in the current
directory. The five new `validation/check.py` examples need only Python’s standard library.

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

- **Before fitting** I name the decision with the credibility matrix. Formulation checks what moves.
  PD mechanism selection asks where a delay might enter. I run the numerical checks on the implementation.
- **At the fit** I check the observation model, then ask which parameters the design can separate. With
  posterior draws I also check the chains before using their quantiles.
- **For a forecast** I specify the cohort, rank inputs for that output and propagate the uncertainty.
  The multiverse keeps competing assumptions visible. Gardening asks how much detail the prediction needs.
- **Before writing** I return to the decision with the evidence and check what the literature supports.

## How these were made

I started with four skills from the posts and the work around them. The notes added four diagnostic
skills and five more on formulation, PD mechanisms, cohorts, sensitivity and uncertainty. I use an LLM
to help draft the files. Each of the five new skills has a small synthetic check. The [trial record](TRIALS.md)
compares replies to the same questions with the original files, with the revisions and without either.
These examples say little about how the files will fare on unfamiliar clinical data.
