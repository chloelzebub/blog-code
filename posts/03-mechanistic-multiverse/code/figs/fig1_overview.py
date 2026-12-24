"""fig 1: the mechanistic multiverse in eight steps (schematic; toy shapes, no model output). From _claude_sketches/rashomon_schematic.py (Dec 2).

Toy shapes only; no model or work data.
Pens: black = structure and the multiverse; red = members of the Rashomon set and their predictions;
blue = a second setting or a new measurement; pencil = ruled out or context. Highlighter once (step 3).
Stippling: step 3 = how well a region of parameter space fits the data; step 8 = share of the set.
"""
import os
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

sys.path.insert(0, os.environ.get("FIGSTYLE_PATH", str(Path.home() / "tools/figstyle/python")))
import figstyle
import figstyle_sketch as sketch

sketch.use("web")
import matplotlib as mpl
mpl.rcParams["axes.prop_cycle"] = mpl.cycler(color=[sketch.INK])  # line styles set by hand here
INK, RED, BLUE, GRAY, HL = sketch.INK, sketch.RED, sketch.BLUE, sketch.GRAY, sketch.HIGHLIGHT
TS = figstyle.label_size(-1)      # panel titles
LS = figstyle.label_size(-2)      # small in-panel labels
rng = np.random.default_rng(3)

fig = plt.figure(figsize=(6.4, 4.5))
W, H = 0.205, 0.30
XS = [0.025, 0.268, 0.511, 0.754]
Y1, Y2 = 0.585, 0.085


def panel(col, row, title, highlight=False):
    x = XS[col]
    y = Y1 if row == 0 else Y2
    ax = fig.add_axes([x, y, W, H])
    sketch.box(ax)
    t = fig.text(x, y + H + 0.018, title, fontsize=TS, ha="left", va="bottom")
    if highlight:
        t.set_bbox(dict(facecolor=HL, edgecolor="none", alpha=0.55, pad=1.5))
    return ax


def farrow(p0, p1, color=INK, rad=0.0, ls="-", lw=1.0):
    a = FancyArrowPatch(p0, p1, transform=fig.transFigure, arrowstyle="-|>", mutation_scale=9,
                        color=color, lw=lw, linestyle=ls, connectionstyle=f"arc3,rad={rad}")
    fig.patches.append(a)


# ---------- cube helpers (oblique projection) ----------
OX, OY = 0.42, 0.32


def proj(u, v, w):
    return u + OX * w, v + OY * w


def draw_cube(ax):
    P = {k: proj(*k) for k in [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]}
    edges = [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((1, 0, 0), (1, 1, 0)), ((0, 1, 0), (1, 1, 0)),
             ((0, 0, 1), (1, 0, 1)), ((0, 1, 1), (1, 1, 1)), ((1, 0, 1), (1, 1, 1)), ((0, 1, 1), (0, 0, 1)),
             ((1, 0, 0), (1, 0, 1)), ((0, 1, 0), (0, 1, 1)), ((1, 1, 0), (1, 1, 1)), ((0, 0, 0), (0, 0, 1))]
    hidden = {((0, 0, 1), (1, 0, 1)), ((0, 1, 1), (0, 0, 1)), ((0, 0, 0), (0, 0, 1))}
    for a, b in edges:
        hid = (a, b) in hidden
        ax.plot([P[a][0], P[b][0]], [P[a][1], P[b][1]], color=GRAY if hid else INK,
                lw=0.7 if hid else 1.0, ls=(0, (2, 2)) if hid else "-", zorder=2)
    ax.set_xlim(-0.12, 1 + OX + 0.12)
    ax.set_ylim(-0.12, 1 + OY + 0.12)


pts3 = rng.uniform(0.04, 0.96, size=(70, 3))


def in_set(u, v, w):
    return np.abs(v - (0.22 + 0.55 * u ** 2 + 0.12 * w)) < 0.11


# ---------- 1 assumption log: an atlas-like graph whose uncertain arrows become switches ----------
ax = panel(0, 0, "1  Switchboard")
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
N = {"a": (0.14, 0.86), "b": (0.45, 0.88), "c": (0.80, 0.80), "d": (0.28, 0.58), "e": (0.62, 0.60),
     "f": (0.88, 0.52)}
E = [("a", "b", "A"), ("b", "c", "A"), ("a", "d", "B"), ("d", "e", "B"), ("b", "e", "C"),
     ("e", "f", "A"), ("c", "f", "C")]
