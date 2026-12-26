"""Generate a hand-inked banner for Modeling notes (3360x936, matching Blog banner aspect).

Uses Montserrat, Okabe-Ito semantics (State #009E73, Flux #D55E00, Influence #8C8579),
charcoal ink (#2B2620), and light sage-white archival paper (#EEF4EE).
"""
from __future__ import annotations

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

PAPER = "#EEF4EE"
CARD = "#F9FCF9"
INK = "#2B2620"
INK_SOFT = "#5A5349"
STATE = "#009E73"
FLUX = "#D55E00"
INFL = "#8C8579"
RISK_LOW = "#D6EAE0"
RISK_MED = "#F5EBC4"
RISK_HIGH = "#F2D7C7"


def wobble_line(ax, x, y, color=INK, lw=1.6, ls="-", seed=1, amp=0.008, zorder=3, alpha=1.0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    # Resample smoothly if very few points
    if len(x) < 25:
        t_in = np.linspace(0, 1, len(x))
        t_out = np.linspace(0, 1, 40)
        x = np.interp(t_out, t_in, x)
        y = np.interp(t_out, t_in, y)
    n = len(x)
    t = np.linspace(0, 2 * np.pi, n)
    env = np.sin(np.linspace(0, np.pi, n))
    dx = np.zeros(n)
    dy = np.zeros(n)
    for k in range(1, 5):
        a, b = rng.normal(size=2)
        dx += amp * (0.35 + 0.65 * env) * a * np.sin(k * t + k) / k
        dy += amp * (0.35 + 0.65 * env) * b * np.cos(k * t + 2 * k) / k
    line, = ax.plot(x + dx, y + dy, color=color, lw=lw, ls=ls, solid_capstyle="round",
                    solid_joinstyle="round", zorder=zorder, alpha=alpha)
    line.set_sketch_params(None)
    return line


def stipple_band(ax, x, lo, hi, color=FLUX, n=9000, size=1.4, seed=10, alpha=0.85, zorder=2):
    rng = np.random.default_rng(seed)
    px = rng.uniform(x.min(), x.max(), n)
    ylo = np.interp(px, x, lo)
    yhi = np.interp(px, x, hi)
    py = ylo + rng.uniform(size=n) * (yhi - ylo)
    # Slightly denser near edges for classic engraving look
    sc = ax.scatter(px, py, s=size, color=color, lw=0, alpha=alpha, zorder=zorder)
    sc.set_sketch_params(None)
    return sc


def ink_box(ax, x, y, w, h, color=STATE, lw=2.0, fill=CARD, fill_lvl=0.0, seed=1, radius=0.03):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={radius}",
        fc=fill, ec=color, lw=lw, zorder=3,
    )
    patch.set_sketch_params(scale=0.28, length=65.0, randomness=1.2)
    ax.add_patch(patch)
    if fill_lvl > 0:
        lh = h * fill_lvl
        liq = FancyBboxPatch(
            (x + 0.008, y + 0.008), w - 0.016, lh - 0.008,
            boxstyle=f"round,pad=0.0,rounding_size={max(0.008, radius * 0.55)}",
            fc=color, ec="none", alpha=0.14, zorder=2,
        )
        ax.add_patch(liq)
        # Subtle stipple shadow along bottom-right
        rng = np.random.default_rng(seed + 50)
        sx = rng.uniform(x + 0.02, x + w + 0.025, 110)
        sy = rng.uniform(y - 0.028, y + h * 0.45, 110)
        mask = ~((sx < x + w - 0.01) & (sy > y + 0.01))
        ax.scatter(sx[mask], sy[mask], s=1.6, color=INK, alpha=0.22, lw=0, zorder=1)


def arrow(ax, p0, p1, color=INK, lw=1.8, rad=0.0, ls="-", head=11, zorder=4):
    a = FancyArrowPatch(
        p0, p1,
        arrowstyle="-|>", mutation_scale=head,
        color=color, lw=lw, ls=ls,
        connectionstyle=f"arc3,rad={rad}",
        shrinkA=0, shrinkB=0, zorder=zorder,
    )
    a.set_sketch_params(scale=0.25, length=65.0, randomness=1.1)
    ax.add_patch(a)
    return a


