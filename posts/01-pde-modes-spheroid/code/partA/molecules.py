# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=1.26", "scipy>=1.11", "matplotlib>=3.8", "pillow>=10"]
# ///
"""part A (sketch lane): which molecules reach the core of a spheroid, and how fast.

one linear shell model with two species per shell, free (diffuses) and bound (does not):
    d free/dt  = D lap(free) - k_on free + k_off bound - k_free free - q
    d bound/dt =                k_on free - k_off bound - k_bound bound
bath: free = 1 (every concentration is a fraction of the bath). same shells as exercise 1.

molecules (values from notes/cards; R = 200 um reference):
  oxygen       zero-order use q, set by the diffusion limit r_l = 233 um: q = 6 D / r_l^2 (grimes 2014).
               linear (affine) only while the core stays above zero, true for R < r_l.
               scenario: spheroid starts at bath level, consumption switches on at t = 0.
  doxorubicin  free/bound with k_on = k2 C0, k_off = k-2 (groh 2014); linear while free << Kd = 156 uM.
  IgG          trastuzumab (thurber 2007): local binding equilibrium, bound/free = (Ag/eps)/Kd = 260;
               bound antibody internalized at ke. linear only for antibody << Kd = 5 nM.
  paclitaxel   effective D only (venkatasubramanian 2008); no uptake value on the cards yet.

run: uv run molecules.py    writes results/partA_molecules.csv, results/partA_radius_sweep.csv,
                            figures/fig3_molecules_draft.*
"""
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
POST = HERE.parents[1]
UM = 1e-6

# ---------- parameters, each traced to a card ----------
B_IGG = (0.13 / 0.1) / 5e-3                    # (Ag/eps)/Kd = 1.3 uM / 0.005 uM = 260
MOLECULES = {
    "oxygen": dict(D=2e-9, q_from_rl=233 * UM, source="grimesMethodEstimatingOxygen2014",
                   start="bath", what="free"),
    "doxorubicin": dict(D=5.0e-11, k_on=0.90e-6 * 2.6e3, k_off=14.0e-5, source="grohMathematicalComputationalModels2014",
                        start="zero", what="total"),
    "doxorubicin, free": dict(D=5.0e-11, k_on=0.90e-6 * 2.6e3, k_off=14.0e-5,
                              source="grohMathematicalComputationalModels2014", start="zero", what="free"),
    "IgG": dict(D=14e-12 / (1 + B_IGG), k_free=3.3e-5 * B_IGG / (1 + B_IGG), source="thurberTheoreticCriteriaAntibody2007",
                start="zero", what="free"),
    "paclitaxel": dict(D=1.1e-9 * 1e-4, source="venkatasubramanianIntegratingCellcycleProgression2008",
                       start="zero", what="free"),
}
# for IgG, D and k_free above are the effective (local-equilibrium) values:
#   D_eff = D / (1 + B),  k_eff = ke B / (1 + B); total = (1 + B) free.


def build(R, N, D, k_on=0.0, k_off=0.0, k_free=0.0, k_bound=0.0, q=0.0, **_):
    """2N x 2N matrix A and vector b for x = [free_1..free_N, bound_1..bound_N]; dx/dt = A x + b."""
    h = R / N
    r_out = h * np.arange(1, N + 1); r_in = r_out - h
    V = 4 / 3 * np.pi * (r_out ** 3 - r_in ** 3)
    a_in, a_out = 4 * np.pi * r_in ** 2, 4 * np.pi * r_out ** 2
    A = np.zeros((2 * N, 2 * N)); b = np.zeros(2 * N)
    for i in range(N):
        if i > 0:
            g = D * a_in[i] / (h * V[i]); A[i, i - 1] += g; A[i, i] -= g
        if i < N - 1:
            g = D * a_out[i] / (h * V[i]); A[i, i + 1] += g; A[i, i] -= g
        else:
            g = D * a_out[i] / (h / 2 * V[i]); A[i, i] -= g; b[i] = g * 1.0
        A[i, i] -= k_on + k_free
        A[i, N + i] += k_off
        A[N + i, i] += k_on
        A[N + i, N + i] -= k_off + k_bound
        b[i] -= q
    return A, b, 0.5 * (r_in + r_out)


def has_bound(p):
    return p.get("k_on", 0) > 0


def reduce_states(A, b, p, N):
    """drop the bound block when a molecule has no binding (keeps the eigenproblem N x N)."""
    return (A, b) if has_bound(p) else (A[:N, :N], b[:N])


