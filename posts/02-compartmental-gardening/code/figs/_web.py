"""shared setup for post 02 figures: figstyle web sizes with the sketch look, paths, inks.
Uses Chloe's figstyle (FIGSTYLE_PATH or ~/tools/figstyle/python) when it is there; the public repo
ships a stand-in under style/."""
import csv
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

POST = Path(__file__).resolve().parents[2]
sys.path.insert(0, os.environ.get("FIGSTYLE_PATH", str(Path.home() / "tools/figstyle/python")))
sys.path.insert(1, str(POST / "code"))

import figstyle  # noqa: E402
import figstyle_sketch as sketch  # noqa: E402

INK, RED, BLUE, GRAY = sketch.INK, sketch.RED, sketch.BLUE, sketch.GRAY
DASH, DOT, DASHDOT = (0, (5, 2.5)), (0, (1, 1.8)), (0, (6, 2, 1, 2))


def start(height, cols=1, wobble=True, **kw):
    sketch.use("web", wobble=wobble)
    return figstyle.figure("web", height=height, rows=1, cols=cols, **kw)


def label(ax, text, xy, color=INK, dx=4, dy=0, ha="left", va="center", size=-1, italic=False):
    return sketch.label(ax, text, xy, color=color, dx=dx, dy=dy, ha=ha, va=va, size=size, italic=italic)


def save(fig, name, panels=None):
    if panels is not None:
        figstyle.label_panels(panels)
    figstyle.save(fig, name, outdir=POST / "figures")


def read(name):
    with open(POST / "results" / name) as f:
        rows = list(csv.DictReader(f))
    return [{k: (float(v) if k not in ("label", "verb", "clearance") else v) for k, v in r.items()} for r in rows]
