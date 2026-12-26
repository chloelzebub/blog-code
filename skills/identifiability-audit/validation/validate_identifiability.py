"""Planted-truth validation for the identifiability-audit skill.

Runs three synthetic cases (no external data, zero dependencies beyond numpy/scipy):
  1. Oral 1-compartment PK flip-flop symmetry (structural non-identifiability).
  2. Indirect-response baseline scaling trap (k_in, k_out collinearity).
  3. Oral PK -> Biomarker E_max: low-dose only vs. two-dose design
     (collinearity of I_max and IC50 and the profile likelihood for IC50).

Run from any working directory:
    python skills/identifiability-audit/validation/validate_identifiability.py
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize, brentq


def oral_pk(t: np.ndarray, dose: float, V: float, F: float, ka: float, ke: float) -> np.ndarray:
    return (F * dose / V) * (ka / (ka - ke)) * (np.exp(-ke * t) - np.exp(-ka * t))


def idr_biomarker(t: np.ndarray, dose: float, Imax: float, IC50: float,
                  V: float = 0.25, R0: float = 20.0, ka: float = 0.30, ke: float = 1.20) -> np.ndarray:
    c = oral_pk(t, dose=dose, V=V, F=1.0, ka=ka, ke=ke)
    return R0 * (1.0 - Imax * c / (c + IC50))


def collinearity_index(S: np.ndarray) -> float:
    """Brun et al. (2001) collinearity index gamma = 1 / sigma_min(S_norm)."""
    norms = np.linalg.norm(S, axis=0)
    if np.any(norms < 1e-12):
        return float("inf")
    Sn = S / norms
    svals = np.linalg.svd(Sn, compute_uv=False)
    return float(1.0 / svals[-1]) if svals[-1] > 1e-15 else float("inf")


def case1_flip_flop() -> dict:
    t = np.linspace(0.0, 24.0, 97)
    dose, V, F, ka, ke = 20.0, 0.25, 1.0, 0.30, 1.20
    y1 = oral_pk(t, dose, V, F, ka, ke)
    # Swap ka <-> ke and rescale F/V by (ka / ke)
    F_swap = F * (ka / ke)
    y2 = oral_pk(t, dose, V, F_swap, ke, ka)
    max_diff = float(np.max(np.abs(y1 - y2)))
    return {"max_diff": max_diff, "passed": max_diff < 1e-12}


def case2_turnover_scaling() -> dict:
    # At steady state with zero drug, R(t) = k_in / k_out; scaling both together leaves R(t) identical.
    t = np.linspace(0.0, 24.0, 25)
    k_in, k_out = 4.0, 0.20  # ratio R0 = 20.0
    eps = 1e-5
    r = lambda ki, ko: np.full_like(t, ki / ko)
    d_ki = (r(k_in * np.exp(eps), k_out) - r(k_in * np.exp(-eps), k_out)) / (2 * eps)
    d_ko = (r(k_in, k_out * np.exp(eps)) - r(k_in, k_out * np.exp(-eps))) / (2 * eps)
    S = np.column_stack([d_ki, d_ko])
    gamma = collinearity_index(S)
    # Also verify exact invariance when scaling both by 5x
    diff_5x = float(np.max(np.abs(r(k_in, k_out) - r(5.0 * k_in, 5.0 * k_out))))
    return {"gamma": gamma, "diff_5x": diff_5x, "passed": gamma > 1e6 and diff_5x == 0.0}


def fit_emax_profile(t: np.ndarray, doses: list[float], y_obs: list[np.ndarray],
                     sigma: float, true_Imax: float = 0.55, true_IC50: float = 1.9):
    def nll2(log_p):
        im, ic = np.exp(log_p)
        if im >= 0.99 or ic <= 0.01 or ic > 100.0:
            return 1e12
        sse = 0.0
        for d, y in zip(doses, y_obs):
            r = y - idr_biomarker(t, d, im, ic)
            sse += float(np.sum(r * r))
        return sse / (sigma * sigma)

    res = minimize(nll2, np.log([true_Imax, true_IC50]), method="Nelder-Mead",
                   options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 4000})
    assert res.success, res.message
    best_nll2 = float(res.fun)
    im_hat, ic_hat = np.exp(res.x)

    # Collinearity gamma on log-parameters (Imax, IC50) at the truth
    eps = 1e-5
    def stack(im, ic):
        return np.concatenate([idr_biomarker(t, d, im, ic) for d in doses])
    d_im = (stack(true_Imax * np.exp(eps), true_IC50) - stack(true_Imax * np.exp(-eps), true_IC50)) / (2 * eps)
    d_ic = (stack(true_Imax, true_IC50 * np.exp(eps)) - stack(true_Imax, true_IC50 * np.exp(-eps))) / (2 * eps)
    gamma = collinearity_index(np.column_stack([d_im, d_ic]))

    # Profile IC50 across grid (re-optimizing Imax)
    # Keep the original grid and regression check so readers can repeat the published run.
    ic_grid = np.geomspace(0.3, 25.0, 65)
    prof_delta = []
    def profile(ic_fix):
        def obj_im(x):
            im = np.exp(x[0])
            if im <= 0.01 or im >= 0.99:
                return 1e12
            sse = sum(float(np.sum((y - idr_biomarker(t, d, im, ic_fix)) ** 2)) for d, y in zip(doses, y_obs))
            return sse / (sigma * sigma)
        r_fix = minimize(obj_im, [np.log(im_hat)], method="Nelder-Mead",
                         options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 1000})
        assert r_fix.success, r_fix.message
        return float(r_fix.fun) - best_nll2

    for ic_fix in ic_grid:
        prof_delta.append(profile(ic_fix))

    # Locate both crossings independently of the coarse accepted grid points.
    def excess(ic):
        return profile(ic) - 3.84

    left = brentq(excess, 0.05, ic_hat)
    right = brentq(excess, ic_hat, 25.0)
    assert left < ic_hat < right
    assert max(abs(excess(x)) for x in (left, right)) < 1e-6
    prof_delta = np.array(prof_delta)
    in_ci = ic_grid[prof_delta <= 3.84]
    ci_lo = float(in_ci[0]) if len(in_ci) else float("nan")
    ci_hi = float(in_ci[-1]) if len(in_ci) else float("nan")
    hit_lower = bool(prof_delta[0] <= 3.84)
    hit_upper = bool(prof_delta[-1] <= 3.84)
    return {
        "crossings": (left, right),
        "Imax_hat": float(im_hat),
        "IC50_hat": float(ic_hat),
        "gamma": gamma,
        "IC50_ci_lo": ci_lo,
        "IC50_ci_hi": ci_hi,
        "hit_lower_bound": hit_lower,
        "hit_upper_bound": hit_upper,
    }


def case3_design_comparison() -> dict:
    rng = np.random.default_rng(42)
    t = np.array([0.25, 0.5, 1.0, 2.0, 4.0, 6.0, 10.0, 14.0])
    sigma = 0.65
    y_low = [idr_biomarker(t, 2.0, 0.55, 1.9) + rng.normal(0.0, sigma, size=t.size)]
    rng2 = np.random.default_rng(42)
    y_two = [
        idr_biomarker(t, 2.0, 0.55, 1.9) + rng2.normal(0.0, sigma, size=t.size),
        idr_biomarker(t, 20.0, 0.55, 1.9) + rng2.normal(0.0, sigma, size=t.size),
    ]
    peak_low = float(np.max(oral_pk(np.linspace(0, 24, 500), 2.0, 0.25, 1.0, 0.30, 1.20)))
    peak_high = float(np.max(oral_pk(np.linspace(0, 24, 500), 20.0, 0.25, 1.0, 0.30, 1.20)))
    low_res = fit_emax_profile(t, [2.0], y_low, sigma)
    two_res = fit_emax_profile(t, [2.0, 20.0], y_two, sigma)
    # Historical coarse-grid criterion. Report separately from the refined result.
    passed = (
        low_res["gamma"] > two_res["gamma"]
        and (low_res["hit_upper_bound"] or (low_res["IC50_ci_hi"] - low_res["IC50_ci_lo"]) > 3.0 * (two_res["IC50_ci_hi"] - two_res["IC50_ci_lo"]))
        and not two_res["hit_upper_bound"] and not two_res["hit_lower_bound"]
    )
    return {
        "peak_ratio_low": peak_low / 1.9,
        "peak_ratio_high": peak_high / 1.9,
        "low_dose": low_res,
        "two_dose": two_res,
        "passed": passed,
    }


def main() -> None:
    c1 = case1_flip_flop()
    c2 = case2_turnover_scaling()
    c3 = case3_design_comparison()
    print("=== Case 1: Oral PK flip-flop symmetry ===")
    print(f"max |y1 - y2| = {c1['max_diff']:.3e}   PASS={c1['passed']}")
    print("\n=== Case 2: IDR baseline scaling trap (k_in, k_out) ===")
    print(f"gamma = {c2['gamma']:.3e}, diff_5x = {c2['diff_5x']:.3e}   PASS={c2['passed']}")
    print("\n=== Case 3: Oral PK -> Biomarker E_max (1 dose vs 2 doses) ===")
    print(f"peak/IC50: low={c3['peak_ratio_low']:.2f}x, high={c3['peak_ratio_high']:.2f}x")
    lo, tw = c3["low_dose"], c3["two_dose"]
    print(f"Low dose only : Imax={lo['Imax_hat']:.3f}, IC50={lo['IC50_hat']:.3f}, gamma={lo['gamma']:.2f}, "
          f"95% grid=[{lo['IC50_ci_lo']:.2f}, {lo['IC50_ci_hi']:.2f}], hit_lower={lo['hit_lower_bound']}, hit_upper={lo['hit_upper_bound']}")
    print(f"Two doses     : Imax={tw['Imax_hat']:.3f}, IC50={tw['IC50_hat']:.3f}, gamma={tw['gamma']:.2f}, "
          f"95% grid=[{tw['IC50_ci_lo']:.2f}, {tw['IC50_ci_hi']:.2f}], hit_lower={tw['hit_lower_bound']}, hit_upper={tw['hit_upper_bound']}")
    print(f"Original grid regression PASS={c3['passed']}")
    a, b = lo["crossings"]
    c, d = tw["crossings"]
    ratio = (b-a)/(d-c)
    print(f"Refined 95% crossings: one dose [{a:.4f}, {b:.4f}], two doses [{c:.4f}, {d:.4f}]")
    print(f"Width ratio {ratio:.3f}. More than threefold after refinement? {ratio > 3}")
    assert d-c < b-a
    assert c < 1.9 < d
    assert c1["passed"] and c2["passed"] and c3["passed"], "One or more validation checks failed"
    print("\nSymmetry checks and original grid regression passed. See the refined width ratio above.")


if __name__ == "__main__":
    main()