style = {"A": dict(color=INK, lw=1.1, ls="-"), "B": dict(color=INK, lw=1.0, ls=(0, (4, 2))),
         "C": dict(color=GRAY, lw=0.9, ls=(0, (4, 2)))}
for p, q, g in E:
    (x0, y0), (x1, y1) = N[p], N[q]
    ax.plot([x0, x1], [y0, y1], zorder=2, **style[g])
# the one arrow whose form is in question: red, with a switch knob at its midpoint
(x0, y0), (x1, y1) = N["d"], N["e"]
ax.plot([x0, x1], [y0, y1], color=RED, lw=1.3, zorder=3)
ax.plot([(x0 + x1) / 2], [(y0 + y1) / 2], marker="s", ms=4.5, mfc="white", mec=RED, mew=1.1, zorder=5)
for (x, y) in N.values():
    ax.plot([x], [y], **sketch.hollow(INK, ms=4.2), zorder=4)
# graded key, as in the atlas
for i, (g, txt) in enumerate([("A", "narrow range"), ("B", "wider range"), ("C", "switch on/off")]):
    yy = 0.33 - i * 0.11
    ax.text(0.06, yy, g, fontsize=LS, va="center", color=GRAY if g == "C" else INK, weight="medium")
    ax.plot([0.15, 0.29], [yy, yy], color=GRAY if g == "C" else INK, lw=2.4, solid_capstyle="butt")
    ax.text(0.33, yy, txt, fontsize=LS - 1, va="center", style="italic", color=GRAY)
# ---------- 2 multiverse ----------
ax = panel(1, 0, "2  Multiverse")
draw_cube(ax)
x, y = proj(*pts3.T)
ax.plot(x, y, **sketch.hollow(INK, ms=3.2), zorder=3)

# ---------- 3 data filter ----------
ax = panel(2, 0, "3  Data filter", highlight=True)
draw_cube(ax)
# stippled curved slab: density = fit quality (best at the slab's mid-surface)
cand = rng.uniform(0, 1, size=(26000, 3))
u, v, w = cand.T
d = np.abs(v - (0.22 + 0.55 * u ** 2 + 0.12 * w))
keep = (d < 0.11) & (rng.uniform(size=len(u)) < 0.55 * np.clip(1 - d / 0.11, 0, 1) ** 1.5)
sx, sy = proj(*cand[keep].T)
sc = ax.scatter(sx, sy, s=0.35, color=INK, alpha=0.8, lw=0, zorder=1); sc.set_sketch_params(None)
inside = in_set(*pts3.T)
x, y = proj(*pts3.T)
ax.plot(x[~inside], y[~inside], **sketch.hollow(GRAY, ms=3.2), zorder=3)
ax.plot(x[inside], y[inside], marker="o", ms=3.4, mfc=RED, mec=RED, ls="none", zorder=4)

# ---------- 4 rashomon set: predictions of every member ----------
ax = panel(3, 0, "4  Rashomon set")
t = np.linspace(0, 10, 200)
td = np.linspace(0.3, 3.6, 7)
members = list(np.linspace(-0.05, 0.16, 14) + rng.normal(0, 0.006, 14))


def curve(m, tt):
    """log10 concentration: all members share the early decline, then part ways after the data end."""
    sp = np.log1p(np.exp(2.0 * (tt - 4.2))) / 2.0
    return -0.22 * tt - m * sp ** 1.4


for m in members:
    ax.plot(t, curve(m, t), color=RED, lw=0.8, alpha=0.75)
ref = 0.05
ax.plot(td, curve(ref, td) + rng.normal(0, 0.03, td.size), **sketch.hollow(INK, ms=3.6), zorder=5)
ax.axvline(4.0, color=GRAY, lw=0.6, ls=(0, (2, 2)))
ax.text(4.3, 0.15, "data end", fontsize=LS, color=GRAY, va="center")
ax.text(0.4, -3.3, "same fit,\nnew questions", fontsize=LS, color=RED, ha="left", va="center")
ax.set_xlim(0, 10); ax.set_ylim(-4.0, 0.35)

# ---------- 5 robust or fragile ----------
ax = panel(3, 1, "5  Shared or split")
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
for yy, lab in [(0.70, "Q1"), (0.30, "Q2")]:
    ax.plot([0.18, 0.95], [yy, yy], color=INK, lw=0.8)
    ax.text(0.06, yy, lab, fontsize=LS, va="center")
