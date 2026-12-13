"""fig 4: how fast each molecule reaches the center of a 200 um spheroid."""
import numpy as np

from _web import MOLECULE_STYLE, label, save, start
import molecules as mol  # noqa: E402

R = 200e-6
LABELS = {"oxygen": (0.75, "right", "oxygen"), "doxorubicin, free": (0.3, "left", "doxorubicin, free"),
          "doxorubicin": (0.4, "left", "doxorubicin,\ntotal"), "IgG": (0.25, "right", "IgG"),
          "paclitaxel": (0.12, "left", "paclitaxel")}


def main():
    fig, ax = start(height=3.4)
    t = np.geomspace(0.1, 3e5, 700)
    for name in mol.MOLECULES:
        y = mol.center_curve(name, R, t)
        st = MOLECULE_STYLE[name]
        ax.plot(t, y, lw=1.7, **st)
        level, side, text = LABELS[name]
        i = np.argmax(y >= level)
        if side == "below":
            label(ax, text, (t[i], level), st["color"], dx=8, dy=-10, ha="left")
        else:
            label(ax, text, (t[i], level), st["color"], dx=6 if side == "right" else -6,
                  ha="left" if side == "right" else "right")
    ax.set_xscale("log")
    ax.set_xticks([1, 60, 3600, 86400], ["1 s", "1 min", "1 h", "1 day"])
    ax.minorticks_off()
    ax.set_ylim(0, 1.03)
    ax.set_xlabel("Time after the spheroid is placed in drug")
    ax.set_ylabel("Center, fraction of the way\nto steady state")
    save(fig, "fig4_core_time")


if __name__ == "__main__":
    main()
