"""A mechanistic multiverse for tumor growth under treatment.

Every assumption that could reasonably go another way is a notch or a switch:
  growth law        exponential | logistic | Gompertz | power law          (notch, 4)
  drug effect       linear (log-kill) | saturating (Emax)                   (notch, 2)
  damage chain      0 | 1 | 3 transit compartments before death             (notch, 3)
  resistance        no | yes: a fraction of cells the drug does not touch   (switch, 2)
48 model structures in all. Parameters within each structure are the sliders.

The drug concentration in the tumor comes from post 02's six-compartment garden (linear PK, so a
dose of D ug is the 250 ug curve times D/250). Units: volume mm^3, time days, concentration ug/mL.

State: x = proliferating sensitive cells, r = resistant cells, d_1..d_n = damaged cells in transit.
Tumor volume V = x + r + sum(d). With r_g(V) the per-volume growth rate of the growth law,
    x' = r_g(V) x - kill(C) x
    r' = r_g(V) r
    d_1' = kill(C) x - kt d_1,   d_j' = kt (d_{j-1} - d_j)          (n >= 1; with n = 0 killed cells vanish)
"""
from __future__ import annotations

import itertools
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

POST = Path(__file__).resolve().parents[1]
GARDEN = POST.parent / "02-compartmental-gardening" / "code"

GROWTH = ("exponential", "logistic", "Gompertz", "power law")
EFFECT = ("linear", "Emax")
TRANSIT = (0, 1, 3)
RESIST = (False, True)

# ---- the experiment (synthetic) ----
T_DATA = np.array([0, 2, 4, 6, 7, 8, 10, 12, 14], float)    # days; both arms measured to day 14
DOSE_DAYS = (7, 8, 9, 10, 11)
DOSE_UG = 250.0
SIGMA = 0.10                   # sd of log group-mean volume (calipers, a group of about 6 mice)
T_END = 42.0
DT_OFF, DT_ON = 0.05, 1 / 72  # days: step without drug, and within a day of a dose (20 min)

# the hidden truth: one structure, one parameter set
TRUTH = dict(growth="Gompertz", effect="Emax", transit=1, resist=False,
             params=dict(V0=80.0, a=0.12, K=3000.0, Emax=2.5, EC50=1.0, kt=0.8))


@dataclass(frozen=True)
class Structure:
    growth: str
    effect: str
    transit: int
    resist: bool

    @property
    def name(self):
        return f"{self.growth} | {self.effect} | n={self.transit} | {'resist' if self.resist else 'no resist'}"

    def params(self):
        """parameter names and (low, high) bounds; fitted on a log scale."""
        p = [("V0", (20, 300))]
        p += {"exponential": [("a", (0.01, 2.0))],
              "logistic": [("a", (0.01, 3.0)), ("K", (300, 1e5))],
              "Gompertz": [("a", (0.005, 3.0)), ("K", (300, 1e5))],
              "power law": [("a", (0.01, 10.0)), ("gamma", (0.2, 1.0))]}[self.growth]
        p += [("k", (0.01, 10.0))] if self.effect == "linear" else [("Emax", (0.05, 20.0)), ("EC50", (0.01, 50.0))]
        if self.transit:
            p += [("kt", (0.05, 10.0))]
        if self.resist:
            p += [("fR", (1e-3, 0.5))]
        return p


def all_structures():
    return [Structure(g, e, n, r) for g, e, n, r in itertools.product(GROWTH, EFFECT, TRANSIT, RESIST)]


# ---- time grid and drug input ----
def grid(t_end=T_END, dose_days=DOSE_DAYS):
    on = np.zeros(int(round(t_end / DT_ON)) + 1, bool)
    pts = [0.0]
    t = 0.0
    while t < t_end - 1e-12:
        near = any(d - 1e-9 <= t < d + 1.0 for d in dose_days)
        h = DT_ON if near else DT_OFF
        t = min(t + h, t_end)
        pts.append(round(t, 10))
    return np.array(pts)


