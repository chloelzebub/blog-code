"""fig 5: free concentration at the center at steady state against spheroid radius."""
import csv

import numpy as np

from _web import GRAY, MOLECULE_STYLE, POST, figstyle, label, save, start


def main():
    rows = list(csv.DictReader(open(POST / "results" / "partA_radius_sweep.csv")))
    fig, ax = start(height=3.2)
    for name, text, k, dy in (("oxygen", "oxygen", 9, 10), ("IgG", "IgG", 4, 10),
                              ("paclitaxel", "doxorubicin and paclitaxel\n(no uptake)", 10, -22)):
        sub = [r for r in rows if r["molecule"] == name]
        x = np.array([float(r["R_um"]) for r in sub]); y = np.array([float(r["free_center_ss"]) for r in sub])
        st = dict(MOLECULE_STYLE[name]) if name != "paclitaxel" else dict(color=GRAY, linestyle="-")
        ax.plot(x, y, lw=1.7, **st)
        label(ax, text, (x[k], y[k]), st["color"], dy=dy)
    figstyle.reference_line(ax, x=233)
    label(ax, "oxygen runs out\npast 233 µm", (233, 0.55), GRAY, dx=6, italic=True)
    ax.set_ylim(-0.03, 1.08); ax.set_xlim(50, 400)
    ax.set_xlabel("Spheroid radius (µm)"); ax.set_ylabel("Free concentration at center\n(fraction of bath)")
    save(fig, "fig5_core_radius")


if __name__ == "__main__":
    main()
