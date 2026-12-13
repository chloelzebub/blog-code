"""Stand-in for Chloe's figstyle_sketch: ink colors, hollow markers, stippling, labels.

The real module gives an archaic science-book look (ink lines, stippling). This one keeps the
same calls and a lighter version of the look, so the scripts run anywhere.
"""
from __future__ import annotations

import numpy as np
import matplotlib
from matplotlib.patches import FancyArrowPatch

import figstyle

INK = "#1C1C1C"
RED = "#C0392B"
BLUE = "#2B6CB0"
GRAY = "#8A8A8A"
HIGHLIGHT = "#F6E27A"
LINESTYLES = ["-", (0, (5, 2.5)), (0, (1, 1.8)), (0, (6, 2, 1, 2))]


def use(kind="web", wobble=True):
    figstyle.use(size=11.0 if kind == "web" else 9.0)
    matplotlib.rcParams["axes.prop_cycle"] = matplotlib.cycler(color=[INK, RED, BLUE, GRAY])
    matplotlib.rcParams["path.sketch"] = (0.5, 80.0, 1.5) if wobble else None


def hollow(color=INK, ms=5):
    return dict(marker="o", ms=ms, mfc="white", mec=color, mew=1.0, ls="none")


def box(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True); s.set_linewidth(0.8); s.set_color(INK)


def label(ax, text, xy, color=INK, dx=4, dy=0, ha="left", va="center", size=-1, italic=False):
    return ax.annotate(text, xy, xytext=(dx, dy), textcoords="offset points", color=color, ha=ha, va=va,
                       fontsize=figstyle.label_size(size), style="italic" if italic else "normal")


def ink_arrow(ax, p0, p1, color=INK, curve=0.0, lw=1.0, head=8):
    a = FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=head, color=color, lw=lw,
                        connectionstyle=f"arc3,rad={curve}")
    ax.add_patch(a)
    return a


def stipple_fill(ax, x, lo, hi, density=0.3, n=20000, size=0.4, seed=0, color=INK):
    """dots between lo(x) and hi(x); density is a number or a function (px, py) -> probability."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    lo = np.broadcast_to(np.asarray(lo, float), x.shape)
    hi = np.broadcast_to(np.asarray(hi, float), x.shape)
    px = rng.uniform(x.min(), x.max(), n)
    ylo, yhi = np.interp(px, x, lo), np.interp(px, x, hi)
    py = ylo + rng.uniform(size=n) * (yhi - ylo)
    p = density(px, py) if callable(density) else np.full(n, float(density))
    keep = rng.uniform(size=n) < p
    sc = ax.scatter(px[keep], py[keep], s=size, color=color, lw=0, zorder=1)
    sc.set_sketch_params(None)
    return sc
