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
Low dose only : Imax=0.308, IC50=0.597, gamma=13.35, 95% grid=[0.30, 2.74], hit_lower=True, hit_upper=False
Two doses     : Imax=0.519, IC50=1.618, gamma=2.42, 95% grid=[1.28, 2.08], hit_lower=False, hit_upper=False
Original grid regression PASS=True
Refined 95% crossings: one dose [0.1750, 2.9049], two doses [1.1959, 2.2023]
Width ratio 2.712. More than threefold after refinement? False

Symmetry checks and original grid regression passed. See the refined width ratio above.
```

## What this proves and what it does not

- The script checks two specified transformations. It does not discover symmetries on its own.
- The original grid gave a low-dose lower limit of 0.30 because the scan started there. At the actual
  threshold crossings the interval runs from 0.1750 to 2.9049 for the low dose and 1.1959 to 2.2023
  for both doses. The width ratio is 2.712. The original threefold criterion passes on the coarse
  grid and fails after refinement. The gain in precision remains. The collinearity index falls from
  13.35 to 2.42. Here absorption and noise are fixed and the low dose comes first. In M12 I estimate
  both and add a low dose to the high one.
- This example does not test a high-dimensional system or an independent clinical dataset.
