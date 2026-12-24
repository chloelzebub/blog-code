"""Copy the publishable code of each blog post from the working folders (Desktop/Blog/NN-*/code)
into this repository (posts/NN-*/code), leaving out everything private.

The working folders stay the place to edit. After a change there, run
    python tools/export.py
and commit what changed here. The export only adds and overwrites; it never deletes, so a file
removed from a post has to be removed here by hand (git rm).

Left out on purpose: exercises (held-out work), DEBT.md (understanding-debt notes), the reading-guide
code, the first-pass sketches folder, notes/, refs/, draft/, figures/, results/ and caches. Each post gets a
public README written from POSTS below, not the private working README.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BLOG = REPO.parent

POSTS = {
    "01-pde-modes-spheroid": dict(
        title="Replacing a diffusion PDE with a few modes: drug penetration into a tumor spheroid",
        include=["twin/twin_fit.py", "twin/twin_sweeps.py", "partA/molecules.py", "partB/pulses.py",
                 "figs/_web.py", "figs/fig1_sketch.py", "figs/fig2_modes.py", "figs/fig3_good_enough.py",
                 "figs/fig4_core_time.py", "figs/fig5_core_radius.py", "figs/fig6_pulses.py",
                 "figs/fig7_twin_bias.py", "figs/fig8_modes_needed.py", "figs/figbox_washout_error.py",
                 "figs/figbox_identifiability.py"],
        steps=["twin/twin_fit.py", "twin/twin_sweeps.py", "partA/molecules.py", "partB/pulses.py"],
        about="A diffusion PDE for drug entering a spheroid, built up from a one-compartment model, "
              "replaced by a few of its modes, with a rule for how many modes a given time and accuracy need.",
    ),
    "02-compartmental-gardening": dict(
        title="How small can a body model be? Gardening a PBPK model down to a tumor",
        include=["garden.py", "ladder_results.py", "adipose_sweep.py", "shape_divide.py", "tests/test_garden.py",
                 "figs/_web.py",
                 "figs/fig1_garden.py", "figs/fig2_time_constants.py", "figs/fig3_ladder.py",
                 "figs/fig4_lipophilic.py", "figs/fig5_edits.py"],
        steps=["ladder_results.py", "adipose_sweep.py", "shape_divide.py"],
        about="A 15-compartment PBPK garden for a drug and a tumor, cut down one edit at a time (arrange, divide, "
              "mass, prune, graft, shape) and judged on the grafted tumor response, for a linear and a saturating "
              "drug effect.",
    ),
    "03-mechanistic-multiverse": dict(
        title="Mechanistic multiverse analysis: an assumption switchboard for 48 tumor models",
        include=["multiverse.py", "run_multiverse.py", "seed_check.py", "tests/test_multiverse.py", "figs/_web.py",
                 "figs/fig1_overview.py", "figs/fig2_fits.py", "figs/fig3_robust.py", "figs/fig4_cutoff.py"],
        steps=["run_multiverse.py", "seed_check.py"],
        about="48 tumor growth-and-treatment models, one per configuration of an assumption switchboard, fitted to one "
              "synthetic xenograft experiment; the set that fits and which of its predictions are shared or split. "
              "Needs post 02's code (the drug input).",
    ),
}

README = """# {title}

{about}

Everything here is simulated; no experimental or proprietary data are used.

## Run

From the repository root:

    python run.py {short}

This runs {steps} (writing `results/`), then every script in `code/figs/`, each of which writes
one figure to `figures/`.

Tests: `python -m pytest posts/{name}/code/tests` (where present).
"""


def export(name, spec):
    src, dst = BLOG / name / "code", REPO / "posts" / name / "code"
    missing = [f for f in spec["include"] if not (src / f).exists()]
    if missing:
        sys.exit(f"{name}: missing {missing}")
    for f in spec["include"]:
        (dst / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / f, dst / f)
    readme = README.format(name=name, short=name[:2], steps=", ".join(f"`code/{s}`" for s in spec["steps"]),
                           title=spec["title"], about=spec["about"])
    (REPO / "posts" / name / "README.md").write_text(readme)
    print(f"{name}: {len(spec['include'])} files")


if __name__ == "__main__":
    for name, spec in POSTS.items():
        if len(sys.argv) == 1 or name.startswith(tuple(sys.argv[1:])):
            export(name, spec)
