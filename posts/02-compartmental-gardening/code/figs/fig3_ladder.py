"""fig 3: (A) tumor concentration after one dose in the full garden and in gardens of four and three
compartments: the curves differ early and enclose the same area; (B) along the reduction ladder, the
error in the tumor's peak and in day-21 tumor weight for a linear and a saturating drug effect.

run: python code/figs/fig3_ladder.py    writes figures/fig3_ladder.*   (reads results/ladder.csv)
"""
import numpy as np

from _web import INK, RED, BLUE, GRAY, DASH, DOT, DASHDOT, start, save, read, label, figstyle
import garden as G


def main():
    rows = read("ladder.csv")
    lad_c, lad_n = G.ladder(True), G.ladder(False)
    curves = [("full (15)", G.full_garden(), INK, "-"), ("4", lad_c[-2][2], BLUE, DOT),
              ("3", lad_c[-1][2], RED, DASH), ("3, clearance\ncarried over", lad_n[-1][2], GRAY, DASHDOT)]
    fig, (a, b) = start(2.9, cols=2)
    t = np.geomspace(0.3, 600, 400)
    for name, g, col, ls in curves:
        C = G.conc_fn(g, "tumor")
        c = np.array([C(x) for x in t])
        a.loglog(t, c, color=col, ls=ls, lw=1.3)
        i, dx, dy, ha = {"full (15)": (250, 4, 8, "left"), "4": (55, -3, 9, "right"), "3": (120, 0, -11, "center"),
                         "3, clearance\ncarried over": (285, -8, -8, "right")}[name]
        label(a, name, (t[i], c[i]), color=col, dx=dx, dy=dy, ha=ha, size=-2)
    a.set_xlabel("Minutes after one dose"); a.set_ylabel("Tumor concentration (µg/mL)")
    a.set_xlim(0.3, 600); a.set_ylim(0.01, 30)

    conv = [r for r in rows if r["clearance"] == "converted" and r["step"] > 0]
    n = np.array([r["compartments"] for r in conv])
    floor = 2e-3
    series = [("peak concentration", [100 * abs(r["tumor_peak_ratio"] - 1) for r in conv], GRAY, DOT, "white"),
              ("weight, saturating effect", [100 * abs(r["w21_emax_rel"]) for r in conv], RED, "-", RED),
              ("weight, linear effect", [100 * abs(r["w21_linear_rel"]) for r in conv], INK, DASH, "white")]
    for name, v, col, ls, mfc in series:
        v = np.maximum(np.array(v), floor)
        b.plot(n, v, marker="o", ms=4.5, color=col, mfc=mfc, mec=col, lw=1.0, ls=ls)
    label(b, "peak", (n[1], series[0][1][1]), color=GRAY, dx=0, dy=9, ha="center", size=-2)
    label(b, "day-21 weight,\nsaturating effect", (n[-2], series[1][1][-2]), color=RED, dx=-6, dy=-4, ha="right", size=-2)
    label(b, "day-21 weight, linear effect", (n[5], floor), color=INK, dx=0, dy=-11, ha="center", size=-2)
    figstyle.reference_line(b, y=5)
    label(b, "5%", (15.3, 5), color=GRAY, dx=0, dy=6, ha="left", size=-2)
    b.set_yscale("log"); b.set_ylim(5e-4, 60); b.set_xlim(15.5, 2.5)
    b.set_xticks([15, 12, 9, 6, 3])
    b.set_xlabel("Compartments left"); b.set_ylabel("Error against full garden (%)")
    save(fig, "fig3_ladder", panels=[a, b])


if __name__ == "__main__":
    main()
