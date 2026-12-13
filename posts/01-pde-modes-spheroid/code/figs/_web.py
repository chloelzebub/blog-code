"""shared setup for post 01 figures: figstyle web sizes with the sketch look, paths, inks."""
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

POST = Path(__file__).resolve().parents[2]
sys.path.insert(0, os.environ.get("FIGSTYLE_PATH", str(Path.home() / "tools/figstyle/python")))
for sub in ("twin", "partA", "partB"):
    sys.path.insert(0, str(POST / "code" / sub))

import figstyle  # noqa: E402
import figstyle_sketch as sketch  # noqa: E402

INK, RED, GRAY = sketch.INK, sketch.RED, sketch.GRAY
DOT, DASH, DASHDOT = (0, (1, 1.8)), (0, (5, 2.5)), (0, (6, 2, 1, 2))
C = dict(black=INK, blue=figstyle.OKABE_ITO["blue"], verm=RED, gray=GRAY, light="#BBBBBB")
# each molecule keeps one ink and one line style in every figure
MOLECULE_STYLE = {
    "oxygen": dict(color=INK, linestyle=DOT),
    "doxorubicin, free": dict(color=RED, linestyle=DASH),
    "doxorubicin": dict(color=RED, linestyle="-"),
    "IgG": dict(color=INK, linestyle=DASHDOT),
    "paclitaxel": dict(color=INK, linestyle="-"),
}
MOLECULE_COLOR = {k: v["color"] for k, v in MOLECULE_STYLE.items()}


def start(height, cols=1, wobble=True, **kw):
    sketch.use("web", wobble=wobble)
    return figstyle.figure("web", height=height, rows=1, cols=cols, **kw)


def label(ax, text, xy, color=INK, dx=4, dy=0, ha="left", va="center", size=-1, italic=False):
    return sketch.label(ax, text, xy, color=color, dx=dx, dy=dy, ha=ha, va=va, size=size, italic=italic)


def save(fig, name, panels=None):
    if panels is not None:
        figstyle.label_panels(panels)
    figstyle.save(fig, name, outdir=POST / "figures")