@lru_cache(maxsize=16)
def _conc_cached(t_key, doses):
    sys.path.insert(0, str(GARDEN))
    import garden as G
    t = np.array(t_key)
    six = G.ladder(True)[8][2]
    out = np.zeros_like(t)
    for day, ug in doses:
        names, A = G.simulate(six, (t - day) * 1440.0, dose=ug, into="blood")
        c = G.tissue_conc(six, names, A, "tumor")
        out += np.where(t >= day, c, 0.0)
    return out


def concentration(t, doses):
    """tumor concentration (ug/mL) at times t (days) for doses [(day, ug), ...]."""
    return _conc_cached(tuple(np.round(t, 10)), tuple(doses))


def schedule(days=DOSE_DAYS, ug=DOSE_UG):
    return tuple((float(d), float(ug)) for d in days)


# ---- simulation: batched RK4 over parameter sets, with the drug exposure of each step integrated exactly ----
def fine_grid(t_end, dose_days):
    """times dense enough to integrate the concentration: log-spaced after every dose (the tumor
    concentration peaks about 3 min after a bolus), plus the step grid."""
    after = np.geomspace(1e-5, 1.0, 300)                     # days after a dose: 0.9 s to 1 day
    pts = [grid(t_end, dose_days)] + [d + after for d in dose_days]
    tf = np.unique(np.round(np.concatenate(pts), 10))
    return tf[tf <= t_end]


def _rates(s: Structure, P):
    g = s.growth
    a = P["a"]

    def rg(V):
        if g == "exponential":
            return np.broadcast_to(a, V.shape)
        if g == "logistic":
            return a * (1 - V / P["K"])
        if g == "Gompertz":
            return a * np.log(P["K"] / V)
        return a * V ** (P["gamma"] - 1)

    if s.effect == "linear":
        def kill(C):
            return P["k"][:, None] * C[None, :]
    else:
        def kill(C):
            return P["Emax"][:, None] * C[None, :] / (P["EC50"][:, None] + C[None, :])
    return rg, kill


def simulate(s: Structure, theta, doses=schedule(), t_end=T_END, t_out=None):
    """tumor volume for a batch of parameter vectors theta (B x p, natural units).
    Returns (t, V) with V of shape (B, len(t)); t is the step grid, or t_out if given.

    Numerics: the concentration changes in minutes and the tumor in days. Sampling the concentration
    at the RK4 stages of a 20-min step misses part of each peak, so the kill rate of each step is
    its exact average over the step (the kill rate integrated on a fine grid, divided by the step),
    and RK4 then advances growth, kill and transit with that rate."""
    theta = np.atleast_2d(np.asarray(theta, float))
    names = [n for n, _ in s.params()]
    P = {n: theta[:, i] for i, n in enumerate(names)}
    rg, kill = _rates(s, P)
    kt = P.get("kt", None)
    n = s.transit
    fR = P.get("fR", np.zeros(theta.shape[0]))
    dose_days = [d for d, _ in doses]
    t = grid(t_end, dose_days)
    B = theta.shape[0]
    if doses:
        tf = fine_grid(t_end, dose_days)
        kf = kill(concentration(tf, doses))                                   # B x len(tf)
        cum = np.concatenate([np.zeros((B, 1)), np.cumsum(0.5 * (kf[:, 1:] + kf[:, :-1]) * np.diff(tf), axis=1)], axis=1)
        idx = np.searchsorted(tf, t)                                           # step grid is a subset of tf
        kbar = np.diff(cum[:, idx], axis=1) / np.diff(t)                       # B x (len(t) - 1)
    else:
        kbar = np.zeros((B, len(t) - 1))
    y = np.zeros((B, 2 + n))
    y[:, 0] = (1 - fR) * P["V0"]
    y[:, 1] = fR * P["V0"]

    def f(y, k):
        V = np.maximum(y.sum(axis=1), 1e-9)
        r = rg(V)
        kx = k * y[:, 0]
        dy = np.empty_like(y)
        dy[:, 0] = r * y[:, 0] - kx
        dy[:, 1] = r * y[:, 1]
        if n:
            dy[:, 2] = kx - kt * y[:, 2]
            for j in range(3, 2 + n):
                dy[:, j] = kt * (y[:, j - 1] - y[:, j])
        return dy

    V = np.empty((B, len(t)))
    V[:, 0] = y.sum(axis=1)
    for i in range(len(t) - 1):
        h = t[i + 1] - t[i]
        k = kbar[:, i]
        k1 = f(y, k); k2 = f(y + 0.5 * h * k1, k); k3 = f(y + 0.5 * h * k2, k); k4 = f(y + h * k3, k)
        y = np.maximum(y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4), 0.0)
        V[:, i + 1] = y.sum(axis=1)
    if t_out is None:
        return t, V
    return np.asarray(t_out), np.stack([np.interp(t_out, t, v) for v in V])


