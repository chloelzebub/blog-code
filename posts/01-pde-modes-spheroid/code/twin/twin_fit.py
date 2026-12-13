# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=1.26", "scipy>=1.11", "matplotlib>=3.8", "pillow>=10"]
# ///
"""twin experiment (sketch lane): fit the full model and the modal model to the same
synthetic data, and compare speed, accuracy and bias.

everything is dimensionless: radius R = 1, time in units of R^2/D_true.
truth: D = 1, k = 4 (Thiele modulus phi = 2), bath = 1, empty ball at t = 0.

data: concentration at the center and at r = 0.5, at six times, plus gaussian noise.
models fitted (parameters log D and log k):
  grid   N = 50 shells, solved with solve_ivp (the "PDE" route)
  modes  M continuum modes sin(n pi r)/r, evaluated in closed form

run: uv run twin_fit.py            writes results/twin_results.csv and figures/fig4_twin_draft.*
"""
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
POST = HERE.parents[1]
sys.path.insert(0, os.environ.get("FIGSTYLE_PATH", str(Path.home() / "tools/figstyle/python")))

D_TRUE, K_TRUE, SIGMA = 1.0, 4.0, 0.01
R_OBS = np.array([0.0, 0.5])
DESIGNS = {
    "early": np.array([0.005, 0.01, 0.02, 0.04, 0.08, 0.15]),
    "late": np.array([0.10, 0.15, 0.20, 0.30, 0.50, 0.80]),
}
N_SEEDS = 20

# ---------- the modal model (continuum sphere modes) ----------
def steady(r, D, k):
    phi = np.sqrt(k / D)
    r = np.maximum(r, 1e-12)
    return np.sinh(phi * r) / (r * np.sinh(phi))


def mode(n, r):
    r = np.asarray(r, float)
    out = np.empty_like(r)
    small = r < 1e-12
    out[small] = n * np.pi                                 # limit of sin(n pi r)/r at r = 0
    out[~small] = np.sin(n * np.pi * r[~small]) / r[~small]
    return out


def coefficient(n, D, k):
    """a_n for an empty ball: project u0 = -c_ss onto mode n with weight r^2 (closed form).
    from the integral of sinh(phi r) sin(n pi r) over (0, 1)."""
    return 2 * (-1) ** n * n * np.pi / (k / D + (n * np.pi) ** 2)


def modal(t, r, D, k, M):
    """c(r, t) with M modes; rows = radii, columns = times."""
    t = np.asarray(t)[None, :]
    c = steady(r, D, k)[:, None] * np.ones_like(t)
    for n in range(1, M + 1):
        lam = -(D * (n * np.pi) ** 2 + k)
        c = c + coefficient(n, D, k) * mode(n, r)[:, None] * np.exp(lam * t)
    return c


# ---------- the grid model (shells, same as exercise 1) ----------
def grid_matrix(N, D, k):
    h = 1.0 / N
    r_out = h * np.arange(1, N + 1); r_in = r_out - h; r = 0.5 * (r_in + r_out)
    V = 4 / 3 * np.pi * (r_out ** 3 - r_in ** 3)
    a_in, a_out = 4 * np.pi * r_in ** 2, 4 * np.pi * r_out ** 2
    A = np.zeros((N, N)); b = np.zeros(N)
    for i in range(N):
        if i > 0:
            g = D * a_in[i] / (h * V[i]); A[i, i - 1] += g; A[i, i] -= g
        if i < N - 1:
            g = D * a_out[i] / (h * V[i]); A[i, i + 1] += g; A[i, i] -= g
        else:
            g = D * a_out[i] / (h / 2 * V[i]); A[i, i] -= g; b[i] = g
        A[i, i] -= k
    return A, b, r


def grid(t, r_obs, D, k, N=50):
    A, b, r = grid_matrix(N, D, k)
    sol = solve_ivp(lambda tt, c: A @ c + b, (0, t[-1]), np.zeros(N), t_eval=t,
                    method="BDF", jac=A, rtol=1e-6, atol=1e-9)
    return np.array([np.interp(ro, r, sol.y[:, j]) for ro in r_obs for j in range(len(t))]).reshape(len(r_obs), len(t))


# ---------- fitting ----------
def fit(model, t, y, M=None):
    calls = {"n": 0}

    def resid(p):
        calls["n"] += 1
        D, k = np.exp(p)
        pred = model(t, R_OBS, D, k, M) if M else model(t, R_OBS, D, k)
        return ((pred - y) / SIGMA).ravel()

    t0 = time.perf_counter()
    res = least_squares(resid, x0=np.log([0.5, 8.0]), method="trf")
    secs = time.perf_counter() - t0
    D, k = np.exp(res.x)
    J = res.jac
    try:
        cov = np.linalg.inv(J.T @ J)
        corr = cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])
    except np.linalg.LinAlgError:
        corr = np.nan
    return D, k, secs, calls["n"], corr


