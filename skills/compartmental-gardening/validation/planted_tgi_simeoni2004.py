
"""Planted test 3: the tumor growth inhibition model of Simeoni et al. 2004 (Cancer Res 64:1094-1101,
doi 10.1158/0008-5472.CAN-03-2524) grafted onto a pharmacokinetic model.
Tumor parameters are paclitaxel experiment 1 of the paper's Table 2 as carried by the nlmixr2lib model library
(k1 0.968 /day, k2 6.29e-4 mL/ng/day, lambda0 0.273 /day, lambda1 0.814 g/day, psi 20); a PAGE 2008 poster by the same group gives
the same k1 and k2 in hours. I could not open the paper itself. The PK model, the dose, the schedule and the starting tumor weight
are ASSUMED for the test (the paper's were not available), so this is a test of the skill on the published structure, not a
reproduction of the paper's curves."""
import copy, pathlib, sys
import numpy as np
from scipy.integrate import solve_ivp
sys.path.insert(0, str(pathlib.Path(__file__).parent) if "__file__" in globals() else VAL_DIR)
import garden_core as gc

K1, K2, L0, L1, PSI, W0 = 0.968, 6.29e-4, 0.273, 0.814, 20.0, 0.1         # /day, mL/ng/day, /day, g/day, -, g (W0 assumed)
PK_TRUE = gc.model(0.8, 20.0, {"p1": dict(V=2.0, a=20.0, b=20.0), "p2": dict(V=6.0, a=6.0, b=6.0)})   # assumed: L/kg, L/kg/day; tau 0.1 and 1 day
DOSE_DAYS, TEND = (8.0, 12.0, 16.0), 40.0                                   # assumed schedule: every 4 days, three doses
T_TUMOR = np.arange(8.0, 40.1, 2.0)
T_PK = np.array(sorted({round(d+x, 4) for d in DOSE_DAYS for x in (0.01, 0.04, 0.125, 0.25, 0.5, 1, 2, 3)}))

def simulate(g, chain, dose=30.0, const_c=None, t_end=TEND, w0=W0):
    """chain: list of transit rates (/day); empty list means killed cells vanish at once. dose in mg/kg; plasma in ng/mL."""
    M = gc.matrix(g); n = M.shape[0]; Sc = g["central"]["S"]; m = len(chain)
    def rhs(t, y):
        A = y[:n]; x = y[n:]; C = const_c if const_c is not None else A[0]/Sc*1000.0
        w = x.sum(); dx = np.empty(m+1); kill = K2*C*x[0]
        dx[0] = L0*x[0]/(1+(L0/L1*w)**PSI)**(1/PSI) - kill; prev = kill
        for i, k in enumerate(chain): o = k*x[i+1]; dx[i+1] = prev - o; prev = o
        return np.concatenate([M @ A, dx])
    tt = np.array(sorted(set(T_TUMOR) | set(T_PK) | {t_end})); tt = tt[tt <= t_end]
    y = np.zeros(n+m+1); y[n] = w0; T, C, W = [], [], []; brk = [0.0] + [d for d in DOSE_DAYS if d < t_end] + [t_end]
    for a, b in zip(brk[:-1], brk[1:]):
        if a in DOSE_DAYS and const_c is None: y[0] += dose
        te = tt[(tt > a) & (tt <= b)]
        s = solve_ivp(rhs, (a, b), y, method="LSODA", t_eval=te, rtol=1e-9, atol=1e-12); y = s.y[:, -1] if s.t[-1] == b else solve_ivp(rhs, (a, b), y, method="LSODA", rtol=1e-9, atol=1e-12).y[:, -1]
        T += list(s.t); C += list(s.y[0]/Sc*1000.0); W += list(s.y[n:].sum(axis=0))
    T = np.array(T); return T, np.array(C), np.array(W)
def errs(g, chain, ref, dose=30.0):
    T, C, W = simulate(g, chain, dose); ip = np.isin(np.round(T, 4), T_PK); iw = np.isin(T, T_TUMOR)
    return float(np.max(np.abs(C[ip]/ref[1][ip]-1))), float(np.max(np.abs(W[iw]/ref[2][iw]-1)))
def greedy(g, chain, ref, tol, judge, dose=30.0):
    while True:
        best = None
        for name, f in gc.candidates(g):
            gg = f(g); ep, ew = errs(gg, chain, ref, dose); sc = {"plasma": ep, "tumor": ew, "both": max(ep, ew)}[judge]
            if sc <= tol and (best is None or sc < best[0]): best = (sc, gg)
        if best is None: return g
        g = best[1]
def merge_chain(times):
    """Candidates: merge two adjacent transit stages, keeping the mean transit time."""
    return [times[:i] + [times[i]+times[i+1]] + times[i+2:] for i in range(len(times)-1)]

