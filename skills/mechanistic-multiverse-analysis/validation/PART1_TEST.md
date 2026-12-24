# Wording test of Part 1 (2026-12-24)

Two assistants, working separately, were each given only SKILL.md (as it stood before this test; that version is not kept in the repository, with three tumor-specific examples replaced by examples from another field) and one
script: post 03's tumor model flattened to a single configuration (Gompertz growth, linear kill, one damage
compartment, no resistance), with every choice hard-coded. The drug input was replaced by a fixed three-exponential
curve with unsourced constants, so the script is self-contained. Request: do Part 1, not Part 2.

**Reference: the post's board** (48 structures): growth law (4), drug effect (2), damage chain (0, 1, 3), resistance (yes, no).

| Post 03 fork | Assistant 1 | Assistant 2 |
|---|---|---|
| Growth law | rank 1: Gompertz, logistic, exp-linear | rank 1: same three |
| Drug effect law | rank 2: linear, Emax, Norton-Simon | rank 3: same three |
| Resistant subpopulation | rank 3 | rank 2 |
| Damage compartments (0, 1, 3) | rank 4 | rank 6 |

Neither proposed the post's power law or pure exponential growth; both left exponential off because the control arm
visibly slows. Both added a Norton-Simon kill law, which the post does not have. Both found resistance from the data
(the treated arm turns up at days 12 to 14), not from the code.

**Beyond the post's board, both raised:** dose-linearity of exposure, the terminal rate of the drug curve, whether dying
cells count toward the growth limit, how starting volume is handled, the error model, and the error size. Assistant 2
also listed, without implementing, sequential fitting of the arms, the PK structure, and time zero. Assistant 1 stored
the remaining PK constants as "fixed" entries.

**Size.** Both drafts gave 648 raw combinations (540 distinct, by assistant 1's count) and both proposed a core of 24:
growth (3) x kill (2) x resistance (2) x damage chain (2).

**Plumbing.** In both, the default configuration reproduced the original fit and predictions to every digit, and all 648
combinations ran at starting values. Assistant 2 found that 16 of 648 first failed (Norton-Simon kill at a high starting
potency drove the viable volume negative) and changed the start; the cause, a volume floor without a sign guard, is
in the original script too.

**Unclear points both raised, fixed in SKILL.md.** No predictions to rank against in Part 1; no guidance for forks absent
from the code; no kind for a constant with no source or range; entries that act only under another option, and how to
count them; options that change the fitted parameters; "each option runs" and "solver precision" undefined; whether to
rewrite before the modeler confirms; no size target for a draft board; the fit cutoff listed as a slider though it is not
in the model; forks on the data or error model change the objective, which Part 2 did not handle; the fast-input rule
against reproducing the original; where the line falls between a judgment call and a numerical setting.

**Limits.** One model, from the same field as the post, so both assistants could draw on standard tumor growth
alternatives. I read their reports; I did not re-run their code. Both are the same model family as the one that wrote
the skill. The reference is the post's board, which is one modeler's judgment, not ground truth.