# ---- data ----
def truth_structure():
    return Structure(TRUTH["growth"], TRUTH["effect"], TRUTH["transit"], TRUTH["resist"])


def truth_theta():
    s = truth_structure()
    return np.array([TRUTH["params"][n] for n, _ in s.params()])


def make_data(seed=1):
    """group-mean volumes, control and treated, with lognormal noise. Returns dict of arrays."""
    rng = np.random.default_rng(seed)
    s, th = truth_structure(), truth_theta()
    _, vc = simulate(s, th, doses=(), t_end=T_DATA[-1], t_out=T_DATA)
    _, vt = simulate(s, th, doses=schedule(), t_end=T_DATA[-1], t_out=T_DATA)
    return dict(t=T_DATA, control=vc[0] * np.exp(rng.normal(0, SIGMA, T_DATA.size)),
                treated=vt[0] * np.exp(rng.normal(0, SIGMA, T_DATA.size)))


# ---- fitting ----
def residuals(s, theta, data):
    th = np.atleast_2d(theta)
    _, vc = simulate(s, th, doses=(), t_end=data["t"][-1], t_out=data["t"])
    _, vt = simulate(s, th, doses=schedule(), t_end=data["t"][-1], t_out=data["t"])
    rc = (np.log(np.maximum(vc, 1e-9)) - np.log(data["control"])) / SIGMA
    rt = (np.log(np.maximum(vt, 1e-9)) - np.log(data["treated"])) / SIGMA
    return np.concatenate([rc, rt], axis=1)          # B x 2T


def fit(s, data, starts=6, seed=0, fixed=None):
    """multistart least squares on log parameters, with any parameters in `fixed` held at the given
    values (a profile). Returns (theta_hat, chi2, J, free): theta_hat in natural units for all
    parameters, J the Jacobian of the scaled residuals with respect to the free log parameters,
    free a boolean mask over the parameters."""
    from scipy.optimize import least_squares
    fixed = fixed or {}
    names, bounds = zip(*s.params())
    free = np.array([n not in fixed for n in names])
    lo_all, hi_all = np.log([b[0] for b in bounds]), np.log([b[1] for b in bounds])
    lo, hi = lo_all[free], hi_all[free]
    base = np.array([np.log(fixed.get(n, 1.0)) for n in names])
    rng = np.random.default_rng(seed)
    eps = 1e-4

    def full(lp):
        lp = np.atleast_2d(lp)
        out = np.tile(base, (lp.shape[0], 1))
        out[:, free] = lp
        return out

    def fun(lp):
        return residuals(s, np.exp(full(lp)), data)[0]

    def jac(lp):
        batch = np.vstack([lp] + [lp + eps * e for e in np.eye(len(lp))])
        R = residuals(s, np.exp(full(batch)), data)
        return ((R[1:] - R[0]) / eps).T

    best = None
    for i in range(starts):
        x0 = lo + rng.uniform(0.2, 0.8, len(lo)) * (hi - lo)
        if i == 0:   # one start near the middle of every range
            x0 = 0.5 * (lo + hi)
        try:
            r = least_squares(fun, x0, jac=jac, bounds=(lo, hi), method="trf", max_nfev=80, x_scale="jac")
        except Exception:
            continue
        if best is None or r.cost < best.cost:
            best = r
    return np.exp(full(best.x)[0]), 2 * best.cost, jac(best.x), free


