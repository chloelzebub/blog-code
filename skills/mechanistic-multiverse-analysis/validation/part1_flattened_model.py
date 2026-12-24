"""Tumor growth under treatment in mice. Volume in mm^3, time in days, concentration in ug/mL."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

T_DATA = np.array([0, 2, 4, 6, 7, 8, 10, 12, 14], float)
V_CONTROL = np.array([83, 160, 335, 540, 600, 790, 960, 1350, 1480], float)
V_TREATED = np.array([78, 181, 300, 498, 650, 640, 520, 410, 430], float)
DOSE_DAYS = (7, 8, 9, 10, 11)
DOSE_UG = 250.0


def tumor_conc(t, dose_days, dose_ug):
    c = 0.0
    for d in dose_days:
        if t >= d:
            tau = t - d
            c += dose_ug / 250.0 * (6.1 * np.exp(-9.5 * tau) + 0.42 * np.exp(-0.71 * tau) - 6.52 * np.exp(-480.0 * tau))
    return c


def rhs(t, y, p, dose_days, dose_ug):
    x, d1 = y
    V = max(x + d1, 1e-9)
    growth = p["a"] * np.log(p["K"] / V)
    kill = p["k"] * tumor_conc(t, dose_days, dose_ug)
    dx = growth * x - kill * x
    dd1 = kill * x - p["kt"] * d1
    return [dx, dd1]


def simulate(p, times, dose_days=DOSE_DAYS, dose_ug=DOSE_UG):
    times = np.asarray(times, float)
    y = np.array([p["V0"], 0.0])
    out = {0.0: y.sum()}
    breaks = sorted({0.0, times[-1]} | {float(d) for d in dose_days if d < times[-1]})
    for a, b in zip(breaks[:-1], breaks[1:]):
        te = np.unique(np.append(times[(times > a) & (times <= b)], b))
        s = solve_ivp(rhs, (a, b), y, args=(p, dose_days, dose_ug), method="LSODA", t_eval=te, rtol=1e-8, atol=1e-10)
        y = s.y[:, -1]
        for ti, vi in zip(s.t, s.y.sum(axis=0)):
            out[round(float(ti), 8)] = vi
    return np.array([out[round(float(t), 8)] for t in times])


NAMES = ["V0", "a", "K", "k", "kt"]
START = dict(V0=80.0, a=0.12, K=3000.0, k=0.9, kt=0.8)
LOW = dict(V0=20, a=0.005, K=300, k=0.01, kt=0.05)
HIGH = dict(V0=300, a=3.0, K=1e5, k=10.0, kt=10.0)


def residuals(theta):
    p = {n: 10 ** v for n, v in zip(NAMES, theta)}
    rc = np.log(V_CONTROL) - np.log(simulate(p, T_DATA, dose_days=()))
    rt = np.log(V_TREATED) - np.log(simulate(p, T_DATA))
    return np.concatenate([rc, rt]) / 0.10


def fit():
    x0 = np.log10([START[n] for n in NAMES])
    lo = np.log10([LOW[n] for n in NAMES])
    hi = np.log10([HIGH[n] for n in NAMES])
    s = least_squares(residuals, x0, bounds=(lo, hi))
    return {n: 10 ** v for n, v in zip(NAMES, s.x)}, 2 * s.cost


if __name__ == "__main__":
    p, chi2 = fit()
    print("fitted:", {k: round(v, 4) for k, v in p.items()}, "chi2", round(chi2, 2))
    print("day 42 volume, treated:", round(float(simulate(p, [0.0, 42.0])[-1]), 1))
    print("day 42 volume, 500 ug x5:", round(float(simulate(p, [0.0, 42.0], dose_ug=500.0)[-1]), 1))
