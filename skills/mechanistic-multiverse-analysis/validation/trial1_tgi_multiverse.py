
"""Trial 1 of the mechanistic-multiverse-analysis skill (2026-12-24).
Model: the tumor growth inhibition structure of Simeoni et al. 2004 (doi 10.1158/0008-5472.CAN-03-2524) with an ASSUMED PK model,
doses and schedule. Data are simulated from one planted configuration with 10% log-normal noise, so the answer is known.
Switchboard (24 configurations): growth law (exp-linear, logistic, Gompertz), kill law (linear, saturating), damage stages (1, 3),
PK detail (1 or 3 compartments, fixed, not fitted). Predictions are scored across a cutoff ladder (chi-square difference 2, 4, 10)
with a shared band of 1.25 (largest over smallest)."""
import itertools, json, pathlib, sys, time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

BOARD = dict(growth=["explin", "logistic", "gompertz"], kill=["linear", "saturating"], stages=[1, 3], pk=["pk1", "pk3"])
DEFAULT = dict(growth="explin", kill="linear", stages=3, pk="pk1")          # the modeler's starting model
TRUTH = dict(growth="explin", kill="saturating", stages=3, pk="pk3")        # planted
TRUE_P = dict(w0=0.1, g1=0.273, g2=0.814, kmax=2.0, c50=2000.0, T=3.0/0.968)
SIGMA, BAND, CUTS = 0.10, 1.25, (2.0, 4.0, 10.0)
Q4D = [(8.0, 30.0), (12.0, 30.0), (16.0, 30.0)]
ARMS = {"control": ([], np.arange(0, 30.1, 2.0)), "treated": (Q4D, np.arange(0, 40.1, 2.0))}
QUESTIONS = {"Q1 day-40 weight, 30 mg/kg every 4 days x3 (in the data)": (Q4D, 40.0),
             "Q2 day-40 weight, 60 mg/kg every 4 days x3 (new dose)": ([(d, 60.0) for d, _ in Q4D], 40.0),
             "Q3 day-40 weight, 15 mg/kg daily x12 (new schedule, same total as Q2)": ([(8.0+i, 15.0) for i in range(12)], 40.0),
             "Q4 day-60 weight, no drug (later time)": ([], 60.0)}
# assumed PK (per kg): 3 compartments V 0.8 L, CL 20 L/day, peripherals (2 L, tau 0.1 d) and (6 L, tau 1 d); 1-compartment option keeps Vss and CL
_M = np.array([[-(20+20+6)/0.8, 20/2.0, 6/6.0], [20/0.8, -20/2.0, 0], [6/0.8, 0, -6/6.0]])
_lam, _vec = np.linalg.eig(_M); _coef = (_vec[0, :]*np.linalg.solve(_vec, np.array([1.0, 0, 0]))).real; _lam = _lam.real
def conc(t, doses, pk):
    """Plasma concentration (ng/mL), evaluated exactly."""
    c = 0.0
    for td, d in doses:
        if t >= td:
            tau = t-td
            c += d*1000.0*(np.sum(_coef*np.exp(_lam*tau))/0.8 if pk == "pk3" else np.exp(-20.0/8.8*tau)/8.8)
    return c
PNAMES = lambda cfg: ["w0", "g1", "g2"] + (["k2"] if cfg["kill"] == "linear" else ["kmax", "c50"]) + ["T"]
GUESS = dict(w0=0.1, g1=dict(explin=0.27, logistic=0.3, gompertz=0.08), g2=dict(explin=0.8, logistic=30.0, gompertz=60.0), k2=6e-4, kmax=2.0, c50=2000.0, T=3.0)
BOUNDS = dict(w0=(0.01, 1), g1=(0.005, 2), g2=dict(explin=(0.05, 10), logistic=(3, 1e3), gompertz=(3, 1e4)), k2=(1e-6, 1e-1), kmax=(0.05, 100), c50=(5, 2e5), T=(0.2, 20))
def simulate(cfg, p, doses, times):
    n = cfg["stages"]; kt = n/p["T"]; g, g1, g2 = cfg["growth"], p["g1"], p["g2"]
    def rhs(t, x):
        w = max(x.sum(), 1e-12); x1 = x[0]; C = conc(t, doses, cfg["pk"]) if doses else 0.0
        grow = g1*x1/(1+(g1*w/g2)**20)**0.05 if g == "explin" else (g1*x1*(1-w/g2) if g == "logistic" else g1*x1*np.log(g2/w))
        kill = (p["k2"]*C if cfg["kill"] == "linear" else p["kmax"]*C/(p["c50"]+C))*x1
        dx = np.empty(n+1); dx[0] = grow-kill; prev = kill
        for i in range(n): o = kt*x[i+1]; dx[i+1] = prev-o; prev = o
        return dx
    times = np.asarray(times, float); brk = sorted({0.0, times[-1]} | {td for td, _ in doses if td < times[-1]}); x = np.zeros(n+1); x[0] = p["w0"]; out = {}
    if times[0] == 0: out[0.0] = p["w0"]
    for a, b in zip(brk[:-1], brk[1:]):                                    # the solver is restarted at every dose
        te = times[(times > a) & (times <= b)]; tev = np.unique(np.append(te, b))
        s = solve_ivp(rhs, (a, b), x, method="LSODA", t_eval=tev, rtol=1e-7, atol=1e-10)
        if not s.success: return None
        x = s.y[:, -1]
        for t_, w_ in zip(s.t, s.y.sum(axis=0)): out[round(float(t_), 6)] = w_
    return np.array([out[round(float(t), 6)] for t in times])