def profiles(s):
    """the sliders swept by profiling, so the set is not limited to the basin around one best fit:
    EC50 for a saturating effect (does the data allow saturation?), and the resistant fraction."""
    out = []
    if s.effect == "Emax":
        out += [{"EC50": float(v)} for v in np.geomspace(0.05, 20, 8)]
    if s.resist:
        out += [{"fR": float(v)} for v in (0.01, 0.03, 0.1, 0.3)]
    return out


def sample_set(s, theta_hat, J, data, chi2_cut, free=None, n_draw=300, keep=40, seed=0):
    """parameter sets of structure s with chi2 <= chi2_cut, drawn from the Laplace approximation
    around a fit (covariance (J^T J)^-1 on the free log parameters, inflated 4x to reach the edges)."""
    rng = np.random.default_rng(seed)
    names, bounds = zip(*s.params())
    free = np.ones(len(names), bool) if free is None else free
    lo, hi = np.log([b[0] for b in bounds]), np.log([b[1] for b in bounds])
    cov = np.linalg.pinv(J.T @ J + 1e-6 * np.eye(J.shape[1]))
    lp0 = np.log(theta_hat)
    d = rng.multivariate_normal(np.zeros(free.sum()), 4.0 * cov, size=n_draw, check_valid="ignore")
    draws = np.tile(lp0, (n_draw, 1))
    draws[:, free] += d
    draws = np.clip(draws, lo, hi)
    draws = np.vstack([lp0, draws])
    chi2 = (residuals(s, np.exp(draws), data) ** 2).sum(axis=1)
    ok = np.where(chi2 <= chi2_cut)[0][:keep]
    return np.exp(draws[ok]), chi2[ok]


# ---- the questions asked after the data end ----
T_OUT = np.round(np.arange(0, T_END + 1e-9, 0.05), 10)

def predictions(s, theta):
    """per parameter set: Q1 control volume at day 28; Q2 days from the last dose until the treated
    tumor regrows to its volume at the first dose (censored at day 42); Q3 day-21 volume with all
    1250 ug on day 7 over day-21 volume with 5 x 250 ug daily (below 1: one big dose wins);
    Q4 smallest treated volume (nadir) over volume at the first dose."""
    th = np.atleast_2d(theta)
    t = T_OUT
    _, vc = simulate(s, th, doses=(), t_out=t)
    _, vt = simulate(s, th, doses=schedule(), t_out=t)
    _, v1 = simulate(s, th, doses=schedule((7,), 5 * DOSE_UG), t_out=t)
    q1 = np.array([np.interp(28, t, v) for v in vc])
    v7 = np.array([np.interp(7, t, v) for v in vt])
    q2 = np.full(len(th), T_END - DOSE_DAYS[-1])
    for b, v in enumerate(vt):
        after = (t > DOSE_DAYS[-1]) & (v >= v7[b])
        if after.any():
            q2[b] = t[np.argmax(after)] - DOSE_DAYS[-1]
    q3 = np.array([np.interp(21, t, a) / np.interp(21, t, b) for a, b in zip(v1, vt)])
    win = (t >= 7)
    q4 = vt[:, win].min(axis=1) / v7
    return dict(control_day28=q1, regrowth_days=q2, single_over_daily_day21=q3, nadir_ratio=q4)
