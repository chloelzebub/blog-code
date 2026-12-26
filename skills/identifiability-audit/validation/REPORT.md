# Validation report: `identifiability-audit`

Run date: 2026-12-26.
Script: `validate_identifiability.py` (Python + numpy/scipy; zero external data).

## Command and output

```text
python skills/identifiability-audit/validation/validate_identifiability.py

=== Case 1: Oral PK flip-flop symmetry ===
max |y1 - y2| = 0.000e+00   PASS=True

=== Case 2: IDR baseline scaling trap (k_in, k_out) ===
gamma = inf, diff_5x = 0.000e+00   PASS=True

=== Case 3: Oral PK -> Biomarker E_max (1 dose vs 2 doses) ===
peak/IC50: low=0.66x, high=6.63x
Low dose only : Imax=0.308, IC50=0.597, gamma=13.35, 95% CI=[0.30, 2.74], hit_upper=False
Two doses     : Imax=0.519, IC50=1.618, gamma=2.42, 95% CI=[1.28, 2.08], hit_upper=False
PASS=True

ALL VALIDATION CHECKS PASSED.
```

## What this proves and what it does not

- Confirms exact algebraic flip-flop invariance and turnover scaling invariance are detected automatically.
- Confirms adding a high dose spanning past `IC50` drops local collinearity from `13.35` to `2.42` and narrows
  the profile 95% CI width for `IC50` from `2.44` to `0.80` while recovering planted values (`Imax = 0.55`,
  `IC50 = 1.9`).
- Does **not** test symbolic identifiability on large QSP models, real clinical noise, or blind assistant
  wording trials.
