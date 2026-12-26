"""Planted-truth validation for the mcmc-diagnostics skill.

Runs three 4-chain random-walk Metropolis-Hastings checks (numpy/scipy only):
  1. Well-tuned chain: low split-Rhat, healthy acceptance, recovers planted truth.
  2. Badly tuned (too-large) sticky chain: triggers Rhat/n_eff warning.
  3. Sparse vs. dense data: posterior contraction distinguishes prior- vs data-dominated fits.

Run from any working directory:
    python skills/mcmc-diagnostics/validation/validate_mcmc.py
"""
from __future__ import annotations

import numpy as np
from scipy.stats import norm, rankdata


def pk_curve(t: np.ndarray, log_ka: float, ke: float = 1.2, dose: float = 20.0, V: float = 0.25) -> np.ndarray:
    ka = np.exp(log_ka)
    return (dose / V) * (ka / (ka - ke)) * (np.exp(-ke * t) - np.exp(-ka * t))


def rank_normalized_split_rhat(chains: np.ndarray) -> float:
    """Simplified rank-normalized split-Rhat (Vehtari et al. 2021) for shape (M, N)."""
    m, n = chains.shape
    half = n // 2
    split = np.vstack([chains[:, :half], chains[:, half:2 * half]])
    flat = split.ravel()
    ranks = (rankdata(flat) - 0.375) / (flat.size + 0.25)
    z = norm.ppf(ranks).reshape(split.shape)
    chain_means = np.mean(z, axis=1)
    w = float(np.mean(np.var(z, axis=1, ddof=1)))
    b = float(half * np.var(chain_means, ddof=1))
    if w < 1e-12:
        return float("inf")
    var_hat = ((half - 1) / half) * w + (1 / half) * b
    return float(np.sqrt(var_hat / w))


def ess_basic(chains: np.ndarray) -> float:
    """Simple multi-chain lag-autocorrelation ESS (truncate at the first nonpositive lag)."""
    m, n = chains.shape
    chain_vars = np.var(chains, axis=1, ddof=1)
    w = float(np.mean(chain_vars))
    if w < 1e-12:
        return 0.0
    max_lag = min(100, n // 4)
    rho_sum = 0.0
    for k in range(1, max_lag):
        covs = []
        for c in chains:
            x = c - np.mean(c)
            covs.append(float(np.dot(x[:-k], x[k:]) / (n - 1)))
        rho = float(np.mean(covs)) / w
        if rho <= 0.0:
            break
        rho_sum += rho
    return float((m * n) / (1.0 + 2.0 * rho_sum))


def run_rwmh(t: np.ndarray, y_obs: np.ndarray, sigma: float, prior_mu: float, prior_sd: float,
             step: float, n_iter: int = 2400, burn: int = 400, seed: int = 0):
    rng = np.random.default_rng(seed)
    starts = np.array([-2.2, -1.6, -0.8, -0.2])

    def log_post(log_ka: float) -> float:
        if abs(log_ka) > 3.5 or abs(np.exp(log_ka) - 1.2) < 1e-4:
            return -np.inf
        r = y_obs - pk_curve(t, log_ka)
        lp = -0.5 * ((log_ka - prior_mu) / prior_sd) ** 2
        ll = -0.5 * float(np.sum((r / sigma) ** 2))
        return lp + ll

    chains = np.zeros((4, n_iter - burn))
    acc_rates = []
    for c_idx, x0 in enumerate(starts):
        x = float(x0)
        lp = log_post(x)
        acc = 0
        for i in range(n_iter):
            prop = x + rng.normal(0.0, step)
            lp_prop = log_post(prop)
            if np.log(rng.random()) < (lp_prop - lp):
                x, lp = prop, lp_prop
                acc += 1
            if i >= burn:
                chains[c_idx, i - burn] = x
        acc_rates.append(acc / n_iter)
    return chains, float(np.mean(acc_rates))


def main() -> None:
    true_log_ka = np.log(0.30)
    sigma = 1.2
    rng = np.random.default_rng(19)
    t_dense = np.array([0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0])
    y_dense = pk_curve(t_dense, true_log_ka) + rng.normal(0.0, sigma, size=t_dense.size)

    # 1. Healthy well-tuned chain (optimal 1D RWMH step ~ 2.38 * post_sd)
    ch_ok, acc_ok = run_rwmh(t_dense, y_dense, sigma, prior_mu=-1.2, prior_sd=0.8, step=0.17, seed=1)
    rhat_ok = rank_normalized_split_rhat(ch_ok)
    ess_ok = ess_basic(ch_ok)
    lo, hi = np.quantile(ch_ok, [0.025, 0.975])
    contr_dense = 1.0 - float(np.var(ch_ok)) / (0.8 ** 2)
    pass1 = (rhat_ok <= 1.01) and (ess_ok >= 400) and (lo <= true_log_ka <= hi) and (0.20 <= acc_ok <= 0.50)

    # 2. Sticky poorly tuned chain (step too huge)
    ch_bad, acc_bad = run_rwmh(t_dense, y_dense, sigma, prior_mu=-1.2, prior_sd=0.8, step=3.5, seed=2)
    rhat_bad = rank_normalized_split_rhat(ch_bad)
    ess_bad = ess_basic(ch_bad)
    pass2 = (acc_bad < 0.05) and (rhat_bad > 1.05 or ess_bad < 250)

    # 3. Sparse noisy data -> lower contraction (prior dominates more)
    t_sparse = np.array([10.0])
    y_sparse = pk_curve(t_sparse, true_log_ka) + np.array([0.8])
    ch_sp, _ = run_rwmh(t_sparse, y_sparse, sigma=3.0, prior_mu=-1.2, prior_sd=0.8, step=0.6, seed=3)
    contr_sparse = 1.0 - float(np.var(ch_sp)) / (0.8 ** 2)
    pass3 = contr_dense > contr_sparse + 0.30

    print("=== Check 1: Well-tuned 4-chain RWMH ===")
    print(f"acc={acc_ok:.2f}, split-Rhat={rhat_ok:.4f}, ESS={ess_ok:.0f}, "
          f"95% CrI=[{lo:.3f}, {hi:.3f}] (truth={true_log_ka:.3f})   PASS={pass1}")
    print("\n=== Check 2: Sticky poorly tuned chain (step=3.5) ===")
    print(f"acc={acc_bad:.3f}, split-Rhat={rhat_bad:.4f}, ESS={ess_bad:.0f}   PASS={pass2}")
    print("\n=== Check 3: Posterior contraction (dense vs sparse) ===")
    print(f"dense={contr_dense:.3f}, sparse={contr_sparse:.3f}   PASS={pass3}")
    assert pass1 and pass2 and pass3, "One or more validation checks failed"
    print("\nALL VALIDATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
