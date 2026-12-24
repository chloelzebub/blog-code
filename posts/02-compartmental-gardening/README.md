# How small can a body model be? Gardening a PBPK model down to a tumor

A 15-compartment PBPK garden for a drug and a tumor, cut down one edit at a time (arrange, divide, mass, prune, graft, shape) and judged on the grafted tumor response, for a linear and a saturating drug effect.

Everything here is simulated; no experimental or proprietary data are used.

## Run

From the repository root:

    python run.py 02

This runs `code/ladder_results.py`, `code/adipose_sweep.py`, `code/shape_divide.py` (writing `results/`), then every script in `code/figs/`, each of which writes
one figure to `figures/`.

Tests: `python -m pytest posts/02-compartmental-gardening/code/tests` (where present).
