"""fig 4: massing muscle, skin and adipose when adipose is slower than the others. (A) tumor
concentration after one dose, full garden and six compartments, for adipose Kp = 200, with the EC50
of the saturating effect marked; (B) across adipose Kp, the error of the six-compartment garden in
the tumor curve and in day-21 tumor weight for a linear and a saturating drug effect.

run: python code/figs/fig4_lipophilic.py    writes figures/fig4_lipophilic.*  (reads results/adipose_sweep.csv)
"""
import numpy as np

from _web import INK, RED, GRAY, DASH, DOT, start, save, read, label, figstyle
import adipose_sweep as A
import ladder_results as L


def main():
    rows = read("adipose_sweep.csv")
    full, six = A.gardens(200)
    th = np.linspace(0.02, 24, 600)
    cf, c6 = L.curve(full, t=th * 60), L.curve(six, t=th * 60)
    fig, (a, b) = start(2.9, cols=2)
    a.semilogy(th, cf, color=INK, lw=1.3)
    a.semilogy(th, c6, color=RED, ls=DASH, lw=1.3)
    figstyle.reference_line(a, y=L.EMAX["ec50"])
    label(a, "EC50", (23.5, L.EMAX["ec50"]), color=GRAY, dx=0, dy=7, ha="right", size=-2)
    i = np.searchsorted(th, 12)
    label(a, "full garden", (th[i], cf[i]), color=INK, dx=0, dy=-10, size=-2)
    label(a, "six compartments", (th[i], c6[i]), color=RED, dx=0, dy=11, size=-2)
    a.set_xlabel("Hours after one dose"); a.set_ylabel("Tumor concentration (µg/mL)")
    a.set_xlim(0, 24); a.set_ylim(0.03, 20)

    kp = np.array([r["kp_adipose"] for r in rows])
    series = [("tumor curve, worst point", [100 * (r["worst_fold"] - 1) for r in rows], GRAY, DOT, "white"),
              ("weight, saturating effect", [100 * abs(r["w21_emax_rel"]) for r in rows], RED, "-", RED),
              ("weight, linear effect", [100 * abs(r["w21_linear_rel"]) for r in rows], INK, DASH, "white")]
    for name, v, col, ls, mfc in series:
        b.plot(kp, np.maximum(v, 0.02), marker="o", ms=4.5, color=col, mfc=mfc, mec=col, lw=1.0, ls=ls)
    label(b, "tumor curve, worst point", (kp[-1], series[0][1][-1]), color=GRAY, dx=0, dy=10, ha="right", size=-2)
    label(b, "day-21 weight,\nsaturating effect", (kp[-1], series[1][1][-1]), color=RED, dx=0, dy=-17, ha="right", size=-2)
    label(b, "day-21 weight, linear effect", (kp[-1], series[2][1][-1]), color=INK, dx=0, dy=9, ha="right", size=-2)
    b.set_yscale("log"); b.set_ylim(0.01, 3000)
    b.set_xlabel("Adipose Kp"); b.set_ylabel("Error, six against full (%)")
    save(fig, "fig4_lipophilic", panels=[a, b])


if __name__ == "__main__":
    main()
