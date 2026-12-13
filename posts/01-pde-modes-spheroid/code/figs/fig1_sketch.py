"""fig 1 (sketch style): an exploded spheroid whose cut face is stippled by concentration, with insets for
the one-compartment model, the chain of shells, and the first modes.

style: black ink outlines, one red ink (okabe-ito vermillion) for flow, stippling for shading. the stipple
density on the cut face is the model's concentration profile (phi = 3 steady state), so the picture is data.
"""
import numpy as np
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle, Circle

from _web import INK, RED, figstyle, start, save
rng = np.random.default_rng(3)
SQ = 0.34            # vertical squash of a horizontal circle seen from ~20 degrees above
LIFT = 0.95          # how far the cap is lifted


def profile(r, phi=3.0):
    r = np.maximum(r, 1e-9)
    return np.sinh(phi * r) / (r * np.sinh(phi))


def stipple(ax, n, inside, density, size=0.9, color=INK, alpha=0.9):
    pts = rng.uniform(-1.05, 1.05, size=(n, 2)) * [1, 1.8] + [0, 0.25]
    keep = inside(pts[:, 0], pts[:, 1])
    pts = pts[keep]
    p = density(pts[:, 0], pts[:, 1])
    pts = pts[rng.uniform(size=len(pts)) < p]
    ax.scatter(pts[:, 0], pts[:, 1], s=size, color=color, alpha=alpha, linewidths=0)


L = np.array([-0.55, 0.55, 0.63]); L = L / np.linalg.norm(L)


def sphere_shade(px, py, cy=0.0, base=0.01, depth=0.5):
    """stipple density for a sphere lit from the upper left front: dark where the surface turns away."""
    qy = py - cy
    nz = np.sqrt(np.clip(1 - px ** 2 - qy ** 2, 0, None))
    bright = np.clip(px * L[0] + qy * L[1] + nz * L[2], 0, 1)
    return base + depth * (1 - bright) ** 1.8


def main_panel(ax):
    ax.set_aspect("equal"); ax.axis("off")
    th = np.linspace(0, 2 * np.pi, 400)
    x = np.cos(th)

    # bottom hemisphere outer surface: below the front arc of the cut ellipse, inside the circle
    def lower_shell(px, py):
        inside_circle = px ** 2 + py ** 2 <= 1
        below_front = py <= -SQ * np.sqrt(np.clip(1 - px ** 2, 0, None))
        return inside_circle & below_front

    stipple(ax, 45000, lower_shell, lambda px, py: sphere_shade(px, py), size=0.5)

    # cut face: ellipse, stippled by concentration
    def on_face(px, py):
        return px ** 2 + (py / SQ) ** 2 <= 1

    def conc(px, py):
        r = np.sqrt(px ** 2 + (py / SQ) ** 2)
        return 0.98 * profile(r, phi=5.0) ** 1.2

    stipple(ax, 120000, on_face, conc, size=0.55)
    for rr in (0.25, 0.5, 0.75):     # shells
        ax.add_patch(Ellipse((0, 0), 2 * rr, 2 * rr * SQ, fill=False, ec=RED, lw=1.3, ls="-"))
    ax.add_patch(Ellipse((0, 0), 2, 2 * SQ, fill=False, ec=INK, lw=1.4))
    lower = th[(th > np.pi) & (th < 2 * np.pi)]
    ax.plot(np.cos(lower), np.sin(lower), color=INK, lw=1.4)

    # lifted cap: upper semicircle and the front arc of its rim
    def cap(px, py):
        qy = py - LIFT
        inside = px ** 2 + qy ** 2 <= 1
        above_rim = qy >= -SQ * np.sqrt(np.clip(1 - px ** 2, 0, None))
        return inside & above_rim & (qy >= -SQ)

    stipple(ax, 45000, cap, lambda px, py: sphere_shade(px, py, cy=LIFT), size=0.5)
    upper = th[(th >= 0) & (th <= np.pi)]
    ax.plot(np.cos(upper), np.sin(upper) + LIFT, color=INK, lw=1.4)
    front = th[(th > np.pi) & (th < 2 * np.pi)]
    ax.plot(np.cos(front), SQ * np.sin(front) + LIFT, color=INK, lw=1.4)
    for sx in (-1, 1):               # dotted guides from rim to rim
        ax.plot([sx, sx], [0.02, LIFT - 0.02], color=INK, lw=0.6, ls=(0, (1, 2)))

    # red ink: drug coming in from the bath
    for ang in np.deg2rad([205, 240, 300, 335, 160, 20]):
        r0, r1 = 1.55, 1.08
        cx, cy = np.cos(ang), np.sin(ang)
        oy = LIFT if np.sin(ang) > 0.2 else 0
        a = FancyArrowPatch((r0 * cx, r0 * cy + oy), (r1 * cx, r1 * cy + oy), arrowstyle="-|>",
                            mutation_scale=9, color=RED, lw=1.2, connectionstyle="arc3,rad=0.18")
        ax.add_patch(a)

    lab = figstyle.label_size(-1)
    ax.text(-1.55, 1.95, "bath", color=RED, fontsize=lab, style="italic")
    ax.annotate("shell i", xy=(0.73, -0.12), xytext=(1.22, 0.32), fontsize=lab, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK, lw=0.6))
    ax.annotate("center", xy=(0.0, 0.0), xytext=(-1.62, 0.32), fontsize=lab, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK, lw=0.6))
    ax.text(0, -1.78, "dot density on the cut face = drug concentration", ha="center", fontsize=lab - 1,
            color="#555555", style="italic")
    ax.set_xlim(-1.7, 1.7); ax.set_ylim(-1.9, 2.1)