q1 = rng.normal(0.62, 0.022, 12)
ax.plot(q1, np.full(12, 0.70), marker="|", ms=8, mew=1.2, color=RED, ls="none")
ax.text(0.62, 0.84, "all agree", fontsize=LS, ha="center", color=RED)
q2a = rng.normal(0.36, 0.035, 6); q2b = rng.normal(0.80, 0.035, 6)
ax.plot(q2a, np.full(6, 0.30), marker="|", ms=8, mew=1.2, color=RED, ls="none")
ax.plot(q2b, np.full(6, 0.30), marker="|", ms=8, mew=1.2, color=BLUE, ls="none")
ax.text(0.58, 0.12, "split by a switch", fontsize=LS, ha="center", color=INK)

# ---------- 6 measure next ----------
ax = panel(2, 1, "6  Measure next")
tn = 7.0
newy = curve(ref, tn)
for m in members:
    ok = abs(curve(m, tn) - newy) < 0.16
    ax.plot(t, curve(m, t), color=RED if ok else GRAY, lw=0.8 if ok else 0.6, alpha=0.8 if ok else 0.5,
            zorder=3 if ok else 2)
ax.errorbar([tn], [newy], yerr=0.12, fmt="o", ms=4.2, mfc="white", mec=BLUE, ecolor=BLUE, elinewidth=1.0,
            capsize=2, zorder=6)
ax.text(9.7, -0.3, "new point", fontsize=LS, color=BLUE, ha="right", va="center")
sketch.ink_arrow(ax, (8.4, -0.55), (tn + 0.15, newy + 0.2), color=BLUE, curve=-0.25, lw=0.9, head=7)
ax.set_xlim(0, 10); ax.set_ylim(-4.0, 0.35)

# ---------- 7 rank switches ----------
ax = panel(1, 1, "7  Rank switches")
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
spread = [0.42, 0.26, 0.11, 0.04]
names = ["switch 3", "switch 1", "switch 4", "switch 2"]
for i, (s, n) in enumerate(zip(spread, names)):
    yy = 0.80 - i * 0.20
    ax.add_patch(Rectangle((0.52, yy - 0.06), s, 0.12, fill=False, ec=INK, lw=0.9, hatch="////"))
    ax.text(0.05, yy, n, fontsize=LS, va="center")

# ---------- 8 honest range ----------
ax = panel(0, 1, "8  Honest range")
curves = np.array([curve(m, t) for m in members])
lo, hi = curves.min(0), curves.max(0)
med = np.median(curves, 0)


def share(px, py):
    # stipple density = share of set members whose curve lies above py at px (a quantile picture)
    c = np.array([np.interp(px, t, cc) for cc in curves])
    f = (c >= py).mean(0)
    return 0.08 + 0.75 * (1 - 2 * np.abs(f - 0.5))


sketch.stipple_fill(ax, t, lo, hi, density=share, n=20000, size=0.35, seed=4)
ax.plot(t, med, color=RED, lw=1.2)
ax.text(0.4, -2.3, "range with\nnamed drivers", fontsize=LS, ha="left", va="top")
ax.text(0.4, -3.55, "drivers: switches 3, 1", fontsize=LS - 1, style="italic", color=GRAY, ha="left")
ax.set_xlim(0, 10); ax.set_ylim(-4.0, 0.35)

# ---------- arrows ----------
mid1 = Y1 + H / 2
mid2 = Y2 + H / 2
for c in range(3):
    farrow((XS[c] + W + 0.008, mid1), (XS[c + 1] - 0.008, mid1))
    farrow((XS[c + 1] - 0.008, mid2), (XS[c] + W + 0.008, mid2))
farrow((XS[3] + W + 0.012, Y1 + 0.03), (XS[3] + W + 0.012, Y2 + H - 0.01))
# feedback: new data tightens the filter
farrow((XS[2] + W - 0.03, Y2 + H + 0.06), (XS[2] + W - 0.03, Y1 - 0.01), color=RED, ls=(0, (3, 2)), lw=1.0)
fig.text(XS[2] + W - 0.015, (Y2 + H + Y1) / 2 + 0.03, "new data tightens\nthe filter", fontsize=LS,
         color=RED, style="italic", ha="left", va="center")

# row labels
fig.text(0.5, 0.975, "Build the set", fontsize=TS, ha="center", color=GRAY)
fig.text(0.5, 0.025, "What it answers", fontsize=TS, ha="center", color=GRAY)

OUT = Path(__file__).resolve().parents[2] / "figures"
OUT.mkdir(exist_ok=True)
fig.savefig(OUT / "fig1_overview.pdf")
fig.savefig(OUT / "fig1_overview.png", dpi=200)
print("ok")
