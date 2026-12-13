# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=1.26", "scipy>=1.11", "matplotlib>=3.8", "pillow>=10"]
# ///
"""twin experiment, part 2 (sketch lane): identifiability by design, and how many modes a
fit needs as a function of the earliest sample time. uses the modal model from twin_fit.py.

run: uv run twin_sweeps.py     writes results/twin_identifiability.csv, results/twin_sweep.csv
                                and figures/fig4b_identifiability_draft.*, figures/fig4c_modes_needed_draft.*
"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
import twin_fit as tf                                     # noqa: E402

D0, K0 = tf.D_TRUE, tf.K_TRUE
TRUTH_M = 400


# ---------- identifiability from the Fisher information ----------
def sensitivities(t, r, M=TRUTH_M, h=1e-5):
    """d c / d log D and d c / d log k at the truth, by central differences."""
    cols = []
    for j in range(2):
        p_up, p_dn = np.log([D0, K0]), np.log([D0, K0])
        p_up[j] += h; p_dn[j] -= h
        up = tf.modal(t, r, *np.exp(p_up), M); dn = tf.modal(t, r, *np.exp(p_dn), M)
        cols.append(((up - dn) / (2 * h)).ravel())
    return np.column_stack(cols)


def fisher_summary(t, r, sigma):
    S = sensitivities(t, r)
    F = S.T @ S / sigma ** 2
    cov = np.linalg.inv(F)
    se = np.sqrt(np.diag(cov))
    corr = cov[0, 1] / (se[0] * se[1])
    # weakest direction: eigenvector of F with the smallest eigenvalue, in (log D, log k)
    w, v = np.linalg.eigh(F)
    weak = v[:, 0] / np.abs(v[:, 0]).max()
    return se, corr, weak, w[0] / w[1]


ID_DESIGNS = {
    "two radii, t 0.1-0.8": (np.array([0.10, 0.15, 0.20, 0.30, 0.50, 0.80]), np.array([0.0, 0.5])),
    "center, t 0.1-0.8": (np.array([0.10, 0.15, 0.20, 0.30, 0.50, 0.80]), np.array([0.0])),
    "center, t 0.1-0.3": (np.array([0.10, 0.14, 0.18, 0.22, 0.26, 0.30]), np.array([0.0])),
    "two radii, t 0.005-0.15": (np.array([0.005, 0.01, 0.02, 0.04, 0.08, 0.15]), np.array([0.0, 0.5])),
    "center, t 0.005-0.15": (np.array([0.005, 0.01, 0.02, 0.04, 0.08, 0.15]), np.array([0.0])),
}


def identifiability(sigma=tf.SIGMA, n_seeds=20):
    """Fisher summary plus real fits (10 modes) for each design."""
    rng = np.random.default_rng(7)
    rows = []
    for name, (t, r) in ID_DESIGNS.items():
        se, corr, weak, ratio = fisher_summary(t, r, sigma)
        truth = tf.modal(t, r, D0, K0, TRUTH_M)
        fits = []
        for _ in range(n_seeds):
            y = truth + sigma * rng.standard_normal(truth.shape)
            res = least_squares(lambda p: ((tf.modal(t, r, *np.exp(p), 10) - y) / sigma).ravel(),
                                x0=np.log([0.5, 8.0]))
            fits.append(np.exp(res.x))
        fits = np.array(fits)
        lam1 = fits[:, 0] * np.pi ** 2 + fits[:, 1]
        phi2 = fits[:, 1] / fits[:, 0]
        rows.append(dict(design=name, se_logD=se[0], se_logk=se[1], corr=corr,
                         weak_dir=f"({weak[0]:+.2f} logD, {weak[1]:+.2f} logk)", eig_ratio=ratio,
                         fit_D_sd=fits[:, 0].std(), fit_k_sd=fits[:, 1].std(),
                         fit_lam1_cv=lam1.std() / lam1.mean(), fit_phi2_cv=phi2.std() / phi2.mean()))
    return rows


def scale_identifiability(sigma=tf.SIGMA):
    """relative standard errors of lambda_1 = D pi^2 + k and of k/D, with data in absolute units
    or in arbitrary units (an unknown scale factor fitted alongside D and k, as for imaging)."""
    t = np.array([0.10, 0.15, 0.20, 0.30, 0.50, 0.80])
    rows = []
    for depths, r in [("center only", np.array([0.0])), ("center and r = 0.5", np.array([0.0, 0.5]))]:
        for units, scaled in [("absolute", False), ("arbitrary", True)]:
            def f(p):
                c = tf.modal(t, r, np.exp(p[0]), np.exp(p[1]), TRUTH_M).ravel()
                return c * np.exp(p[2]) if scaled else c
            p0 = np.array([np.log(D0), np.log(K0), 0.0]); n = 3 if scaled else 2
            S = np.column_stack([(f(p0 + e) - f(p0 - e)) / 2e-5 for e in np.eye(3)[:n] * 1e-5])
            cov = np.linalg.inv(S.T @ S / sigma ** 2)
            g_lam = np.r_[D0 * np.pi ** 2, K0, np.zeros(n - 2)] / (D0 * np.pi ** 2 + K0)
            g_phi = np.r_[-1.0, 1.0, np.zeros(n - 2)]
            rows.append(dict(depths=depths, units=units, rel_se_lam1=float(np.sqrt(g_lam @ cov @ g_lam)),
                             rel_se_k_over_D=float(np.sqrt(g_phi @ cov @ g_phi))))
    return rows


# ---------- modes needed vs earliest sample time ----------
T_MINS = np.geomspace(0.002, 0.2, 9)
MS = list(range(1, 16))
SIGMAS = [0.01, 0.05]


def rule_modes(t_min, sigma, phi2=K0 / D0):
    """good-enough rule: (M+1)^2 pi^2 + phi^2 >= ln(1/eps)/t, with eps = sigma."""
    need = (np.log(1 / sigma) / t_min - phi2) / np.pi ** 2
    return max(1, int(np.ceil(np.sqrt(max(need, 0)) - 1)))


def sweep(n_seeds=20):
    rng = np.random.default_rng(11)
    rows = []
    for sigma in SIGMAS:
        for t_min in T_MINS:
            t = np.geomspace(t_min, 0.8, 6)
            truth = tf.modal(t, tf.R_OBS, D0, K0, TRUTH_M)
            noise = sigma * rng.standard_normal((n_seeds,) + truth.shape)   # same draws for every M
            for M in MS:
                logk = []
                for s in range(n_seeds):
                    y = truth + noise[s]
                    res = least_squares(lambda p: ((tf.modal(t, tf.R_OBS, *np.exp(p), M) - y) / sigma).ravel(),
                                        x0=np.log([0.5, 8.0]))
                    logk.append(res.x[1])
                logk = np.array(logk)
                rows.append(dict(sigma=sigma, t_min=t_min, M=M,
                                 bias_logk=logk.mean() - np.log(K0), sd_logk=logk.std()))
        print(f"sigma {sigma} done")
    return rows


def modes_needed(rows):
    """smallest M whose bias in log k is under half the noise spread (taken from M = 15),
    and stays there for every larger M."""
    out = []
    for sigma in SIGMAS:
        for t_min in T_MINS:
            sub = sorted([r for r in rows if r["sigma"] == sigma and r["t_min"] == t_min], key=lambda r: r["M"])
            spread = sub[-1]["sd_logk"]
            ok = [abs(r["bias_logk"]) < 0.5 * spread for r in sub]
            m_star = next((sub[i]["M"] for i in range(len(sub)) if all(ok[i:])), np.nan)
            out.append(dict(sigma=sigma, t_min=t_min, M_needed=m_star, M_rule=rule_modes(t_min, sigma)))
    return out


def write_csv(path, rows):
    import csv
    keys = list(rows[0])
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for r in rows:
            w.writerow([f"{r[k]:.6g}" if isinstance(r[k], float) else r[k] for k in keys])


def figure(sc, need):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use()

    # modes needed vs earliest sample time
    fig, ax = figstyle.figure("single", height=2.6)
    colors = {0.01: "#0072B2", 0.05: "#E69F00"}
    tt = np.geomspace(T_MINS[0], T_MINS[-1], 200)
    for sigma in SIGMAS:
        sub = [r for r in need if r["sigma"] == sigma]
        ax.plot([r["t_min"] for r in sub], [r["M_needed"] for r in sub], "o", color=colors[sigma], ms=4)
        ax.plot(tt, [rule_modes(x, sigma) for x in tt], color=colors[sigma], linewidth=1, drawstyle="steps-post")
        ax.annotate(f"noise {int(sigma * 100)}%", (sub[1]["t_min"] * 1.15, sub[1]["M_needed"] + 0.4),
                    color=colors[sigma], fontsize=7)
    ax.set_xscale("log")
    ax.set_xlabel("Earliest sample time (R²/D)")
    ax.set_ylabel("Modes needed for unbiased k")
    ax.annotate("dots: fits    lines: good-enough rule", (0.98, 0.98), xycoords="axes fraction",
                ha="right", va="top", fontsize=7, color="#555555")
    figstyle.save(fig, "fig4c_modes_needed_draft", outdir=tf.POST / "figures")

    # what each design can identify
    fig, ax = figstyle.figure("single", height=2.4)
    labels = [f"{r['depths'].replace(' and r = 0.5', ' + mid')}, {r['units']} units" for r in sc]
    y = np.arange(len(sc))
    ax.hlines(y, [100 * r["rel_se_lam1"] for r in sc], [100 * r["rel_se_k_over_D"] for r in sc],
              color="#CCCCCC", linewidth=0.8)
    ax.plot([100 * r["rel_se_lam1"] for r in sc], y, "o", color="#0072B2", ms=4)
    ax.plot([100 * r["rel_se_k_over_D"] for r in sc], y, "o", color="#D55E00", ms=4)
    ax.set_yticks(y, labels); ax.invert_yaxis()
    ax.set_xscale("log"); ax.set_xlabel("Relative standard error (%)")
    ax.set_xlim(1, 100); ax.set_xticks([1, 3, 10, 30, 100], ["1", "3", "10", "30", "100"])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.annotate("decay rate D\u03c0\u00b2 + k", (100 * sc[1]["rel_se_lam1"], 1), xytext=(0, 6),
                textcoords="offset points", ha="center", fontsize=7, color="#0072B2")
    ax.annotate("k / D", (100 * sc[1]["rel_se_k_over_D"], 1), xytext=(0, 6),
                textcoords="offset points", ha="center", fontsize=7, color="#D55E00")
    figstyle.save(fig, "fig4b_identifiability_draft", outdir=tf.POST / "figures")


def main():
    out = tf.POST / "results"
    id_rows = identifiability()
    write_csv(out / "twin_identifiability.csv", id_rows)
    print(f"\n{'design':26s} {'SE logD':>8s} {'SE logk':>8s} {'corr':>6s}  weakest direction        {'CV lam1':>8s} {'CV phi2':>8s}")
    for r in id_rows:
        print(f"{r['design']:26s} {r['se_logD']:8.3f} {r['se_logk']:8.3f} {r['corr']:6.3f}  {r['weak_dir']:24s} "
              f"{r['fit_lam1_cv']:8.4f} {r['fit_phi2_cv']:8.4f}")

    sc = scale_identifiability()
    write_csv(out / "twin_scale_identifiability.csv", sc)
    print()
    for r in sc:
        print(f"{r['depths']:20s} {r['units']:10s} rel SE lam1 {r['rel_se_lam1']:.3f}   rel SE k/D {r['rel_se_k_over_D']:.3f}")

    rows = sweep()
    write_csv(out / "twin_sweep.csv", rows)
    need = modes_needed(rows)
    write_csv(out / "twin_modes_needed.csv", need)
    print(f"\n{'sigma':>6s} {'t_min':>8s} {'fit':>4s} {'rule':>5s}")
    for r in need:
        print(f"{r['sigma']:6.2f} {r['t_min']:8.4f} {r['M_needed']:4} {r['M_rule']:5d}")
    figure(sc, need)


if __name__ == "__main__":
    main()
