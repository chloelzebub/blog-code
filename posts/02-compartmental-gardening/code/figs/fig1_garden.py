"""fig 1: the full garden (15 compartments) and the six-compartment garden, with the verbs that
take one to the other. Schematic; the wiring is garden.full_garden() and garden.ladder()[8].

run: python code/figs/fig1_garden.py    writes figures/fig1_garden.*
"""
from matplotlib.patches import FancyBboxPatch

from _web import INK, RED, GRAY, BLUE, start, save, sketch, figstyle

FS = None


def node(ax, x, y, text, color=INK, w=0.20, h=0.052, fill="white", lw=1.0, ls="-"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.006,rounding_size=0.012",
                                fc=fill, ec=color, lw=lw, ls=ls, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=FS, color=color, zorder=4)


def line(ax, p, q, color=INK, lw=0.8, ls="-"):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=color, lw=lw, ls=ls, zorder=1)


def main():
    global FS
    fig, ax = start(4.1, wobble=False)
    FS = figstyle.label_size(-2)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    # ---- full garden, left: arterial bar on the left, venous bar on the right of the tissues
    xa, xt, xv = 0.03, 0.20, 0.37
    fate = {   # name: (verb, color)
        "lung": ("prune", GRAY), "heart": ("prune", GRAY), "brain": ("prune", GRAY), "kidney": ("prune", GRAY),
        "rest": ("prune", GRAY), "bone": ("keep", INK),
        "muscle": ("mass", INK), "skin": ("mass", INK), "adipose": ("mass", INK),
        "gut": ("mass", INK), "spleen": ("mass", INK), "liver": ("keep", INK), "tumor": ("keep", RED),
    }
    tissues = ["heart", "brain", "kidney", "rest", "bone", "muscle", "skin", "adipose", "tumor", "gut", "spleen",
               "liver"]
    ys = {n: 0.85 - i * 0.064 for i, n in enumerate(tissues)}
    ax.add_patch(FancyBboxPatch((xa - 0.012, 0.09), 0.024, 0.82, boxstyle="round,pad=0.003", fc="white", ec=INK, lw=1.0))
    ax.add_patch(FancyBboxPatch((xv - 0.012, 0.09), 0.024, 0.82, boxstyle="round,pad=0.003", fc="white", ec=INK, lw=1.0))
    ax.text(xa, 0.935, "arterial", ha="center", fontsize=FS)
    ax.text(xv, 0.935, "venous", ha="center", fontsize=FS)
    node(ax, (xa + xv) / 2, 0.035, "lung", color=GRAY, w=0.12, ls=(0, (2, 1.5)))
    line(ax, (xv, 0.09), ((xa + xv) / 2 + 0.06, 0.035), GRAY)
    line(ax, ((xa + xv) / 2 - 0.06, 0.035), (xa, 0.09), GRAY)
    for n in tissues:
        verb, col = fate[n]
        y = ys[n]
        line(ax, (xa + 0.012, y), (xt - 0.10, y), col)
        if n in ("gut", "spleen"):
            line(ax, (xt + 0.10, y), (xt + 0.125, y), col)
            line(ax, (xt + 0.125, y), (xt + 0.125, ys["liver"]), col)
        else:
            line(ax, (xt + 0.10, y), (xv - 0.012, y), col)
        node(ax, xt, y, n, color=col, ls=(0, (2, 1.5)) if verb == "prune" else "-",
             lw=1.4 if n == "tumor" else 1.0)
    ax.text(xt, ys["liver"] - 0.040, "clears drug", fontsize=FS, color=INK, style="italic", ha="center", va="top")
    # brackets for the two massings
    for group, y0, y1 in [("slow", ys["muscle"], ys["adipose"]), ("portal", ys["gut"], ys["spleen"])]:
        x = xv + 0.035
        ax.plot([x, x + 0.012, x + 0.012, x], [y0 + 0.02, y0 + 0.02, y1 - 0.02, y1 - 0.02], color=INK, lw=1.0)
        ax.text(x + 0.02, (y0 + y1) / 2, "mass", fontsize=FS, va="center", style="italic")
    ax.text(xv + 0.035, (ys["heart"] + ys["rest"]) / 2, "prune\ninto blood", fontsize=FS, color=GRAY,
            va="center", style="italic")
    ax.text(0.20, 1.04, "Full garden: 15 compartments", fontsize=figstyle.label_size(-1), ha="center", va="top")

    # ---- arrow between gardens
    sketch.ink_arrow(ax, (0.52, 0.50), (0.60, 0.50), color=INK, lw=1.0, head=10)

    # ---- six-compartment garden, right
    xb, x6 = 0.66, 0.85
    ax.text(0.80, 1.04, "Six compartments", fontsize=figstyle.label_size(-1), ha="center", va="top")
    node(ax, xb, 0.54, "blood", w=0.11, h=0.58)
    six = [("bone", INK), ("slow", INK), ("tumor", RED), ("portal", INK), ("liver", INK)]
    y6 = {n: 0.78 - i * 0.12 for i, (n, _) in enumerate(six)}
    for n, col in six:
        y = y6[n]
        line(ax, (xb + 0.055, y + 0.012), (x6 - 0.075, y + 0.012), col)
        if n != "portal":
            line(ax, (xb + 0.055, y - 0.012), (x6 - 0.075, y - 0.012), col)
        node(ax, x6, y, n, color=col, w=0.15, lw=1.4 if n == "tumor" else 1.0)
    line(ax, (x6 + 0.075, y6["portal"]), (x6 + 0.095, y6["portal"]))
    line(ax, (x6 + 0.095, y6["portal"]), (x6 + 0.095, y6["liver"]))
    line(ax, (x6 + 0.095, y6["liver"]), (x6 + 0.075, y6["liver"]))
    # graft: the tumor module hangs off the tumor
    xg = x6 + 0.025
    node(ax, xg + 0.0, 0.12, "growth\ninhibition", color=RED, w=0.15, h=0.09, ls=(0, (3, 2)))
    sketch.ink_arrow(ax, (x6 + 0.078, y6["tumor"]), (xg + 0.078, 0.14), color=RED, lw=0.9, head=7, curve=-0.35)
    ax.text(xg - 0.085, 0.12, "graft", fontsize=FS, color=RED, style="italic", ha="right", va="center")
    save(fig, "fig1_garden")


if __name__ == "__main__":
    main()
