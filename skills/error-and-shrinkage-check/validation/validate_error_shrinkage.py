"""Planted-truth validation for the error-and-shrinkage-check skill.

Checks three core diagnostics on synthetic data (numpy/scipy only):
  1. Fan check: additive vs. proportional residual weighting on 15% CV PK data.
  2. BLQ check: M1 (drop BLQ) vs. M3 (exact censored likelihood) recovery of k_e.
  3. Shrinkage check: 12-patient cohort EBE shrinkage under dense vs. sparse sampling.

Run from any working directory:
    python skills/error-and-shrinkage-check/validation/validate_error_shrinkage.py
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.special import log_ndtr
from scipy.stats import spearmanr


def check1_residual_fan() -> dict:
    rng = np.random.default_rng(7)
    t = np.repeat(np.array([0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 12.0, 24.0]), 8)
    y_true = 100.0 * np.exp(-0.18 * t)
    cv = 0.15
    y_obs = y_true * (1.0 + rng.normal(0.0, cv, size=t.size))
    r_add = y_obs - y_true
    r_prop = (y_obs - y_true) / (cv * y_true)
    rho_add = float(spearmanr(y_true, np.abs(r_add)).statistic)
    rho_prop = float(spearmanr(y_true, np.abs(r_prop)).statistic)
    return {
        "rho_add": rho_add,
        "rho_prop": rho_prop,
        "passed": rho_add > 0.45 and abs(rho_prop) < 0.25,
    }


def check2_blq_m1_vs_m3() -> dict:
    rng = np.random.default_rng(123)
    c0_true, ke_true, sigma, lloq = 10.0, 0.35, 0.60, 1.2
    t = np.repeat(np.linspace(0.5, 12.0, 16), 4)
    y_latent = c0_true * np.exp(-ke_true * t) + rng.normal(0.0, sigma, size=t.size)
    is_blq = y_latent < lloq
    pct_blq = 100.0 * float(np.mean(is_blq))

    # M1: drop BLQ samples
    t_obs, y_obs = t[~is_blq], y_latent[~is_blq]
    def nll_m1(p):
        c0, ke, sig = np.exp(p)
        r = y_obs - c0 * np.exp(-ke * t_obs)
        return float(0.5 * np.sum((r / sig) ** 2 + 2.0 * np.log(sig)))

    res_m1 = minimize(nll_m1, np.log([8.0, 0.25, 0.5]), method="Nelder-Mead")
    assert res_m1.success, res_m1.message
    ke_m1 = float(np.exp(res_m1.x[1]))

    # M3: include exact P(y < LLOQ) = Phi((LLOQ - y_pred)/sigma)
    t_blq = t[is_blq]
    def nll_m3(p):
        c0, ke, sig = np.exp(p)
        r = y_obs - c0 * np.exp(-ke * t_obs)
        ll_obs = -0.5 * np.sum((r / sig) ** 2 + 2.0 * np.log(sig))
        ll_blq = np.sum(log_ndtr((lloq - c0 * np.exp(-ke * t_blq)) / sig))
        return float(-(ll_obs + ll_blq))

    res_m3 = minimize(nll_m3, np.log([8.0, 0.25, 0.5]), method="Nelder-Mead")
    assert res_m3.success, res_m3.message
    ke_m3 = float(np.exp(res_m3.x[1]))

    err_m1 = abs(ke_m1 - ke_true) / ke_true
    err_m3 = abs(ke_m3 - ke_true) / ke_true
    return {
        "pct_blq": pct_blq,
        "ke_true": ke_true,
        "ke_m1": ke_m1,
        "ke_m3": ke_m3,
        "rel_err_m1": err_m1,
        "rel_err_m3": err_m3,
        "passed": pct_blq > 15.0 and err_m3 < err_m1 and err_m3 < 0.12,
    }


def check3_ebe_shrinkage() -> dict:
    true_eta = np.array([-0.42, -0.28, -0.21, -0.14, -0.09, -0.03, 0.04, 0.11, 0.18, 0.25, 0.31, 0.40])
    omega, sigma = 0.25, 0.85

    def bio(t, eta):
        ka, ke = 0.30, 1.20
        c = 80.0 * (ka / (ke - ka)) * (np.exp(-ka * t) - np.exp(-ke * t))
        im = min(0.95, 0.55 * np.exp(eta))
        return 20.0 * (1.0 - im * c / (c + 1.9))

    def run_design(times: np.ndarray, seed: int) -> float:
        rng = np.random.default_rng(seed)
        ebes = []
        for et in true_eta:
            y_obs = np.array([bio(ti, et) for ti in times]) + rng.normal(0.0, sigma, size=times.size)
            def obj(e):
                r = y_obs - np.array([bio(ti, e) for ti in times])
                return float(0.5 * np.sum((r / sigma) ** 2) + 0.5 * (e / omega) ** 2)
            res = minimize_scalar(obj, bounds=(-1.0, 1.0), method="bounded")
            assert res.success, res.message
            ebes.append(float(res.x))
        return 1.0 - float(np.std(ebes, ddof=1)) / omega

    sh_dense = run_design(np.array([1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 14.0, 18.0]), seed=42)
    sh_sparse = run_design(np.array([13.0]), seed=42)
    return {
        "shrink_dense": sh_dense,
        "shrink_sparse": sh_sparse,
        "passed": sh_dense < 0.20 and sh_sparse > 0.25,
    }


def main() -> None:
    c1 = check1_residual_fan()
    c2 = check2_blq_m1_vs_m3()
    c3 = check3_ebe_shrinkage()
    print("=== Check 1: Residual fan test (15% proportional CV) ===")
    print(f"Spearman(|r|, y_pred): additive={c1['rho_add']:.3f}, proportional={c1['rho_prop']:.3f}   PASS={c1['passed']}")
    print("\n=== Check 2: BLQ censoring (M1 drop vs M3 likelihood) ===")
    print(f"BLQ={c2['pct_blq']:.1f}% | ke_true={c2['ke_true']:.3f}, M1={c2['ke_m1']:.3f} (err {100*c2['rel_err_m1']:.1f}%), "
          f"M3={c2['ke_m3']:.3f} (err {100*c2['rel_err_m3']:.1f}%)   PASS={c2['passed']}")
    print("\n=== Check 3: 12-subject EBE eta-shrinkage ===")
    print(f"Dense (8/pt)={c3['shrink_dense']:.2f}, Sparse (1/pt @ 13h)={c3['shrink_sparse']:.2f}   PASS={c3['passed']}")
    assert c1["passed"] and c2["passed"] and c3["passed"], "One or more validation checks failed"
    print("\nALL VALIDATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
