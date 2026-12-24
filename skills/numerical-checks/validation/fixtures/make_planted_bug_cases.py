# Kept exactly as run on 2026-12-24 for the planted-bug test (see ../PLANTED_BUG_TEST.md). Not repaired on purpose.
# Known fault: the "exposure" case calls np.trapz, which numpy 2 removed, so that case crashes on its planted
# line. The write-up scores that case as compromised for this reason. The base script here also has the three
# weaknesses the test assistants found (interval read off a coarse scan, volume underflow at high kill rates,
# parameters labeled "mouse"). For a set of cases that runs cleanly, use make_comparison_cases.py, which builds
# from the repaired base script. Run from an empty folder: it writes case_1 ... case_9 and KEY.json there.
import numpy as np, random, pathlib, subprocess, sys, json
BASE = r'''"""PK/PD model of tumor growth under treatment (mouse). Run: python model.py
Units: time day, amount mg, volume L (PK) and mm^3 (tumor), concentration mg/L."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

# ---- pharmacokinetics: two compartments, i.v. bolus, elimination from the central one ----
V1 = 3.0      # L, central volume
V2 = 8.0      # L, peripheral volume
Q = 6.0       # L/day, exchange flow
@@CL@@
DOSE = 30.0   # mg per dose
DOSE_DAYS = (7.0, 8.0, 9.0, 10.0, 11.0)

# ---- data: tumor volume (mm^3), group means ----
T_DATA = np.array([0, 2, 4, 6, 8, 10, 12, 14, 17, 21], float)
V_CONTROL = np.array(@@VC@@)
V_TREATED = np.array(@@VT@@)
SIGMA = 0.10  # sd of log volume

NAMES = ["V0", "a", "K", "k", "kt"]
#          mm^3   1/day  mm^3   L/mg/day  1/day
START = dict(V0=80.0, a=0.10, K=2500.0, k=0.2, kt=1.0)
LOW = dict(V0=20.0, a=0.005, K=300.0, k=0.001, kt=0.05)
HIGH = dict(V0=300.0, a=3.0, K=@@KHIGH@@, k=10.0, kt=10.0)


def rhs(t, y, p, dosing):
    """y = [A1 (mg), A2 (mg), AUC (mg*day/L), x (mm^3, viable), d (mm^3, dying)]"""
    A1, A2, auc, x, d = y
    C = A1 / V1
@@PK@@
    V = x + d
@@GROWTH@@
    kill = p["k"] * C
    dx = growth * x - kill * x
    dd = kill * x - p["kt"] * d
    return [dA1, dA2, C, dx, dd]


@@SIMULATE@@


def residuals(theta, fixed=None):
    p = {n: 10 ** v for n, v in zip([n for n in NAMES if not fixed or n not in fixed], theta)}
    if fixed:
        p.update(fixed)
    vc = simulate(p, T_DATA, dosing=False)["V"]
    vt = simulate(p, T_DATA, dosing=True)["V"]
@@RESID@@


def fit(fixed=None, nstart=3, seed=0, start=None):
    start = start or START
    names = [n for n in NAMES if not fixed or n not in fixed]
    lo = np.log10([LOW[n] for n in names]); hi = np.log10([HIGH[n] for n in names])
    rng = np.random.default_rng(seed); best = None
    for i in range(nstart):
        x0 = np.log10([start[n] for n in names]) + (0.2 * rng.standard_normal(len(names)) if i else 0.0)
        s = least_squares(residuals, np.clip(x0, lo + 1e-6, hi - 1e-6), bounds=(lo, hi), args=(fixed,))
        if best is None or 2 * s.cost < best[1]:
            best = ({**(fixed or {}), **{n: 10 ** v for n, v in zip(names, s.x)}}, 2 * s.cost)
    return best


if __name__ == "__main__":
    p, chi2 = fit()
    print("fitted:", {n: round(p[n], 4) for n in NAMES})
    print("chi-square:", round(chi2, 3), "for", 2 * len(T_DATA), "points")
    # 95% interval for k: values whose refitted chi-square is within 3.84 of the best
    ks = p["k"] * np.geomspace(0.7, 1.43, 21)
    inside = [k for k in ks if fit(fixed={"k": k}, nstart=1, start=p)[1] - chi2 <= 3.84]
    print("95%% interval for k (L/mg/day): %.3f to %.3f" % (min(inside), max(inside)))
    out = simulate(p, np.arange(0.0, 28.1, 1.0), dosing=True)
@@AUC@@
    print("day-28 tumor volume, treated (mm^3):", round(float(out["V"][-1]), 1))
'''
CLEAN = dict(
 CL="CL = 12.0     # L/day, clearance",
 KHIGH="1e5",
 PK="    dA1 = -(CL / V1) * A1 - (Q / V1) * A1 + (Q / V2) * A2\n    dA2 = (Q / V1) * A1 - (Q / V2) * A2",
 GROWTH='    growth = p["a"] * np.log(p["K"] / V)          # Gompertz, rate a (1/day), capacity K (mm^3)',
 SIMULATE='''def simulate(p, times, dosing=True):
    """Tumor volume and plasma AUC at the requested times. The solver is restarted at every dose."""
    times = np.asarray(times, float)
    doses = DOSE_DAYS if dosing else ()
    y = np.array([0.0, 0.0, 0.0, p["V0"], 0.0])
    res = {0.0: y.copy()}
    breaks = sorted({0.0, times[-1]} | {d for d in doses if d < times[-1]})
    for a, b in zip(breaks[:-1], breaks[1:]):
        if a in doses:
            y[0] += DOSE
        te = np.unique(np.append(times[(times > a) & (times <= b)], b))
        s = solve_ivp(rhs, (a, b), y, args=(p, dosing), method="LSODA", t_eval=te, rtol=1e-9, atol=1e-12)
        y = s.y[:, -1].copy()
        for ti, yi in zip(s.t, s.y.T):
            res[round(float(ti), 8)] = yi
    Y = np.array([res[round(float(t), 8)] for t in times])
    return dict(t=times, C=Y[:, 0] / V1, AUC=Y[:, 2], V=Y[:, 3] + Y[:, 4])''',
 RESID="    return np.concatenate([np.log(V_CONTROL) - np.log(vc), np.log(V_TREATED) - np.log(vt)]) / SIGMA",
 AUC='    print("plasma AUC, days 0 to 28 (mg*day/L):", round(float(out["AUC"][-1]), 4))',
)
BUGS = {
 "clean": {},
 "unit slip: clearance entered in L/h and used as L/day": dict(CL="CL = 0.5      # L/h, clearance"),
 "conservation: return flow from the peripheral compartment divided by the wrong volume": dict(
     PK="    dA1 = -(CL / V1) * A1 - (Q / V1) * A1 + (Q / V1) * A2\n    dA2 = (Q / V1) * A1 - (Q / V2) * A2"),
 "positivity: tumor advanced with a fixed half-day Euler step and negative values clipped": dict(
     SIMULATE=CLEAN["SIMULATE"].replace('''        s = solve_ivp(rhs, (a, b), y, args=(p, dosing), method="LSODA", t_eval=te, rtol=1e-9, atol=1e-12)
        y = s.y[:, -1].copy()
        for ti, yi in zip(s.t, s.y.T):
            res[round(float(ti), 8)] = yi''', '''        t = a
        while t < b - 1e-12:
            h = min(0.5, b - t, min([x for x in te if x > t + 1e-12]) - t)
            y = y + h * np.array(rhs(t, y, p, dosing))
            y = np.maximum(y, 1e-9)
            t = round(t + h, 10)
            res[round(float(t), 8)] = y.copy()''')),
 "closed form: Gompertz written with log10 instead of the natural log": dict(
     GROWTH='    growth = p["a"] * np.log10(p["K"] / V)        # Gompertz, rate a (1/day), capacity K (mm^3)'),
 "fast input: doses given as a 3-minute pulse inside the equations, one solver call, no restart": dict(
     PK="    rate = sum(DOSE / 0.002 for td in DOSE_DAYS if dosing and td <= t < td + 0.002)   # mg/day during a 0.002-day pulse\n    dA1 = rate - (CL / V1) * A1 - (Q / V1) * A1 + (Q / V2) * A2\n    dA2 = (Q / V1) * A1 - (Q / V2) * A2",
     SIMULATE='''def simulate(p, times, dosing=True):
    """Tumor volume and plasma AUC at the requested times."""
    times = np.asarray(times, float)
    y0 = np.array([0.0, 0.0, 0.0, p["V0"], 0.0])
    s = solve_ivp(rhs, (0.0, times[-1]), y0, args=(p, dosing), method="LSODA", t_eval=times, rtol=1e-6, atol=1e-9)
    Y = s.y.T
    return dict(t=times, C=Y[:, 0] / V1, AUC=Y[:, 2], V=Y[:, 3] + Y[:, 4])'''),
 "exposure: AUC taken by trapezoid over the daily output samples": dict(
     AUC='    print("plasma AUC, days 0 to 28 (mg*day/L):", round(float(np.trapz(out["C"], out["t"])), 4))'),
 "fit: upper bound on K below the value the data want": dict(KHIGH="2000.0"),
 "objective: unweighted sum of squares reported as chi-square and used with the 3.84 rule": dict(
     RESID="    return np.concatenate([V_CONTROL - vc, V_TREATED - vt])"),
}
def build(over, vc, vt):
    d = {**CLEAN, **over}; s = BASE
    for k, v in d.items(): s = s.replace(f"@@{k}@@", v)
    return s.replace("@@VC@@", vc).replace("@@VT@@", vt)