def make_data(seed):
    rng = np.random.default_rng(seed); return {arm: simulate(TRUTH, TRUE_P, d, t)*np.exp(SIGMA*rng.standard_normal(len(t))) for arm, (d, t) in ARMS.items()}
def residuals(theta, cfg, names, data, fixed):
    p = dict(fixed); p.update({n: 10**v for n, v in zip(names, theta)}); r = []
    for arm, (d, t) in ARMS.items():
        w = simulate(cfg, p, d, t)
        if w is None or np.any(~np.isfinite(w)) or np.any(w <= 0): return np.full(sum(len(t) for _, t in ARMS.values()), 1e3)
        r.append((np.log(data[arm])-np.log(w))/SIGMA)
    return np.concatenate(r)
def val(d, cfg): return d[cfg["growth"]] if isinstance(d, dict) else d
def fit(cfg, data, start=None, fixed=None, nstart=3, seed=0):
    fixed = fixed or {}; names = [n for n in PNAMES(cfg) if n not in fixed]; rng = np.random.default_rng(seed)
    lo = np.log10([val(BOUNDS[n], cfg)[0] for n in names]); hi = np.log10([val(BOUNDS[n], cfg)[1] for n in names]); best = None
    starts = [np.log10([start[n] for n in names])] if start else [np.clip(np.log10([val(GUESS[n], cfg) for n in names]) + (0.3*rng.standard_normal(len(names)) if k else 0), lo+1e-6, hi-1e-6) for k in range(nstart)]
    for x0 in starts:
        s = least_squares(residuals, np.clip(x0, lo+1e-6, hi-1e-6), bounds=(lo, hi), args=(cfg, names, data, fixed), x_scale=0.3, max_nfev=150)
        if best is None or 2*s.cost < best[0]: best = (2*s.cost, {**fixed, **{n: 10**v for n, v in zip(names, s.x)}})
    return best
def predict(cfg, p): return {q: float(simulate(cfg, p, d, [0.0, t])[-1]) for q, (d, t) in QUESTIONS.items()}
def run(seed, verbose=True):
    data = make_data(seed); members = []; configs = [dict(zip(BOARD, v)) for v in itertools.product(*BOARD.values())]
    for cfg in configs:
        chi, p = fit(cfg, data, seed=seed); members.append(dict(cfg=cfg, chi2=chi, p=p, kind="best"))
        prof = ["g2"] + (["c50"] if cfg["kill"] == "saturating" else ["T"])   # profile what the data may not pin down
        for name in prof:
            for mult in (0.3, 0.6, 1.5, 3.0):
                v = p[name]*mult; lo, hi = val(BOUNDS[name], cfg)
                if lo < v < hi:
                    c2, p2 = fit(cfg, data, start=p, fixed={name: v}); members.append(dict(cfg=cfg, chi2=c2, p=p2, kind=f"profile {name}"))
    for m in members: m["pred"] = predict(m["cfg"], m["p"]) if m["chi2"] < 1e4 else None
    return data, members
def key(cfg): return (cfg["growth"], cfg["kill"], cfg["stages"], cfg["pk"])
def verdicts(members, truth_pred, only=None):
    ms = [m for m in members if m["pred"] is not None and (only is None or key(m["cfg"]) in only)]; cmin = min(m["chi2"] for m in ms); rows = []
    for cut in CUTS:
        keep = [m for m in ms if m["chi2"]-cmin <= cut]; cfgs = {key(m["cfg"]) for m in keep}
        for q in QUESTIONS:
            v = np.array([m["pred"][q] for m in keep]); ratio = v.max()/v.min(); split_on = ""
            if ratio > BAND:
                best = (0, "")
                for a in BOARD:
                    med = [np.median([m["pred"][q] for m in keep if m["cfg"][a] == o]) for o in BOARD[a] if any(m["cfg"][a] == o for m in keep)]
                    if len(med) > 1 and max(med)/min(med) > best[0]: best = (max(med)/min(med), a)
                split_on = best[1]
            t = truth_pred[q]
            rows.append(dict(cutoff=cut, question=q, members=len(keep), configs=len(cfgs), truth_in_set=key(TRUTH) in cfgs, lo=v.min(), hi=v.max(), ratio=ratio,
                             verdict="shared" if ratio <= BAND else "split", split_on=split_on, truth=t, truth_inside=bool(v.min() <= t <= v.max()),
                             truth_within_band=bool(max(t/v.min(), v.max()/t) <= BAND and min(t/v.min(), v.max()/t) >= 1/BAND)))
    return rows, cmin
def screen(members):
    """One assumption changed at a time from the default; an assumption 'moves' if chi-square changes by more than 2 or a best-fit prediction leaves the band."""
    best = {key(m["cfg"]): m for m in members if m["kind"] == "best"}; base = best[key(DEFAULT)]; moved = {}
    for a in BOARD:
        mv = False
        for o in BOARD[a]:
            if o == DEFAULT[a]: continue
            m = best[key({**DEFAULT, a: o})]
            r = max(max(m["pred"][q]/base["pred"][q], base["pred"][q]/m["pred"][q]) for q in QUESTIONS)
            if abs(m["chi2"]-base["chi2"]) > 2 or r > BAND: mv = True
        moved[a] = mv
    only = {key(c) for c in (dict(zip(BOARD, v)) for v in itertools.product(*BOARD.values())) if all(moved[a] or c[a] == DEFAULT[a] for a in BOARD)}
    return moved, only