def setup(name, R, N=100):
    p = dict(MOLECULES[name])
    if "q_from_rl" in p:
        p["q"] = 6 * p["D"] / p["q_from_rl"] ** 2      # zero-order use that empties the center exactly at r_l
    A, b, r = build(R, N, **p)
    A, b = reduce_states(A, b, p, N)
    x0 = np.ones(len(b)) if p["start"] == "bath" else np.zeros(len(b))
    if p["start"] == "bath" and has_bound(p):
        x0[N:] = p["k_on"] / p["k_off"]
    return p, A, b, r, x0


def center_readout(p, N, n_states):
    """row vector w so that w @ x is the quantity followed at the center (innermost shell)."""
    w = np.zeros(n_states)
    w[0] = 1.0
    if p["what"] == "total" and has_bound(p):
        w[N] = 1.0
    return w


def modal_parts(A, b, x0):
    lam, V = np.linalg.eig(A)
    lam, V = lam.real, V.real
    order = np.argsort(-lam)
    lam, V = lam[order], V[:, order]
    x_ss = np.linalg.solve(A, -b)
    a = np.linalg.solve(V, x0 - x_ss)
    return lam, V, a, x_ss


def curve_from_parts(parts, t, K=None):
    """center quantity over time from K eigenmodes (all if None), normalized so the start is 0
    and steady state is 1 (fraction of the way there)."""
    lam, V, a, x_ss, w, x0 = parts
    K = len(lam) if K is None else K
    y = w @ x_ss + (w @ V[:, :K] * a[:K]) @ np.exp(np.outer(lam[:K], t))
    y0, yss = w @ x0, w @ x_ss
    return (y - y0) / (yss - y0)


def parts_for(name, R, N=100):
    p, A, b, r, x0 = setup(name, R, N)
    lam, V, a, x_ss = modal_parts(A, b, x0)
    return p, (lam, V, a, x_ss, center_readout(p, N, len(b)), x0)


def center_curve(name, R, t, N=100, K=None):
    return curve_from_parts(parts_for(name, R, N)[1], t, K)


def modes_needed(parts, ts, t_end, eps):
    t_check = np.geomspace(ts, max(t_end, 10 * ts), 200)
    full = curve_from_parts(parts, t_check)
    n = len(parts[0])
    return next((K for K in range(1, n + 1)
                 if np.max(np.abs(curve_from_parts(parts, t_check, K) - full)) < eps), n)


def summary(name, R, eps=0.01, first_samples=(60.0, 600.0, 3600.0)):
    """modes needed are computed on 100 and 200 shells; a count that changes by more than 10%
    between the two is grid-limited and reported as '>50'."""
    p, parts = parts_for(name, R, 100)
    _, parts2 = parts_for(name, R, 200)
    lam, V, a, x_ss, w, x0 = parts
    tt = np.geomspace(1e-2, 1e7, 4000)
    frac = curve_from_parts(parts, tt)
    t90 = tt[np.argmax(frac >= 0.9)] if np.any(frac >= 0.9) else np.nan
    need = []
    for ts in first_samples:
        n1, n2 = modes_needed(parts, ts, 10 * t90, eps), modes_needed(parts2, ts, 10 * t90, eps)
        need.append(str(n2) if abs(n1 - n2) <= 0.1 * n2 and n2 <= 50 else ">50")
    return dict(molecule=name, R_um=R / UM, free_center_ss=float(x_ss[0]), tau_slowest_s=float(1 / abs(lam[0])),
                t90_center_s=float(t90), modes_1min=need[0], modes_10min=need[1], modes_1h=need[2],
                source=p["source"])


def fmt_time(s):
    if not np.isfinite(s):
        return "never"
    for unit, size in [("h", 3600), ("min", 60)]:
        if s >= size:
            return f"{s / size:.3g} {unit}"
    return f"{s:.3g} s"


def write_csv(path, rows):
    import csv
    keys = list(rows[0])
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for r in rows:
            w.writerow([f"{r[k]:.6g}" if isinstance(r[k], float) else r[k] for k in keys])


LABEL_A = {"oxygen": (0.8, "right"), "doxorubicin, free": (0.25, "left"), "doxorubicin": (0.6, "left"),
           "IgG": (0.3, "right"), "paclitaxel": (0.12, "left")}


