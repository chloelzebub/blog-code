"""fig 6: pulse dosing. (A) paclitaxel at the center for 1, 6, 24 h pulses, with the 24 h exposure stippled;
(B) peak at center vs pulse length."""
import csv

import numpy as np

from _web import DASH, DOT, INK, MOLECULE_STYLE, POST, RED, label, save, sketch, start
import pulses as pb  # noqa: E402

H = 3600.0


def main():
    fig, (a, b) = start(height=3.1, cols=2)
    P = pb.Pulse("paclitaxel")
    t = np.linspace(0, 72 * H, 1500)
    y24 = P.pulse(t, 24 * H)
    sketch.stipple_fill(a, t / H, 0, y24, density=0.22, n=30000, size=0.45, seed=6)
    for Tp, st in ((1, dict(color=INK, linestyle=DOT)), (6, dict(color=INK, linestyle=DASH)), (24, dict(color=RED, linestyle="-"))):
        y = P.pulse(t, Tp * H)
        a.plot(t / H, y, lw=1.6, **st)
        i = np.argmax(y)
        lab = label(a, f"{Tp} h", (t[i] / H, y[i]), st["color"], dy=8, dx=2)
        lab.set_bbox(dict(fc="white", ec="none", pad=0.6))
    label(a, "stippled: exposure,\n24 h pulse", (44, 0.55), INK, dx=0, size=-2, italic=True)
    a.set_xticks([0, 24, 48, 72]); a.set_ylim(0, 1.03)
    a.set_xlabel("Time (h)"); a.set_ylabel("Paclitaxel at center\n(fraction of continuous level)")

    rows = list(csv.DictReader(open(POST / "results" / "partB_pulses.csv")))
    spots = {"doxorubicin, free": (0.2, "dox, free", (4, -11)), "doxorubicin": (2.0, "dox, total", (-8, 0)),
             "IgG": (30, "IgG", (4, -12)), "paclitaxel": (12, "paclitaxel", (6, 0))}
    for name, (x, text, off) in spots.items():
        sub = [r for r in rows if r["molecule"] == name]
        tp = np.array([float(r["Tp_h"]) for r in sub]); pk = np.array([float(r["peak"]) for r in sub])
        st = MOLECULE_STYLE[name]
        b.plot(tp, pk, lw=1.6, **st)
        yv = np.interp(np.log(x), np.log(tp), pk)
        label(b, text, (x, yv), st["color"], dx=off[0], dy=off[1], ha="right" if off[0] < 0 else "left")
    b.set_xscale("log"); b.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"]); b.minorticks_off()
    b.set_ylim(0, 1.03)
    b.set_xlabel("Pulse length (h)"); b.set_ylabel("Peak at center\n(fraction of continuous level)")
    save(fig, "fig6_pulses", panels=[a, b])


if __name__ == "__main__":
    main()
