
"""Planted test 1: the minimal PBPK model of Cao and Jusko 2012 (J Pharmacokinet Pharmacodyn 39:711-723,
doi 10.1007/s10928-012-9280-2), amoxicillin, Table 1, Model II (two tissue compartments), 70 kg man, 1000 mg i.v. bolus.
Step A reproduces the published Vss. Step B hides the model in finer ones and gardens them."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent) if "__file__" in globals() else VAL_DIR)
import garden_core as gc

QCO, VP, ECF = 5.6, 5.2, 18.2                           # L/min, L, L (paper: cardiac output, blood volume, total space for beta-lactams)
KP, FD1, FD2, V1, CL = 0.785, 0.0180, 0.0737, 8.26, 0.298   # Table 1, amoxicillin
V2 = ECF - VP - V1                                       # the paper's constraint V1 + V2 + Vp = ECF
TRUE = gc.model(VP, CL, {"t1": dict(V=V1, a=FD1*QCO, b=FD1*QCO/KP), "t2": dict(V=V2, a=FD2*QCO, b=FD2*QCO/KP)})
DT, NSTEPS = 1.0, 360                                    # min
T_OBS = np.array([5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240, 360])   # my choice; the paper's sampling times were not available to me
IOBS = T_OBS.astype(int)

def main():
    out = {}
    print("A. Vss = Vp + sum(Kp*Vt): amoxicillin %.2f L (published 15.4); cefazolin, one tissue, Kp 0.494: %.2f L (published 11.6)"
          % (gc.vss(TRUE), VP + 0.494*(ECF-VP)))
    print("   time constants (min):", {k: round(v, 1) for k, v in gc.taus(TRUE).items()}, " AUC*CL/dose = %.6f" % (gc.auc_inf(TRUE)*CL))
    rows = []
    for s in (1.0, 1.5, 3.0, 10.0):
        for seed in (1, 2, 3):
            fine, truth = gc.plant(TRUE, s, seed, tau_fast=0.5)
            ref = gc.plasma(fine, DT, NSTEPS)
            if s == 3.0 and seed == 1:
                print("   fine model, spread 3: two solvers agree to %.1e; AUC*CL/dose = %.6f" % (np.max(np.abs(gc.plasma_ode(fine, DT, NSTEPS)/ref-1)), gc.auc_inf(fine)*CL))
            pw, pr = gc.metrics(TRUE, ref, DT, NSTEPS, IOBS)
            for use, tol in (("pointwise", 0.03), ("pointwise", 0.10), ("integrated", 0.09)):
                g, log = gc.greedy(fine, ref, tol, use, DT, NSTEPS, IOBS); rec, cross = gc.score(g, truth); w, r = gc.metrics(g, ref, DT, NSTEPS, IOBS)
                tf = gc.taus(fine)
                rows.append(dict(model="cao2012 amoxicillin", spread=s, seed=seed, criterion=f"{use} {tol}", compartments=1+len(g["nodes"]), recovered=rec,
                                 crossing="; ".join("+".join(c) for c in cross), crossing_taus="; ".join(",".join(f"{tf[m]:.1f}" for m in c if m in tf) for c in cross),
                                 worst_pct=100*w, resid=r, planted_worst_pct=100*pw, planted_resid=pr))
    return rows

if __name__ == "__main__":
    import pandas as pd; df = pd.DataFrame(main()); df.to_csv(pathlib.Path(__file__).with_name("planted_cao2012_results.csv"), index=False); print(df.to_string())
