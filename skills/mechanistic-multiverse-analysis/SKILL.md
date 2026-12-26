---
name: mechanistic-multiverse-analysis
description: Use when a mechanistic model's predictions will be used beyond the data that built it and structural choices were made by judgment. Put the assumptions on a switchboard, fit every configuration, keep all that fit, and report each prediction as shared or split with the assumption responsible.
---

# Mechanistic multiverse analysis

Source: "Mechanistic multiverse analysis" (Chloe George, Math at the bench, post 03) and its code,
https://github.com/chloelzebub/blog-code/tree/main/posts/03-mechanistic-multiverse. License: MIT. Relatives: Rashomon sets
(Fisher, Rudin and Dominici 2019), multiverse analysis (Steegen et al. 2016), the equifinality thesis and
GLUE (Beven and Binley 1992; Beven 2006), topological sensitivity analysis (Babtie, Kirk and Stumpf 2014),
Bayesian multimodel inference (Beik et al. 2023). Say so when you use it.

## What this file is

A working aid, not a product. It was forged from one blog post and a few tests (see "Trials") and will meet
cases it has not seen. It keeps the assumptions visible and shows which predictions depend on them. Nothing it
produces is final: the board is built and revised by the modeler and the assistant together, and the modeler
decides what goes on it and what to do with a split. When a case falls outside what was tested, say so.

## Part 1. Keep a switchboard while the model is being built

The analysis in Part 2 is only as easy as the model makes it. The first job is to store each judgment call
where a loop can reach it, at the time the call is made.

1. **Write down the predictions the model is for**, including some outside the data. They are needed to rank
   the forks. If the modeler has not said, use the predictions the code already makes and say so.
2. **Find the forks.** A fork is any place where the model could reasonably have been written another way:
   - a law on an arrow (which functional form)
   - whether a compartment, an arrow or a subpopulation exists, including ones the model leaves out that the
     data hint at (an upturn the model cannot make, a delay it does not have)
   - a parameter fixed from the literature instead of fitted, and its plausible range
   - a choice about the data (which arms, which error model, how values below the limit are handled)
   - initial conditions and what counts as time zero
   - a bound a prediction can lean on (the upper limit of a capacity the data do not reach)
   When retrofitting an existing model, look for constants with no source, laws chosen "as usual", and
   anything the modeler remembers debating. Solver settings and starting values are not forks. Doses and
   sampling times are facts of the experiment, not forks.
3. **Give each fork a kind.**
   - switch: on or off (a resistant subpopulation, present or absent)
   - notch: several discrete options (four growth laws)
   - slider: a continuous range (a rate constant within bounds)
   - fixed, range needed: a constant with no source and no defensible range yet. Store it on the board so
     it is visible; a loop does not vary it until the modeler gives a range. Do not invent a range without
     labeling it a placeholder.
4. **Store it in one place.** One entry per assumption: name, kind, options or range, the default, why the
   default was chosen (with its source), where in the model it acts, and whether it is implemented or only
   listed. When the reason is not in the code, write "as written; reason to be filled by the modeler" and do
   not guess a citation. Use this table:

   | Name | Kind | Options or range | Default | Why (source) | Where it acts | Acts only when | Status |
   |---|---|---|---|---|---|---|---|

   Also record:
   - for an entry that acts only under another entry's option, which option; count distinct models, not raw
     combinations
   - for an option that changes which parameters are fitted, its parameters with starts and bounds; mark
     starts and bounds you made up as placeholders
5. **Draft wide, rank, and propose a core.** Propose every fork found, order them by how much each should move
   the predictions from step 1 (this ranking is judgment from reading the model; say so), give a cut order,
   and name a core board small enough to fit in full. Do not add options nobody would defend: leave off an
   option the data in hand visibly contradict, and say which you left off and why.
6. **The modeler confirms the board before the code is rewritten.** If nobody can confirm, implement the core,
   list the rest, and mark the board unconfirmed.
7. **Build the model from a configuration** (one value per entry) with a single function that returns the
   simulation and, where forks act on the data or the error model, the objective too. No judgment call is
   hard-coded inside the equations.
