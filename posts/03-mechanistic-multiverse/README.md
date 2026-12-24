# Mechanistic multiverse analysis: an assumption switchboard for 48 tumor models

48 tumor growth-and-treatment models, one per configuration of an assumption switchboard, fitted to one synthetic xenograft experiment; the set that fits and which of its predictions are shared or split. Needs post 02's code (the drug input).

Everything here is simulated; no experimental or proprietary data are used.

## Run

From the repository root:

    python run.py 03

This runs `code/run_multiverse.py`, `code/seed_check.py` (writing `results/`), then every script in `code/figs/`, each of which writes
one figure to `figures/`.

Tests: `python -m pytest posts/03-mechanistic-multiverse/code/tests` (where present).
