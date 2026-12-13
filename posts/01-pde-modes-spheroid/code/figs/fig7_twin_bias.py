"""fig 7: twin experiment. fitted k over true k, early vs late sampling, for 1, 2, 3, 10 modes and the grid."""
import csv

import numpy as np

from _web import INK, POST, RED, figstyle, label, save, sketch, start

ORDER = ["1 mode", "2 modes", "3 modes", "10 modes", "grid N=50"]
NAMES = ["1", "2", "3", "10", "grid"]


def main():
    rows = list(csv.DictReader(open(POST / "results" / "twin_results.csv")))
    fig, ax = start(height=3.4)
    inks = {"early": RED, "late": INK}
    for j, design in enumerate(("early", "late")):
        for i, m in enumerate(ORDER):
            ks = np.array([float(r["k_hat"]) for r in rows if r["design"] == design and r["model"] == m]) / 4.0
            x = i + (j - 0.5) * 0.28 + np.random.default_rng(i + 10 * j).uniform(-0.04, 0.04, len(ks))
            ax.plot(x, ks, **sketch.hollow(inks[design], ms=4.5))
    figstyle.reference_line(ax, y=1)
    label(ax, "early samples", (0.1, 26), inks["early"], dx=8)
    label(ax, "late samples", (0.55, 0.72), inks["late"], dx=0)
    ax.set_yscale("log"); ax.set_ylim(0.5, 40)
    ax.set_yticks([0.5, 1, 2, 5, 10, 20], ["0.5", "1", "2", "5", "10", "20"]); ax.minorticks_off()
    ax.set_xticks(range(len(ORDER)), NAMES)
    ax.set_xlabel("Model fitted (number of modes, or the full grid)")
    ax.set_ylabel("Fitted k / true k")
    save(fig, "fig7_twin_bias")


if __name__ == "__main__":
    main()