def figure(R_ref, rows_R):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        import figstyle
        figstyle.use()
        fig, (a, b) = figstyle.figure("double", height=2.7, rows=1, cols=2)
    except ImportError:
        figstyle = None
        fig, (a, b) = plt.subplots(1, 2, figsize=(7.5, 2.7))
    colors = {"oxygen": "#56B4E9", "doxorubicin": "#D55E00", "doxorubicin, free": "#D55E00",
              "IgG": "#009E73", "paclitaxel": "#CC79A7"}
    names = {"doxorubicin": "total", "doxorubicin, free": "doxorubicin, free"}

    t = np.geomspace(0.1, 3e5, 600)
    for name in MOLECULES:
        y = center_curve(name, R_ref, t)
        dashed = name == "doxorubicin, free"
        a.plot(t, y, color=colors[name], linewidth=1.2, linestyle=(0, (4, 2)) if dashed else "-")
        level, side = LABEL_A[name]
        i = np.argmax(y >= level)
        a.annotate(names.get(name, name), (t[i], level), xytext=(5 if side == "right" else -5, 0),
                   textcoords="offset points", fontsize=7, color=colors[name], va="center",
                   ha="left" if side == "right" else "right")
    a.set_xscale("log")
    a.set_xticks([1, 60, 3600, 86400], ["1 s", "1 min", "1 h", "1 day"])
    a.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    a.set_ylim(0, 1.02)
    a.set_xlabel(f"Time (R = {R_ref / UM:.0f} µm)")
    a.set_ylabel("Center: fraction of the way\nto steady state")

    for name in [n for n in MOLECULES if n != "doxorubicin, free"]:
        sub = [r for r in rows_R if r["molecule"] == name]
        b.plot([r["R_um"] for r in sub], [r["free_center_ss"] for r in sub], color=colors[name], linewidth=1.2)
        lab = {"oxygen": (sub[len(sub) // 2], "oxygen", (6, 4)),
               "IgG": (sub[len(sub) // 4], "IgG", (6, 4)),
               "doxorubicin": (sub[len(sub) // 3], "doxorubicin, paclitaxel (no uptake)", (0, -10))}
        if name in lab:
            pt, text, off = lab[name]
            b.annotate(text, (pt["R_um"], pt["free_center_ss"]), xytext=off, textcoords="offset points",
                       fontsize=7, color="#555555" if name == "doxorubicin" else colors[name], va="center")
    b.set_xlabel("Spheroid radius (µm)")
    b.set_ylabel("Free concentration at center\n(fraction of bath)")
    b.set_ylim(-0.02, 1.05)
    if figstyle:
        figstyle.reference_line(b, x=233)
        b.annotate("oxygen limit\n233 µm", (233, 0.35), xytext=(3, 0), textcoords="offset points",
                   fontsize=7, color="#888888")
        figstyle.label_panels([a, b])
        figstyle.save(fig, "fig3_molecules_draft", outdir=POST / "figures")
    else:
        (POST / "figures").mkdir(exist_ok=True)
        fig.savefig(POST / "figures" / "fig3_molecules_draft.png", dpi=300)


def main():
    R_ref = 200 * UM
    rows = [summary(name, R_ref) for name in MOLECULES]
    out = POST / "results"; out.mkdir(exist_ok=True)
    write_csv(out / "partA_molecules.csv", rows)
    print(f"R = 200 um\n{'molecule':18s} {'center ss':>9s} {'slowest tau':>12s} {'center 90%':>11s}  modes needed (1% at center), first sample at 1 min / 10 min / 1 h")
    for r in rows:
        print(f"{r['molecule']:18s} {r['free_center_ss']:9.3f} {fmt_time(r['tau_slowest_s']):>12s} {fmt_time(r['t90_center_s']):>11s}  "
              f"{r['modes_1min']} / {r['modes_10min']} / {r['modes_1h']}")

    rows_R = []
    for name in [n for n in MOLECULES if n != "doxorubicin, free"]:
        for R in np.linspace(50, 230 if name == "oxygen" else 400, 19) * UM:
            p, A, b, r, x0 = setup(name, R, N=80)
            x_ss = np.linalg.solve(A, -b)
            rows_R.append(dict(molecule=name, R_um=R / UM, free_center_ss=x_ss[0], tau_slowest_s=1 / abs(np.linalg.eigvals(A).real.max())))
    write_csv(out / "partA_radius_sweep.csv", rows_R)
    figure(R_ref, rows_R)


if __name__ == "__main__":
    main()
