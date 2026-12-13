"""box figure: what each sampling design can identify (relative standard errors)."""
import csv

import numpy as np

from _web import INK, POST, RED, label, save, sketch, start


def main():
    rows = list(csv.DictReader(open(POST / "results" / "twin_scale_identifiability.csv")))
    fig, ax = start(height=3.0)
    names = [f"{r['depths'].replace('center and r = 0.5', 'center + half radius')}\n{r['units']} units" for r in rows]
    y = np.arange(len(rows))
    lam = np.array([100 * float(r["rel_se_lam1"]) for r in rows])
    kd = np.array([100 * float(r["rel_se_k_over_D"]) for r in rows])
    ax.hlines(y, np.minimum(lam, kd), np.maximum(lam, kd), color=INK, linewidth=0.8, linestyles=(0, (1, 1.8)))
    ax.plot(lam, y, **sketch.hollow(INK, ms=8)); ax.plot(kd, y, **sketch.hollow(RED, ms=8))
    label(ax, "decay rate", (lam[1], 1), INK, dx=0, dy=12, ha="center")
    label(ax, "k/D", (kd[1], 1), RED, dx=0, dy=12, ha="center")
    ax.set_yticks(y, names); ax.invert_yaxis()
    ax.set_xscale("log"); ax.set_xlim(1, 100); ax.set_xticks([1, 3, 10, 30, 100], ["1", "3", "10", "30", "100"])
    ax.minorticks_off()
    ax.set_xlabel("Relative standard error (%)")
    save(fig, "figbox_identifiability")


if __name__ == "__main__":
    main()