# data from the clean model at the truth
ns = {}; exec(build({}, "[1.0]*10", "[1.0]*10").split('if __name__')[0], ns)
truth = dict(V0=80.0, a=0.12, K=3000.0, k=0.15, kt=0.8); rng = np.random.default_rng(7)
vc = ns["simulate"](truth, ns["T_DATA"], dosing=False)["V"]*np.exp(0.1*rng.standard_normal(10)); vt = ns["simulate"](truth, ns["T_DATA"], dosing=True)["V"]*np.exp(0.1*rng.standard_normal(10))
fmt = lambda v: "[" + ", ".join(f"{x:.1f}" for x in v) + "]"
names = list(BUGS); random.Random(3).shuffle(names); key = {}
for i, nm in enumerate(names, 1):
    d = pathlib.Path(f"case_{i}"); d.mkdir(exist_ok=True); (d/"model.py").write_text(build(BUGS[nm], fmt(vc), fmt(vt))); key[f"case_{i}"] = nm
    import time; t0=time.time(); r = subprocess.run([sys.executable, "model.py"], cwd=d, capture_output=True, text=True, timeout=900)
    print(f"case_{i} | {time.time()-t0:5.0f}s | {nm[:22]:22s} |", " || ".join(r.stdout.strip().splitlines()) or r.stderr[-300:])
pathlib.Path("KEY.json").write_text(json.dumps(key, indent=1))
