"""fig 3: the good-enough rule. error of M modes over time; hollow dots where the rule says the error reaches eps."""
import numpy as np

from _web import DASH, DOT, DASHDOT, INK, RED, GRAY, figstyle, label, save, sketch, start
import twin_fit as tf  # noqa: E402

D, K, EPS = 1.0, 4.0, 1e-3
STYLE = {1: dict(color=RED, linestyle="-"), 2: dict(color=INK, linestyle=DOT),
         3: dict(color=INK, linestyle=DASH), 10: dict(color=INK, linestyle="-")}


def main():
    fig, ax = start(height=3.3)
    t = np.geomspace(1e-3, 1.0, 400)
    rr = np.linspace(0, 1, 101)
    full = tf.modal(t, rr, D, K, 400)
    for M in (10, 3, 2, 1):
        err = np.abs(tf.modal(t, rr, D, K, M) - full).max(axis=0)
        ax.plot(t, err, lw=1.5, **STYLE[M])
        t_rule = np.log(1 / EPS) / ((M + 1) ** 2 * np.pi ** 2 + K)
        ax.plot([t_rule], [EPS], zorder=5, **sketch.hollow(STYLE[M]["color"], ms=7))
        level, side = {10: (1e-5, "right"), 3: (1e-6, "left"), 2: (1e-4, "right"), 1: (1e-6, "right")}[M]
        j = np.argmin(np.abs(err - level))
        label(ax, f"{M} mode" + ("s" if M > 1 else ""), (t[j], err[j]), STYLE[M]["color"],
              dx=6 if side == "right" else -6, ha="left" if side == "right" else "right")
    figstyle.reference_line(ax, y=EPS)
    label(ax, r"accuracy $10^{-3}$", (1.1e-3, EPS), GRAY, dy=-9, dx=0)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(1e-7, 3)
    ax.set_xlabel("Time (in units of R²/D)"); ax.set_ylabel("Largest error over the ball")
    save(fig, "fig3_good_enough")


if __name__ == "__main__":
    main()