def main():
    rows = []
    rng = np.random.default_rng(2026)
    truth = {name: modal(t, R_OBS, D_TRUE, K_TRUE, 400) for name, t in DESIGNS.items()}
    for name, t in DESIGNS.items():
        for seed in range(N_SEEDS):
            y = truth[name] + SIGMA * rng.standard_normal(truth[name].shape)
            for label, model, M in [("grid N=50", grid, None), ("1 mode", modal, 1), ("2 modes", modal, 2),
                                    ("3 modes", modal, 3), ("10 modes", modal, 10)]:
                if label == "grid N=50" and seed >= 5:
                    continue                                   # the grid is slow; 5 seeds are enough
                D, k, secs, n, corr = fit(model, t, y, M)
                rows.append((name, seed, label, D, k, secs, n, corr))
        print(f"design {name} done")

    out = POST / "results"; out.mkdir(exist_ok=True)
    with open(out / "twin_results.csv", "w") as f:
        f.write("design,seed,model,D_hat,k_hat,fit_seconds,model_calls,corr_logD_logk\n")
        for r in rows:
            f.write(",".join(str(x) for x in r) + "\n")

    # one model evaluation, timed on its own
    t = DESIGNS["late"]
    timing = {}
    for label, fn in [("grid N=50", lambda: grid(t, R_OBS, 1.0, 4.0)),
                      ("3 modes", lambda: modal(t, R_OBS, 1.0, 4.0, 3)),
                      ("10 modes", lambda: modal(t, R_OBS, 1.0, 4.0, 10))]:
        reps = 5 if label.startswith("grid") else 200
        t0 = time.perf_counter()
        for _ in range(reps):
            fn()
        timing[label] = (time.perf_counter() - t0) / reps
    with open(out / "twin_timing.csv", "w") as f:
        f.write("model,seconds_per_evaluation\n")
        for k, v in timing.items():
            f.write(f"{k},{v}\n")

    summarize(rows, timing)
    figure(rows, timing)


def summarize(rows, timing):
    import collections
    g = collections.defaultdict(list)
    for name, seed, label, D, k, secs, n, corr in rows:
        g[(name, label)].append((D, k, secs, corr))
    print(f"\n{'design':6s} {'model':10s} {'D (true 1)':>16s} {'k (true 4)':>16s} {'fit s':>7s} {'corr':>6s}")
    for (name, label), v in g.items():
        v = np.array(v)
        print(f"{name:6s} {label:10s} {v[:,0].mean():7.3f} ± {v[:,0].std():5.3f} {v[:,1].mean():7.3f} ± {v[:,1].std():5.3f} "
              f"{v[:,2].mean():7.3f} {np.nanmean(v[:,3]):6.2f}")
    print("\nseconds per model evaluation:", {k: f"{v:.2e}" for k, v in timing.items()})


def figure(rows, timing):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        import figstyle
        figstyle.use()
        fig, (a, b) = figstyle.figure("double", height=2.6, rows=1, cols=2)
        save = lambda: figstyle.save(fig, "fig4_twin_draft", outdir=POST / "figures")
        label_panels = lambda: figstyle.label_panels([a, b])
    except ImportError:
        fig, (a, b) = plt.subplots(1, 2, figsize=(7.5, 2.6))
        save = lambda: fig.savefig(POST / "figures" / "fig4_twin_draft.png", dpi=300)
        label_panels = lambda: None
        (POST / "figures").mkdir(exist_ok=True)

    labels = list(timing)
    ms = [timing[l] * 1e3 for l in labels]
    a.hlines(range(len(labels)), 0, ms, color="#CCCCCC", linewidth=0.8)
    a.plot(ms, range(len(labels)), "o", color="#000000", ms=4)
    for i, v in enumerate(ms):
        a.annotate(f"{v:.2g} ms", (v, i), xytext=(5, 0), textcoords="offset points", va="center", fontsize=7)
    a.set_yticks(range(len(labels)), labels)
    a.set_xscale("log"); a.set_xlim(0.01, 300); a.set_xlabel("Time per model run (ms)")
    a.invert_yaxis()

    order = ["1 mode", "2 modes", "3 modes", "10 modes", "grid N=50"]
    colors = {"early": "#D55E00", "late": "#0072B2"}
    for j, design in enumerate(["early", "late"]):
        for i, label in enumerate(order):
            ks = np.array([r[4] for r in rows if r[0] == design and r[2] == label]) / K_TRUE
            if not len(ks):
                continue
            x = i + (j - 0.5) * 0.3
            b.plot(np.full(len(ks), x), ks, "o", color=colors[design], ms=2.5, alpha=0.5, mec="none")
    b.annotate("early sampling (t \u2264 0.15)", (0.15, 30), color=colors["early"], fontsize=7)
    b.annotate("late sampling (t \u2265 0.1)", (2.2, 0.6), color=colors["late"], fontsize=7)
    b.set_yscale("log"); b.set_ylim(0.5, 50)
    b.set_xticks(range(len(order)), order)
    b.set_ylabel("Fitted k / true k")
    try:
        figstyle.reference_line(b, y=1)
    except NameError:
        b.axhline(1, color="#888888", linestyle=(0, (4, 3)), linewidth=0.8)
    label_panels()
    save()


def plot_only():
    import csv
    rows = [(r["design"], int(r["seed"]), r["model"], float(r["D_hat"]), float(r["k_hat"]),
             float(r["fit_seconds"]), int(r["model_calls"]), float(r["corr_logD_logk"]))
            for r in csv.DictReader(open(POST / "results" / "twin_results.csv"))]
    timing = {r["model"]: float(r["seconds_per_evaluation"]) for r in csv.DictReader(open(POST / "results" / "twin_timing.csv"))}
    summarize(rows, timing)
    figure(rows, timing)


if __name__ == "__main__":
    plot_only() if "--plot-only" in sys.argv else main()