def main():
    out = []
    # A. checks on the tumor model's own known properties
    T, C, W = simulate(PK_TRUE, [K1]*3, dose=0.0, t_end=120.0)
    print("A. no drug: late growth rate %.4f g/day (lambda1 = %.3f)" % ((W[-1]-W[-2])/(T[-1]-T[-2]), L1))
    ct = L0/K2; r = {}
    for f in (0.9, 1.1):
        T, C, W = simulate(PK_TRUE, [K1]*3, const_c=f*ct, t_end=40.0); r[f] = W[-1]/W[np.searchsorted(T, 30.0)]
    print("   threshold concentration lambda0/k2 = %.0f ng/mL: tumor weight day 40 / day 30 is %.2f at 0.9x and %.2f at 1.1x" % (ct, r[0.9], r[1.1]))
    # B. garden the PK under three judges
    for s, seed in ((3.0, 1), (3.0, 2), (10.0, 1)):
        fine, truth = gc.plant(PK_TRUE, s, seed, tau_fast=0.01); chain = [K1]*3; ref = simulate(fine, chain)
        ep, ew = errs(PK_TRUE, chain, ref)
        print(f"B. spread {s:g} seed {seed}: fine PK has {1+len(fine['nodes'])} compartments; planted 3-compartment PK is {100*ep:.1f}% off on plasma, {100*ew:.2f}% on tumor weight")
        for judge in ("plasma", "tumor", "both"):
            for tol in (0.03, 0.10):
                g = greedy(fine, chain, ref, tol, judge); ep, ew = errs(g, chain, ref); rec, cross = gc.score(g, truth)
                e60 = errs(g, chain, simulate(fine, chain, 60.0), 60.0)
                print(f"   judged on {judge:6s} at {100*tol:.0f}%: {1+len(g['nodes'])} PK compartments; plasma {100*ep:6.1f}%, tumor {100*ew:5.2f}%; at 60 mg/kg tumor {100*e60[1]:5.2f}%; planted grouping recovered: {rec}")
                out.append(dict(model="simeoni2004 graft", test=f"PK garden, spread {s:g}, seed {seed}", criterion=f"{judge} {tol}", compartments=1+len(g["nodes"]), recovered=rec,
                                plasma_worst_pct=100*ep, tumor_worst_pct=100*ew, tumor_worst_pct_60=100*e60[1]))
    # C. edits on the damage chain, full planted PK, judged on tumor weight
    for dose in (10.0, 30.0, 60.0):
        ref = simulate(PK_TRUE, [K1]*3, dose); res = {}
        for label, chain in (("3 stages -> 2", [K1*2/3]*2), ("3 stages -> 1", [K1/3]), ("prune the chain", [])):
            res[label] = errs(PK_TRUE, chain, ref, dose)[1]
            out.append(dict(model="simeoni2004 graft", test=f"damage chain, {dose:g} mg/kg", criterion=label, compartments=len(chain), tumor_worst_pct=100*res[label]))
        print(f"C. damage chain at {dose:g} mg/kg, worst tumor-weight error: " + "; ".join(f"{k} {100*v:.1f}%" for k, v in res.items()))
    # D. planted chain: each of the 3 stages split in two with mean times f and 1-f of 1/k1; garden by merging adjacent stages
    for s in (1.0, 3.0, 10.0):
        f = 1/(1+s); times = [x for _ in range(3) for x in (f/K1, (1-f)/K1)]; ref = simulate(PK_TRUE, [1/t for t in times])
        for tol in (0.03, 0.10):
            cur = list(times)
            while len(cur) > 1:
                best = None
                for cand in merge_chain(cur):
                    e = errs(PK_TRUE, [1/t for t in cand], ref)[1]
                    if e <= tol and (best is None or e < best[0]): best = (e, cand)
                if best is None: break
                cur = best[1]
            e3 = errs(PK_TRUE, [K1]*3, ref)[1]; e = errs(PK_TRUE, [1/t for t in cur], ref)[1]
            print(f"D. six-stage chain, spread {s:g}, limit {100*tol:.0f}%: garden stops at {len(cur)} stages ({100*e:.2f}%); the planted 3 equal stages are {100*e3:.2f}% off")
            out.append(dict(model="simeoni2004 graft", test=f"planted chain, spread {s:g}", criterion=f"tumor {tol}", compartments=len(cur), recovered=(len(cur) == 3), tumor_worst_pct=100*e))
    return out

if __name__ == "__main__":
    import pandas as pd; df = pd.DataFrame(main()); df.to_csv(pathlib.Path(__file__).with_name("planted_simeoni2004_results.csv"), index=False)
