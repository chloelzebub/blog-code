"""Stand-in for Chloe's figstyle package, so the blog code runs without it.

The figure scripts import `figstyle` and `figstyle_sketch`. On Chloe's machine the real
package (~/tools/figstyle/python, or FIGSTYLE_PATH) is found first. Anywhere else, these
two files supply the same calls with a close approximation of the look: Montserrat if it
is installed, Okabe-Ito colors, no top or right spines, PDF and PNG output.
"""
from __future__ import annotations

import os
import string
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from matplotlib import font_manager

OKABE_ITO = {
    "black": "#000000", "orange": "#E69F00", "skyblue": "#56B4E9", "sky_blue": "#56B4E9",
    "green": "#009E73", "yellow": "#F0E442", "blue": "#0072B2", "vermillion": "#D55E00",
    "purple": "#CC79A7",
}
WIDTHS = {"single": 3.5, "double": 7.0, "web": 6.4}
_BASE = {"size": 9.0}


def _font():
    """Montserrat if matplotlib can find it (system fonts, or files in style/fonts/)."""
    for d in (Path(__file__).resolve().parent / "fonts", Path(os.environ.get("BLOG_FONTS", "fonts"))):
        if d.is_dir():
            for f in d.glob("*.ttf"):
                font_manager.fontManager.addfont(str(f))
    names = {f.name for f in font_manager.fontManager.ttflist}
    return "Montserrat" if "Montserrat" in names else "DejaVu Sans"


def use(size=9.0):
    _BASE["size"] = size
    matplotlib.rcParams.update({
        "font.family": _font(),
        "font.size": size,
        "axes.labelsize": size,
        "axes.titlesize": size,
        "xtick.labelsize": size - 1,
        "ytick.labelsize": size - 1,
        "legend.fontsize": size - 1,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.7,
        "xtick.major.width": 0.7,
        "ytick.major.width": 0.7,
        "lines.linewidth": 1.2,
        "axes.prop_cycle": matplotlib.cycler(color=[OKABE_ITO[k] for k in
                                                    ("black", "vermillion", "blue", "green", "orange", "purple")]),
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.04,
        "pdf.fonttype": 42,
        "mathtext.fontset": "dejavusans",
    })


def label_size(step=0):
    return _BASE["size"] + step


def figure(kind="web", height=2.6, rows=1, cols=1, **kw):
    fig, axes = plt.subplots(rows, cols, figsize=(WIDTHS.get(kind, kind if isinstance(kind, float) else 6.4), height),
                             constrained_layout=True, **kw)
    return fig, axes


def label_panels(axes, size=None):
    for ax, letter in zip(axes, string.ascii_uppercase):
        ax.text(-0.02, 1.04, letter, transform=ax.transAxes, fontsize=size or label_size(1),
                fontweight="bold", ha="right", va="bottom")


def reference_line(ax, x=None, y=None, color="#888888"):
    kw = dict(color=color, lw=0.6, ls=(0, (2, 2)), zorder=0)
    if x is not None:
        ax.axvline(x, **kw)
    if y is not None:
        ax.axhline(y, **kw)


def save(fig, name, outdir="figures"):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(outdir / f"{name}.pdf")
    fig.savefig(outdir / f"{name}.png", dpi=200)
    plt.close(fig)
    print("wrote", outdir / name)