8. **Check the plumbing.**
   - The default configuration reproduces the original model's simulation, objective and, if there is one,
     its fit, to the solver's tolerance. Reproduce first; fix numerical problems afterwards as a separate,
     stated change.
   - Every implemented option runs, one at a time and in combination, with finite outputs for each prediction
     from step 1. This is done at starting values and is a weak check: an option can run there and fail
     elsewhere in a fit.
   - Every law that was newly written matches a closed-form case.
9. **The board stays open.** It is a shared working document, not a verdict. The modeler or the assistant can
   propose adding an entry, cutting one, or reopening one, at any point in development or after a Part 2 run
   (a split names what to add; an entry that never moves a prediction is a candidate to cut). The modeler
   decides. Record each change on the board with the date, who proposed it and why, and keep cut entries
   listed as cut, so a later reader can see what was considered.

## Part 2. Run the multiverse

1. **Configurations.** Every distinct combination of switches and notches is one model; sliders stay at their
   defaults unless swept. Count them and say the number.
   A fork that changes the data or the error model changes the objective, so fits are not comparable across
   its options. Run the cutoff ladder within each such option and put the predictions side by side.
   The assumed size of the error rescales every chi-square difference. Changing it is the same as moving the
   cutoff, so sweep one of them, not both.
2. **Questions.** Use the predictions written in Part 1, fixed before fitting, with some that lie outside the
   data (later times, other doses or schedules).
3. **Choose how to loop, and say which was used and how many of the total were fitted.**
   - all of them, when the count can be fitted with several starts each (the post fitted all 48)
   - screen then cross: change one assumption at a time from the default, then fully cross only those that
     moved the fit or a prediction. Judge "moved" on each option's whole set (best fit plus profile points),
     not on best fits alone: in trial 1, screening on best fits held the kill law fixed in one of three noise
     draws and called two predictions shared that the full run split. It can also miss assumptions that matter
     only in combination; say so.
   - sample: fit a random or designed subset and state that the set is incomplete
   - trim: show the count and ask the modeler to cut the board
   These can be combined (trim, then screen, then cross what is left).
4. **Fit every chosen configuration** to the same data with the same objective (within each data or
   error-model option), from several starting points.
5. **Search within each configuration.** Sampling around the best fit is not enough. Profile the
   parameters the data may not pin down by fixing each over a grid and refitting, then sample around
   each profile point. In the post, the first search missed every saturating model near the truth. A coarse
   profile gives a set that is too narrow; say how many parameters were profiled and at how many points.
6. **Cutoff ladder.** Keep every configuration and parameter set within a stated distance of the best fit,
   and do it at several distances (for example a chi-square difference of 2, 4 and 10; the post used 4).
   The cutoff is itself an assumption. Chi-square here means -2 times the log-likelihood, up to a constant,
   under the stated error model; do not mix an unweighted sum of squares with it.
   Record the number of fitted parameters (k) for each configuration. When configurations differ in k, a raw
   chi-square difference favors the more flexible ones. Either show a complexity-adjusted comparison beside it
   (such as a difference in AIC) or state that the raw difference was kept on purpose, to be conservative
   about what stays in the set.
7. **Shared or split, by a band fixed beforehand.** For each question, a prediction is shared at a cutoff
   when the largest value over the smallest across the set stays inside a stated ratio (for example 1.25),
   and split otherwise. For a split, name the switch or notch (or combination of them, if no single one
   separates the set) that the answers separate on. For predictions that can be zero, change sign, or sit near
   zero relative to a biologically meaningful scale, state an absolute band instead.
8. **Report each question across the ladder**: shared or split at each cutoff, the spread, and the cutoff at
   which a shared answer stops being shared. Show one dot per member. Do not average the set and do not pick
   a winner. Use this table:

   | Question | Cutoff | Configurations / members in set | Lowest to highest | Ratio | Verdict | Splits on |
   |---|---|---|---|---|---|---|

   and, once, a table of the configurations in the set with k and the chi-square difference of each.

9. **If data are simulated or bootstrappable, redraw the noise** and report which conclusions survive.

## Rules that came out of the post and the trials

