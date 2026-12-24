"""fig 2: every structure's best fit against the data, continued past the end of the data.
Red: structures in the set (chi2 within CUT of the best); gray: ruled out.

run: python code/figs/fig2_fits.py    writes figures/fig2_fits.*   (reads results/fits.csv, data.csv)
"""
import json

import numpy as np

from _web import INK, RED, GRAY, CUT, start, save, read, label, figstyle
import multiverse as MV


def main():
    fits = read("fits.csv")
    data = read("data.csv")
    best = min(f["chi2"] for f in fits)
    t = MV.T_OUT[MV.T_OUT <= 28]
    fig, (a, b) = start(2.9, cols=2, sharey=True)
    for f in sorted(fits, key=lambda f: -f["chi2"]):
        s = MV.Structure(f["growth"], f["effect"], int(f["transit"]), bool(int(f["resist"])))
        th = np.array(list(json.loads(f["params"]).values()))
        keep = f["chi2"] <= best + CUT
        col, lw, al, z = (RED, 0.9, 0.8, 3) if keep else (GRAY, 0.6, 0.45, 2)
        _, vc = MV.simulate(s, th, doses=(), t_out=t)
        _, vt = MV.simulate(s, th, doses=MV.schedule(), t_out=t)
        a.plot(t, vc[0], color=col, lw=lw, alpha=al, zorder=z)
        b.plot(t, vt[0], color=col, lw=lw, alpha=al, zorder=z)
    day = np.array([d["day"] for d in data])
    a.plot(day, [d["control"] for d in data], **MV_marker(), zorder=5)
    b.plot(day, [d["treated"] for d in data], **MV_marker(), zorder=5)
    for ax, title in ((a, "No drug"), (b, "Five daily doses")):
        figstyle.reference_line(ax, x=14)
        ax.set_yscale("log"); ax.set_xlim(0, 28); ax.set_ylim(50, 3e4)
        ax.set_xlabel("Day"); ax.set_title(title, loc="left", fontsize=figstyle.label_size(-1))
    a.set_ylabel("Tumor volume (mm³)")
    label(a, "data end", (14, 4e4 / 1.6), color=GRAY, dx=3, size=-2)
    label(a, "in the set", (27.5, 5200), color=RED, dx=0, dy=7, ha="right", size=-2)
    label(a, "ruled out", (21, 1.2e4), color=GRAY, dx=-4, dy=4, ha="right", size=-2)
    for d in MV.DOSE_DAYS:
        b.plot([d, d], [50, 62], color=INK, lw=0.8)
    save(fig, "fig2_fits", panels=[a, b])


def MV_marker():
    return dict(marker="o", ms=4.5, mfc="white", mec=INK, mew=1.0, ls="none")


if __name__ == "__main__":
    main()