def box(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True); s.set_color(INK); s.set_linewidth(1.0)


def inset_compartment(ax):
    box(ax); ax.set_aspect("equal"); ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.25, 1.25)
    ax.add_patch(Circle((0, 0), 0.7, fill=False, ec=INK, lw=1.2))
    ax.text(0, 0, "C", ha="center", va="center", fontsize=figstyle.label_size(0))
    ax.add_patch(FancyArrowPatch((-1.5, 0.55), (-0.62, 0.25), arrowstyle="-|>", mutation_scale=8, color=RED, lw=1.1))
    ax.add_patch(FancyArrowPatch((0.6, -0.3), (1.35, -0.75), arrowstyle="-|>", mutation_scale=8, color=INK, lw=0.9))
    ax.text(-1.5, 0.75, "q", color=RED, fontsize=figstyle.label_size(-1), style="italic")
    ax.text(1.05, -1.1, "k", color=INK, fontsize=figstyle.label_size(-1), style="italic")
    ax.set_title("one compartment", fontsize=figstyle.label_size(-1), pad=3)


def inset_chain(ax):
    box(ax); ax.set_xlim(0, 7.2); ax.set_ylim(-1, 1)
    names = ["$C_1$", "$C_2$", "...", "$C_N$"]
    for i, nm in enumerate(names):
        x0 = 0.25 + 1.55 * i
        if nm != "...":
            ax.add_patch(Rectangle((x0, -0.45), 0.85, 0.9, fill=False, ec=INK, lw=1.0))
        ax.text(x0 + 0.42, 0, nm, ha="center", va="center", fontsize=figstyle.label_size(-1))
        nx = x0 + 0.9
        ax.add_patch(FancyArrowPatch((nx, 0), (nx + 0.62, 0), arrowstyle="<|-|>", mutation_scale=8,
                                     color=RED, lw=1.0))
    ax.text(6.85, 0, "bath", ha="center", va="center", color=RED, fontsize=figstyle.label_size(-2),
            style="italic", rotation=90)
    ax.set_title("a chain of shells", fontsize=figstyle.label_size(-1), pad=3)


def inset_modes(ax):
    box(ax)
    r = np.linspace(1e-6, 1, 200)
    for n, ls in ((1, "-"), (2, (0, (4, 2))), (3, (0, (1, 1.5)))):
        ax.plot(r, np.sin(n * np.pi * r) / (n * np.pi * r), color=INK if n > 1 else RED, lw=1.1, ls=ls)
    ax.axhline(0, color=INK, lw=0.5)
    ax.set_xlim(0, 1.02); ax.set_ylim(-0.35, 1.1)
    ax.text(0.98, -0.3, "r", ha="right", va="bottom", fontsize=figstyle.label_size(-2), style="italic")
    ax.set_title("the first modes", fontsize=figstyle.label_size(-1), pad=3)


def main():
    fig, ax = start(height=4.3)
    ax.set_position([0.0, 0.0, 0.62, 1.0])
    main_panel(ax)
    inset_compartment(fig.add_axes([0.66, 0.70, 0.30, 0.22]))
    inset_chain(fig.add_axes([0.66, 0.39, 0.30, 0.18]))
    inset_modes(fig.add_axes([0.66, 0.06, 0.30, 0.22]))
    save(fig, "fig1_sketch")


if __name__ == "__main__":
    main()
