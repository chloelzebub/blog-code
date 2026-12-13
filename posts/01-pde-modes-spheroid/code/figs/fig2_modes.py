"""fig 2: (A) the first three modes; (B) the profile at an early time rebuilt from 1, 3 and 10 modes.
the thick gray line in B is the full solution."""
import numpy as np

from _web import C, DASH, DOT, GRAY, INK, RED, figstyle, label, save, start
import twin_fit as tf  # noqa: E402

D, K, T0 = 1.0, 4.0, 0.02


def main():
    fig, (a, b) = start(height=3.0, cols=2)
    r = np.linspace(1e-6, 1, 300)
    for n, st, i, dy in ((1, dict(color=RED, linestyle="-"), 90, 8), (2, dict(color=INK, linestyle=DOT), 140, 8),
                         (3, dict(color=INK, linestyle=DASH), 141, -13)):
        y = np.sin(n * np.pi * r) / (n * np.pi * r)
        a.plot(r, y, lw=1.5, **st)
        label(a, f"mode {n}", (r[i], y[i]), st["color"], dy=dy, dx=4 if n < 3 else 0, ha="left" if n < 3 else "center")
    figstyle.reference_line(a, y=0)
    a.set_xlabel("Radius (r/R)"); a.set_ylabel("Mode shape (scaled)")
    a.set_xticks([0, 0.5, 1]); a.set_yticks([0, 0.5, 1]); a.set_ylim(-0.5, 1.05)

    rr = np.linspace(0, 1, 201)
    full = tf.modal([T0], rr, D, K, 400)[:, 0]
    # the full solution is the reference: a thick pencil-gray line under the modal curves
    b.plot(rr, full, color=C["light"], lw=6, solid_capstyle="round", zorder=1)
    label(b, "full solution\n(thick gray)", (0.97, -0.3), GRAY, dx=0, dy=0, ha="right")
    for M, st, i, dx, dy, ha in ((1, dict(color=RED, linestyle="-"), 50, 6, -10, "left"),
                                 (3, dict(color=INK, linestyle=DASH), 8, 0, -10, "left"),
                                 (10, dict(color=INK, linestyle="-"), 60, 0, 12, "center")):
        y = tf.modal([T0], rr, D, K, M)[:, 0]
        b.plot(rr, y, lw=1.5, zorder=3, **st)
        label(b, f"{M} mode" + ("s" if M > 1 else ""), (rr[i], y[i]), st["color"], dy=dy, dx=dx, ha=ha)
    figstyle.reference_line(b, y=0)
    b.set_xlabel("Radius (r/R)"); b.set_ylabel(f"Concentration at t = {T0}")
    b.set_xticks([0, 0.5, 1])
    save(fig, "fig2_modes", panels=[a, b])


if __name__ == "__main__":
    main()
