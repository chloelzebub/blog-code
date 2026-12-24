"""fig 2: each compartment's time constant tau = V Kp / Q sorts the garden into fast (pruned into
blood), slow (massed) and kept. Illustrative garden (garden.full_garden).

run: python code/figs/fig2_time_constants.py    writes figures/fig2_time_constants.*
"""
import numpy as np

from _web import INK, RED, GRAY, start, save, figstyle
import garden as G

PRUNED = {"venous", "arterial", "lung", "heart", "brain", "rest", "kidney", "bone"}
MASSED = {"muscle", "skin", "adipose"}
PORTAL = {"gut", "spleen"}


def main():
    g = G.full_garden()
    taus = {n: g.tau(n) for n in g.nodes}
    fig, ax = start(2.4)
    fs = figstyle.label_size(-2)
    order = sorted(taus, key=taus.get)
    ax.axvspan(0.01, 2.0, color=GRAY, alpha=0.12, lw=0)
    ax.text(0.012, 1.12, "fast: prune into blood", fontsize=fs, color=GRAY, va="bottom")
    for i, n in enumerate(order):
        t = taus[n]
        col = RED if n == "tumor" else (GRAY if n in PRUNED else INK)
        y = 0.25 + 0.75 * (i % 4) / 3
        mfc = col if n in MASSED | PORTAL | {"tumor", "liver"} else "white"
        ax.plot([t], [y], marker="o", ms=6, mfc=mfc, mec=col, ls="none", zorder=3)
        ax.plot([t, t], [0, y - 0.05], color=col, lw=0.5, zorder=1)
        ax.annotate(n, (t, y), xytext=(0, 6), textcoords="offset points", ha="center", fontsize=fs, color=col)
    lo, hi = min(taus[n] for n in MASSED), max(taus[n] for n in MASSED)
    ax.plot([lo, hi], [1.32, 1.32], color=INK, lw=1.0)
    ax.text(np.sqrt(lo * hi), 1.36, r"mass: similar $\tau$", fontsize=fs, ha="center", va="bottom")
    ax.set_xscale("log"); ax.set_xlim(0.01, 60); ax.set_ylim(0, 1.6)
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel(r"Time constant $\tau = V K_p / Q$ (min)")
    save(fig, "fig2_time_constants")


if __name__ == "__main__":
    main()
