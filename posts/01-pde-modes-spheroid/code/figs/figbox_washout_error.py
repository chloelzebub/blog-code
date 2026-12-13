"""box figure: the truncation error resets when the bath switches (paclitaxel, 6 h pulse)."""
import numpy as np

from _web import DASH, GRAY, INK, RED, figstyle, label, save, start
import pulses as pb  # noqa: E402

H = 3600.0


def main():
    fig, ax = start(height=3.0)
    full = pb.Pulse("paclitaxel")
    t = np.linspace(1, 24 * H, 3000)
    ref = full.pulse(t, 6 * H)
    for M, st, xl in ((3, dict(color=INK, linestyle=DASH), 13), (10, dict(color=INK, linestyle="-"), 7.4)):
        e = np.abs(pb.Pulse("paclitaxel", K=M).pulse(t, 6 * H) - ref) + 1e-12
        ax.plot(t / H, e, lw=1.5, **st)
        j = np.argmin(np.abs(t / H - xl))
        label(ax, f"{M} modes", (t[j] / H, max(e[j], 2e-8)), st["color"], dy=8)
    figstyle.reference_line(ax, x=6)
    label(ax, "washout", (6, 1e-6), GRAY, dx=-6, ha="right", italic=True)
    ax.set_yscale("log"); ax.set_ylim(1e-8, 2); ax.set_xticks([0, 6, 12, 18, 24])
    ax.set_xlabel("Time (h)"); ax.set_ylabel("Error at center")
    save(fig, "figbox_washout_error")


if __name__ == "__main__":
    main()
