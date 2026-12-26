# Validation report: `credibility-matrix`

Run date: 2026-12-26.
Script: `validate_credibility.py` (Python standard library only; zero external data).

## Command and output

```text
python skills/credibility-matrix/validation/validate_credibility.py

=== Risk matrix checks ===
(low   , low   ) -> LOW        (expected LOW)
(low   , medium) -> LOW        (expected LOW)
(medium, low   ) -> LOW        (expected LOW)
(low   , high  ) -> MEDIUM     (expected MEDIUM)
(high  , medium) -> HIGH       (expected HIGH)
(medium, medium) -> MEDIUM     (expected MEDIUM)
(high  , high  ) -> HIGH       (expected HIGH)
(high  , low   ) -> MEDIUM     (expected MEDIUM)
(medium, high  ) -> HIGH       (expected HIGH)

=== Planted-bug verification audit ===
clean          : {'mass_balance': 'PASS', 'closed_form': 'PASS', 'step_size': 'PASS', 'placebo_flat': 'PASS', 'feasibility': 'PASS', 'positivity': 'PASS'}
coarse_dt      : {'mass_balance': 'PASS', 'closed_form': 'STOP', 'step_size': 'STOP', 'placebo_flat': 'PASS', 'feasibility': 'PASS', 'positivity': 'STOP'}
mass_leak      : {'mass_balance': 'STOP', 'closed_form': 'STOP', 'step_size': 'PASS', 'placebo_flat': 'PASS', 'feasibility': 'PASS', 'positivity': 'PASS'}
placebo_drift  : {'mass_balance': 'PASS', 'closed_form': 'PASS', 'step_size': 'PASS', 'placebo_flat': 'STOP', 'feasibility': 'PASS', 'positivity': 'PASS'}
negative_flow  : {'mass_balance': 'PASS', 'closed_form': 'PASS', 'step_size': 'PASS', 'placebo_flat': 'PASS', 'feasibility': 'STOP', 'positivity': 'PASS'}
negative_state : {'mass_balance': 'PASS', 'closed_form': 'PASS', 'step_size': 'PASS', 'placebo_flat': 'PASS', 'feasibility': 'PASS', 'positivity': 'STOP'}

ALL VALIDATION CHECKS PASSED.
```

## What this proves and what it does not

- Checks all nine cells of the teaching matrix against the expected ratings.
- Confirms every planted verification bug trips its expected `STOP` gate while the clean reference model
  passes all six checks. The additional positivity case injects a negative minimum directly. The browser checks a negative inferred flow separately and compares time steps at common times.
- Does **not** test full regulatory briefing packages, clinical consequence judgments, or external validation
  datasets.
