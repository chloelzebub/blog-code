
"""Planted-subgraph test for the compartmental-gardening skill.
The known answer is the minimal 2-compartment lidocaine model of Pilari and Huisinga 2010 (Table 4): central + peripheral.
A finer model is built around it: the peripheral compartment is split into three tissues whose time constants are spread by a
factor s (s = 1 is an exact split), and the central compartment gets two fast side tissues and a separate liver that carries
the clearance. Totals (volume, storage, flow, clearance) are those of the planted model. The skill's rules are then applied
mechanically and the garden reached is compared with the planted grouping."""
import sys, pathlib, copy, json
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent) if "__file__" in globals() else VAL_DIR)
import lidocaine_pilari2010 as lp

PL = dict(Vc=14.33, Kc=2.068, Vp=44.18, Kp=2.242, Qp=1.908, CL=1.095)       # planted model (L, -, L, -, L/min, L/min)
Q_LIV, E = 1.766, 0.620                                                     # hepatic flow and extraction of the source model

def build(s, seed):
    rng = np.random.default_rng(seed)
    Sp = PL["Vp"]*PL["Kp"]; tau0 = Sp/PL["Qp"]
    f2 = rng.uniform(0.2, 0.6); f1 = (1-f2)/(s+1); f3 = (1-f2)*s/(s+1)       # storage shares giving taus tau0/s, tau0, tau0*s
    shares, mult = [f1, f2, f3], [1/s, 1.0, s]
    vfr = rng.dirichlet([4,4,4])
    g = dict(central=None, CLc=0.0, lumps={})
    for i,(f,m,v) in enumerate(zip(shares, mult, vfr)):
        S = f*Sp; g["lumps"][f"per{i+1}"] = dict(V=v*PL["Vp"], S=S, Q=S/(tau0*m), to="central", members=[f"per{i+1}"], CLint=0.0)
    Sc = PL["Vc"]*PL["Kc"]
    # liver: its scaled storage S_liv*(1-E) is part of the planted central storage
    Vl = 0.13*PL["Vc"]; Kl = 5.9; Sl = Vl*Kl; clint = E*Q_LIV/(Kl*(1-E))
    g["lumps"]["liver"] = dict(V=Vl, S=Sl, Q=Q_LIV, to="central", members=["liver"], CLint=clint)
    rest_S = Sc - Sl*(1-E); rest_V = PL["Vc"] - Vl
    fs = rng.uniform(0.10, 0.25, 2); fv = rng.uniform(0.05, 0.15, 2); taus = rng.uniform(0.5, 2.0, 2)
    for i in range(2):
        S = fs[i]*rest_S; g["lumps"][f"fast{i+1}"] = dict(V=fv[i]*rest_V, S=S, Q=S/taus[i], to="central", members=[f"fast{i+1}"], CLint=0.0)
    g["central"] = dict(V=rest_V*(1-fv.sum()), S=rest_S*(1-fs.sum()), members=["blood"])
    return g

def planted_groups(g):
    cen = {"blood","liver","fast1","fast2"}; per = {"per1","per2","per3"}
    groups = [set(g["central"]["members"])] + [set(L["members"]) for L in g["lumps"].values()]
    wrong = any((G & cen) and (G & per) for G in groups)
    recovered = (not wrong) and len(groups) == 2
    return recovered, wrong, len(groups)

def metrics(g, ref, tmin=15):
    t, c = lp.run_red(g); io = np.isin(t, lp.T_OBS[lp.T_OBS >= tmin]); idn = np.isin(t, lp.T_DENSE)
    return float(np.max(np.abs(c[io]/ref[1][io]-1))), float(np.trapezoid(np.abs(c[idn]-ref[1][idn]), t[idn])/np.trapezoid(ref[1][idn], t[idn]))
def greedy(g, ref, tol, use, liver_storage):
    while True:
        best = None
        for name,f in lp.candidates(g, liver_storage):
            gg = f(g); w,r = metrics(gg, ref); sc = w if use == "pointwise" else r
            if sc <= tol and (best is None or sc < best[0]): best = (sc, gg)
        if best is None: return g
        g = best[1]

def main():
    rows = []
    for s in (1.0, 1.5, 3.0, 10.0):
        for seed in (1, 2, 3):
            fine = build(s, seed); ref = lp.run_red(fine)
            truth = dict(central=dict(V=PL["Vc"], S=PL["Vc"]*PL["Kc"], members=["blood"]), CLc=PL["CL"],
                         lumps={"per": dict(V=PL["Vp"], S=PL["Vp"]*PL["Kp"], Q=PL["Qp"], to="central", members=["per"], CLint=0.0)})
            wt, rt = metrics(truth, ref)                                   # how far the planted model itself is from the fine one
            for rules, ls in (("old: full liver storage", "full"), ("new: storage scaled by 1-E", "scaled")):
                for use, tol in (("pointwise", 0.03), ("pointwise", 0.10), ("integrated", 0.09)):
                    g = greedy(copy.deepcopy(fine), ref, tol, use, ls); rec, wrong, n = planted_groups(g); w, r = metrics(g, ref)
                    rows.append(dict(spread=s, seed=seed, rules=rules, criterion=f"{use} {tol}", compartments=n, recovered=rec, wrong_merge=wrong,
                                     worst=w, resid=r, planted_worst=wt, planted_resid=rt))
    return rows

if __name__ == "__main__":
    import pandas as pd; df = pd.DataFrame(main()); df.to_csv(pathlib.Path(__file__).with_name("planted_results.csv"), index=False); print(df.to_string())