- The best-fitting model can sit on the wrong side of a split. Never report its prediction alone.
- A split answer names an experiment: measure the thing that separates the options.
- A shared answer is shared for a given cutoff. Say at what cutoff it stops being shared.
- Membership near the cutoff changes with the noise. Treat "ruled out narrowly" as undecided.
- Give the ratio with every verdict. A ratio close to the band (1.24 or 1.27 against 1.25) is undecided, not
  shared or split.
- The spread of the set is the disagreement between assumptions, not a confidence interval. In trial 1 the true
  value lay outside the set's own range in 12 of 15 shared verdicts, while always inside the 1.25 band. Noise
  moves the whole set together; say so, and do not present the range as an uncertainty interval.
- Redrawing the noise can change a verdict when moving the cutoff does not. In trial 1 the cutoff ladder changed
  no verdict; one noise draw in three turned a shared prediction into a split one.
- If a fast input drives a slow system, integrate the input exactly over each step, or the solver error
  will differ between configurations and bias the comparison.

## Checks before you report

Run the numerical-checks skill in this repository (../numerical-checks/SKILL.md) on the model first, when it is
available; a comparison between configurations is only as good as each configuration's numerics.

- The number of configurations fitted equals the number the chosen loop calls for, and the report says how many
  of the board's total that is.
- Each law reproduces a closed-form case in a unit test.
- With simulated data, check whether the true configuration (at its own best fit) is in the set. If it is not,
  inspect whether the search was too narrow or the cutoff was too tight for the number of parameters (with
  multiple parameters, even the true parameter vector can exceed a fixed delta chi-square cutoff under noise).
- Flag every fitted parameter that sits on a search bound, and report any configuration that failed to converge
  or only reached one local minimum across starts.
- The band and the cutoff ladder were fixed before fitting, and every verdict carries its ratio.
- State what the data are (real, synthetic), the cutoffs, the band, how the search within each configuration was
  done, and the number of members and configurations in the set at each cutoff.
- State whether the board was confirmed by the modeler.

## Where this breaks

- The truth may not be on the switchboard. With real data, a set that agrees can still be wrong together.
- Combinations grow fast. Put the assumptions you suspect matter most on the board first.
- The set is only as wide as the search that built it.
- Every test so far planted a truth that was on the board. What the method does when the real mechanism is not
  among the options has not been tested.
- Part 2 has been run by a script, not by an assistant reading this file, so its wording is untested.
- Not yet run at all: sampling a subset of configurations, the handling of data and error-model forks, the
  "fixed, range needed" kind, and reopening a board after a run. Screening was run once and failed in one of
  three noise draws when judged on best fits.
- The cutoff ladder changed no verdict in the one trial that used it. It may matter elsewhere; it has not
  shown that it does.
- This is a threshold set without weights. If you need probabilities for hypotheses, use Bayesian
  multimodel inference instead.

## Repeating the comparison

[Repeat the three draws](validation/reproduce.py) or pass `1` for just the first. The
[trial notes](validation/TRIAL1.md) separate the original table from the replay. Check each
prediction under both the full board and the screened board. A split missed by screening is a
reason to reopen the board. Report the ratios even when the labels agree.

## Trials

- The post (48 configurations of a tumor growth and treatment model, simulated data, one cutoff).
- Trial 1 (2026-12-24, validation/TRIAL1.md; the validation folder sits beside this file in the same
  repository): 24 configurations of a published tumor growth structure with an
  assumed PK, planted truth, three noise draws. On the full board the true configuration was in the set every time, all 15 shared
  verdicts were true within the band, and the best-fitting model alone was 61% low on one prediction in one draw.
  One model, simulated data, coarse profiles. The trial used raw chi-square differences, did not record k,
  and did not flag parameters on bounds or count local minima.
- Part 1 wording test (2026-12-24, validation/PART1_TEST.md): two assistants given only this file and the post's
  model flattened to one script, with the tumor examples removed from their copy. Both found the post's four
  forks and ranked them in their top six; both rebuilt the model with the default reproducing the original
  exactly. Their boards (14 and 15 entries) had 12 in common. Part 1 was rewritten from what they found unclear.
  One model, from the same field as the post.
