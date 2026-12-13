# Replacing a diffusion PDE with a few modes: drug penetration into a tumor spheroid

A diffusion PDE for drug entering a spheroid, built up from a one-compartment model, replaced by a few of its modes, with a rule for how many modes a given time and accuracy need.

Everything here is simulated; no experimental or proprietary data are used.

## Run

From the repository root:

    python run.py 01

This runs `code/twin/twin_fit.py`, `code/twin/twin_sweeps.py`, `code/partA/molecules.py`, `code/partB/pulses.py` (writing `results/`), then every script in `code/figs/`, each of which writes
one figure to `figures/`.


Post: https://chloelzebub.github.io/posts/01-pde-modes-spheroid/