def main(out_path: str = "/Users/chloe/Desktop/Blog/site/notes/banner.png") -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Montserrat", "Avenir Next", "DejaVu Sans"],
        "text.color": INK,
    })

    # 3360 x 936 px at 240 dpi -> 14.0 x 3.9 in
    fig = plt.figure(figsize=(14.0, 3.9), dpi=240, facecolor=PAPER)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor=PAPER)
    ax.set_xlim(0.0, 14.0)
    ax.set_ylim(0.0, 3.9)
    ax.axis("off")

    # Very subtle paper grain + faint sage vignette
    rng = np.random.default_rng(2026)
    gx = rng.uniform(0.0, 14.0, 3800)
    gy = rng.uniform(0.0, 3.9, 3800)
    ax.scatter(gx, gy, s=0.9, color="#6C7C6E", alpha=0.045, lw=0, zorder=0)

    # Subtle rounded outer border
    border = FancyBboxPatch(
        (0.14, 0.14), 13.72, 3.62,
        boxstyle="round,pad=0.0,rounding_size=0.09",
        fc="none", ec=INK, lw=0.75, alpha=0.14, zorder=0,
    )
    ax.add_patch(border)

    # Stage headers (aligned baseline, exact calm hierarchy like Blog banner)
    hdr_y = 3.28
    sub_y = 0.48
    headers = [
        (1.90, "foundations  ·  M0–M5", INK),
        (5.32, "calibration  ·  M6–M9", INK),
        (8.98, "uncertainty  ·  M10–M12", FLUX),
        (12.22, "scale & credibility  ·  M13–M14", STATE),
    ]
    for hx, text, col in headers:
        ax.text(hx, hdr_y, text, ha="center", va="center", fontsize=10.8,
                fontweight="semibold", style="italic", color=col)

    # =========================================================================
    # STAGE 1: Wiring diagram (Gut -> Plasma -> outside, dashed influence -> PD)
    # =========================================================================
    ink_box(ax, 0.65, 1.88, 1.00, 0.72, color=STATE, lw=2.0, fill_lvl=0.45, seed=1, radius=0.08)
    ax.text(1.15, 2.26, "Gut", ha="center", va="center", fontsize=9.8, fontweight="semibold", color=INK)
    ax.text(1.15, 2.02, r"$A_g$", ha="center", va="center", fontsize=7.6, color=INK_SOFT)

    ink_box(ax, 2.15, 1.88, 1.08, 0.72, color=STATE, lw=2.0, fill_lvl=0.60, seed=2, radius=0.08)
    ax.text(2.69, 2.26, "Plasma", ha="center", va="center", fontsize=9.8, fontweight="semibold", color=INK)
    ax.text(2.69, 2.02, "C(t)", ha="center", va="center", fontsize=7.6, color=INK_SOFT)

    # Solid vermillion flux arrow Gut -> Plasma
    arrow(ax, (1.68, 2.24), (2.12, 2.24), color=FLUX, lw=2.1, head=11)
    ax.text(1.90, 2.42, r"$k_a$", ha="center", va="bottom", fontsize=7.8, color=FLUX, fontweight="semibold")

    # Outside cloud + elimination flux
    ox, oy = 3.15, 1.24
    crng = np.random.default_rng(14)
    ang = crng.uniform(0, 2 * np.pi, 140)
    rad = np.sqrt(crng.uniform(0, 1, 140))
    ax.scatter(ox + 0.24 * rad * np.cos(ang), oy + 0.14 * rad * np.sin(ang),
               s=2.2, color=INK_SOFT, alpha=0.45, lw=0, zorder=2)
    ax.text(ox, oy - 0.22, "outside", ha="center", va="top", fontsize=7.0, style="italic", color=INK_SOFT)
    arrow(ax, (2.78, 1.84), (3.08, 1.41), color=FLUX, lw=1.8, rad=-0.12, head=10)
    ax.text(3.04, 1.68, r"$k_e$", ha="left", va="center", fontsize=7.6, color=FLUX, fontweight="semibold")

    # PD biomarker box + dashed influence from Plasma
    ink_box(ax, 1.15, 0.96, 1.20, 0.56, color=STATE, lw=1.8, fill_lvl=0.35, seed=3, radius=0.07)
    ax.text(1.75, 1.24, "Biomarker", ha="center", va="center", fontsize=8.8, fontweight="semibold", color=INK)
    arrow(ax, (2.42, 1.84), (2.06, 1.56), color=INFL, lw=1.6, ls=(0, (4, 3)), rad=0.18, head=9)
    ax.text(2.08, 1.72, r"$E_{\max}$", ha="right", va="bottom", fontsize=7.0, color=INK_SOFT)

    # Mini stoichiometry / ODE line below
    ax.text(1.90, sub_y, "dx/dt = S · v     states · fluxes · influences", ha="center", va="center",
            fontsize=7.3, color=INK_SOFT, family="monospace")

    # Connector arrow 1 -> 2
    arrow(ax, (3.44, 2.02), (3.86, 2.02), color=INK, lw=1.6, rad=0.06, head=11)

    # =========================================================================
    # STAGE 2: Likelihood banana contours + Prior -> Posterior curves
    # =========================================================================
    cx, cy, cw, ch = 4.02, 1.02, 2.58, 1.92
    ax.add_patch(Rectangle((cx, cy), cw, ch, fc=CARD, ec="none", zorder=1))
    wobble_line(ax, [cx, cx, cx + cw], [cy + ch, cy, cy], color=INK, lw=1.4, seed=21, amp=0.008)

    # Banana-shaped negative log-likelihood contours (Rosenbrock-like tilt)
    gx = np.linspace(-2.2, 2.2, 220)
    gy = np.linspace(-1.7, 2.1, 200)
    XX, YY = np.meshgrid(gx, gy)
    Z = 0.7 * (XX - 0.1) ** 2 + 1.5 * (YY - 0.35 * XX ** 2 + 0.35) ** 2
    px = cx + (gx + 2.2) / 4.4 * cw
    py = cy + 0.50 + (gy + 1.7) / 3.8 * (ch - 0.54)
    ax.contour(px, py, Z, levels=[0.35, 1.0, 2.1, 3.8, 6.2],
               colors=[FLUX, INK, INK, INFL, INFL],
               linewidths=[1.45, 1.15, 0.95, 0.8, 0.7],
               linestyles=["-", "-", "-", "--", "--"], zorder=3)
    # Stipple inside inner 95% confidence ellipse
    mrng = np.random.default_rng(31)
    mx = mrng.uniform(-1.3, 1.4, 2600)
    my = mrng.uniform(-0.8, 1.0, 2600)
    zm = 0.7 * (mx - 0.1) ** 2 + 1.5 * (my - 0.35 * mx ** 2 + 0.35) ** 2
    inside = zm < 1.05
    ax.scatter(cx + (mx[inside] + 2.2) / 4.4 * cw,
               cy + 0.50 + (my[inside] + 1.7) / 3.8 * (ch - 0.54),
               s=1.2, color=FLUX, alpha=0.35, lw=0, zorder=2)
    # MLE star marker
    ax.plot(cx + (0.10 + 2.2) / 4.4 * cw, cy + 0.50 + (-0.35 + 1.7) / 3.8 * (ch - 0.54),
            marker="o", ms=5.8, mfc=FLUX, mec=INK, mew=0.9, zorder=5)
    ax.text(cx + cw - 0.08, cy + ch - 0.08, r"$-2\ell$ surface", ha="right", va="top",
            fontsize=6.9, style="italic", color=INK_SOFT,
            bbox=dict(boxstyle="round,pad=0.14", fc=CARD, ec="none", alpha=0.88), zorder=5)

    # Mini prior -> posterior curves at bottom of Stage 2 box
    ux = np.linspace(0, 1, 120)
    prior_y = 0.24 * np.exp(-0.5 * ((ux - 0.35) / 0.18) ** 2)
    post_y = 0.42 * np.exp(-0.5 * ((ux - 0.58) / 0.085) ** 2)
    bx = cx + 0.16 + ux * (cw - 0.32)
    by0 = cy + 0.08
    wobble_line(ax, bx, by0 + prior_y, color=INFL, lw=1.2, ls="--", seed=25, amp=0.004)
    wobble_line(ax, bx, by0 + post_y, color=STATE, lw=1.6, seed=26, amp=0.004)
    ax.fill_between(bx, by0, by0 + post_y, color=STATE, alpha=0.18, zorder=2)
    ax.text(cx + 0.22, by0 + 0.30, "prior", ha="left", va="bottom", fontsize=6.4, color=INK_SOFT, style="italic")
    ax.text(cx + 0.16 + 0.67 * (cw - 0.32), by0 + 0.38, "posterior", ha="left", va="bottom",
            fontsize=6.5, color=STATE, fontweight="semibold",
            bbox=dict(boxstyle="round,pad=0.1", fc=CARD, ec="none", alpha=0.85), zorder=5)

    ax.text(5.31, sub_y, r"residuals · profile $-2\ell$ · MCMC", ha="center", va="center",
            fontsize=7.3, color=INK_SOFT, family="monospace")

    # Connector arrow 2 -> 3
    arrow(ax, (6.72, 2.02), (7.16, 2.02), color=FLUX, lw=1.8, rad=-0.05, head=11)

    # =========================================================================
    # STAGE 3: Stippled uncertainty ribbon + multiverse gray fan + data dots
    # =========================================================================
    ux0, uy0, uw, uh = 7.34, 1.02, 3.22, 1.92
    ax.add_patch(Rectangle((ux0, uy0), uw, uh, fc=CARD, ec="none", zorder=1))
    wobble_line(ax, [ux0, ux0, ux0 + uw], [uy0 + uh, uy0, uy0], color=INK, lw=1.4, seed=41, amp=0.008)

    tx = np.linspace(0, 1, 140)
    xp = ux0 + tx * uw
    # Alternative model trajectories fanning out (structural uncertainty)
    frng = np.random.default_rng(77)
    for j in range(18):
        amp = frng.uniform(0.32, 0.92)
        k_r = frng.uniform(1.8, 5.2)
        drift = frng.uniform(-0.35, 0.45) * (tx ** 1.7)
        yk = uy0 + 0.25 + uh * 0.56 * (1 - np.exp(-k_r * tx)) * amp + drift * 0.55
        yk = np.clip(yk, uy0 + 0.08, uy0 + uh - 0.08)
        ax.plot(xp, yk, color=INFL, lw=0.6, alpha=0.38, zorder=2)

    # Core mechanistic curve + rich stippled vermillion prediction band (echoing Blog banner!)
    base = 0.20 + 0.52 * (1 - np.exp(-3.4 * tx)) * np.exp(-0.28 * tx)
    lo_b = uy0 + uh * np.clip(base - (0.04 + 0.14 * tx), 0.06, 0.92)
    hi_b = uy0 + uh * np.clip(base + (0.04 + 0.17 * tx), 0.08, 0.95)
    mid = uy0 + uh * base

    stipple_band(ax, xp, lo_b, hi_b, color=FLUX, n=9500, size=1.15, seed=91, alpha=0.72, zorder=3)
    wobble_line(ax, xp, lo_b, color=FLUX, lw=1.0, seed=42, amp=0.005, zorder=4)
    wobble_line(ax, xp, hi_b, color=FLUX, lw=1.0, seed=43, amp=0.005, zorder=4)
    wobble_line(ax, xp, mid, color=INK, lw=2.0, seed=44, amp=0.006, zorder=5)

    # Hollow observed data dots in early window (showing extrapolation beyond data!)
    t_obs = np.array([0.07, 0.14, 0.22, 0.31, 0.40, 0.50])
    y_obs_base = 0.20 + 0.52 * (1 - np.exp(-3.4 * t_obs)) * np.exp(-0.28 * t_obs)
    drng = np.random.default_rng(12)
    y_obs = uy0 + uh * (y_obs_base + drng.normal(0, 0.032, size=len(t_obs)))
    ax.plot(ux0 + t_obs * uw, y_obs, marker="o", ms=5.4, mfc=CARD, mec=INK, mew=1.35, ls="none", zorder=6)
    # Dashed vertical line separating measured window from extrapolation
    ax.plot([ux0 + 0.56 * uw, ux0 + 0.56 * uw], [uy0 + 0.05, uy0 + uh - 0.10],
            color=INK_SOFT, lw=0.95, ls=(0, (3, 3)), zorder=3)
    ax.text(ux0 + 0.54 * uw, uy0 + uh - 0.13, "data", ha="right", va="top",
            fontsize=6.6, style="italic", color=INK_SOFT)
    ax.text(ux0 + 0.58 * uw, uy0 + uh - 0.13, "extrapolate", ha="left", va="top",
            fontsize=6.6, style="italic", color=FLUX)

    ax.text(8.95, sub_y, r"intervals · Sobol $S_1 / S_T$ · profiles", ha="center", va="center",
            fontsize=7.3, color=INK_SOFT, family="monospace")

    # Connector arrow 3 -> 4
    arrow(ax, (10.68, 2.02), (11.12, 2.02), color=STATE, lw=1.8, rad=0.05, head=11)

    # =========================================================================
    # STAGE 4: EBE shrinkage dot-plot (top) + 3x3 Risk Matrix (bottom)
    # =========================================================================
    sx0, sw = 11.30, 1.98
    # Top mini panel: 5 patients shrinking toward eta = 0
    sy_top, sh_top = 2.06, 0.92
    ax.add_patch(Rectangle((sx0, sy_top), sw, sh_top, fc=CARD, ec=INK, lw=0.85, alpha=0.95, zorder=1))
    x_zero = sx0 + 0.52 * sw
    ax.plot([x_zero, x_zero], [sy_top + 0.08, sy_top + sh_top - 0.24],
            color=INFL, lw=1.1, ls=(0, (3, 2.5)), zorder=2)
    ax.text(x_zero, sy_top + sh_top - 0.05, r"$\eta = 0$", ha="center", va="top", fontsize=6.6, color=INK_SOFT)
    trues = [-0.40, -0.22, 0.12, 0.28, 0.42]
    ebes = [-0.14, -0.06, 0.03, 0.11, 0.18]
    for i, (tr, eb) in enumerate(zip(trues, ebes)):
        yy = sy_top + 0.14 + i * 0.138
        xt = sx0 + (0.52 + tr * 0.95) * sw
        xe = sx0 + (0.52 + eb * 0.95) * sw
        ax.plot([xt, xe], [yy, yy], color=INK_SOFT, lw=1.1, alpha=0.55, zorder=3)
        ax.plot(xt, yy, marker="o", ms=4.5, mfc=STATE, mec=STATE, zorder=4)
        ax.plot(xe, yy, marker="o", ms=4.2, mfc=FLUX, mec=FLUX, zorder=5)
    ax.text(sx0 + sw - 0.06, sy_top + 0.06, "shrinkage", ha="right", va="bottom",
            fontsize=6.2, style="italic", color=INK_SOFT)

    # Bottom mini panel: 3x3 V&V 40 Risk Matrix
    mx0, my0, cell_w, cell_h, gap = 11.38, 1.00, 0.43, 0.26, 0.05
    grid_cols = [
        [RISK_LOW, RISK_LOW, RISK_MED],    # bottom row (low conseq)
        [RISK_LOW, RISK_MED, RISK_HIGH],   # mid row
        [RISK_MED, RISK_HIGH, RISK_HIGH],  # top row (high conseq)
    ]
    grid_txt = [
        ["L", "L", "M"],
        ["L", "M", "H"],
        ["M", "H", "H"],
    ]
    for r in range(3):
        for c in range(3):
            xx = mx0 + c * (cell_w + gap)
            yy = my0 + r * (cell_h + gap)
            is_hi = (r == 1 and c == 1)
            p = FancyBboxPatch(
                (xx, yy), cell_w, cell_h,
                boxstyle="round,pad=0.0,rounding_size=0.035",
                fc=grid_cols[r][c], ec=INK if is_hi else "#8B8478",
                lw=1.7 if is_hi else 0.7, zorder=3,
            )
            ax.add_patch(p)
            ax.text(xx + cell_w / 2, yy + cell_h / 2, grid_txt[r][c],
                    ha="center", va="center", fontsize=7.0,
                    fontweight="bold" if is_hi else "semibold", color=INK, zorder=4)
    ax.text(mx0 - 0.08, my0 + 1.5 * cell_h + gap, "risk", ha="center", va="center",
            rotation=90, fontsize=6.4, color=INK_SOFT, style="italic")

    # Tiny PASS seal cleanly beside risk matrix (zero overlap!)
    px_s, py_s = 13.16, my0 + 1.5 * cell_h + gap
    badge = FancyBboxPatch(
        (px_s - 0.24, py_s - 0.14), 0.48, 0.28,
        boxstyle="round,pad=0.0,rounding_size=0.06",
        fc="#DDF0E7", ec=STATE, lw=1.35, zorder=4,
    )
    ax.add_patch(badge)
    ax.text(px_s, py_s, "PASS", ha="center", va="center", fontsize=6.8,
            fontweight="bold", color="#005B42", zorder=5)

    ax.text(12.26, sub_y, "NLME · VPC · V&V 40 / ICH M15", ha="center", va="center",
            fontsize=7.3, color=INK_SOFT, family="monospace")

    # Quiet bottom-right note matching Blog banner
    ax.text(13.72, 0.22, "15 interactive browser modules · simulated data",
            ha="right", va="bottom", fontsize=6.5, style="italic", color=INK_SOFT)

    fig.savefig(out_path, dpi=240, facecolor=PAPER)
    plt.close(fig)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
