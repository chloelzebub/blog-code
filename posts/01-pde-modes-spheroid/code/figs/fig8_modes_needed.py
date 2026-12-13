"""fig 8: modes needed for an unbiased fit against the earliest sample time; dots are fits, steps are the good-enough rule."""
import csv

import numpy as np

from _web import DASH, GRAY, INK, POST, RED, label, save, sketch, start
import twin_sweeps as ts  # noqa: E402


def main():
    rows = list(csv.DictReader(open(POST / "results" / "twin_modes_needed.csv")))
    fig, ax = start(height=3.4)
    style = {0.01: dict(color=INK, linestyle="-"), 0.05: dict(color=RED, linestyle=DASH)}
    tt = np.geomspace(0.002, 0.2, 300)
    for sigma in (0.01, 0.05):
        sub = [r for r in rows if abs(float(r["sigma"]) - sigma) < 1e-9]
        x = [float(r["t_min"]) for r in sub]; y = [float(r["M_needed"]) for r in sub]
        ax.plot(tt, [ts.rule_modes(v, sigma) for v in tt], lw=1.3, drawstyle="steps-post", **style[sigma])
        ax.plot(x, y, **sketch.hollow(style[sigma]["color"], ms=7))
        label(ax, f"{int(sigma * 100)}% noise", (0.0023, 3.2 if sigma == 0.01 else 2.0), style[sigma]["color"], dx=0)
    ax.set_xscale("log")
    ax.set_xticks([0.002, 0.01, 0.05, 0.2], ["0.002", "0.01", "0.05", "0.2"]); ax.minorticks_off()
    ax.set_xlabel("Earliest sample time (in units of R²/D)")
    ax.set_ylabel("Modes needed")
    label(ax, "open circles: fits\nsteps: good-enough rule", (0.2, 13), GRAY, dx=0, ha="right", italic=True)
    save(fig, "fig8_modes_needed")


if __name__ == "__main__":
    main()
