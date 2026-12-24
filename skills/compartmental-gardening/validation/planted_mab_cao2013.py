
"""Planted test 2: second-generation minimal PBPK model for antibodies, Cao, Balthasar and Jusko 2013
(J Pharmacokinet Pharmacodyn 40:597-607, doi 10.1007/s10928-013-9332-2), Model A (clearance from plasma), adecatumumab in man (Table 2).
Plasma -> tight and leaky tissue by convection -> lymph -> plasma. Vlymph is 'set equal to blood volume' in the paper with no number
given; 5.2 L is taken from the companion 2012 paper and is an inference. The paper's sampling times and dose were not available to me."""
import pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent) if "__file__" in globals() else VAL_DIR)
import garden_core as gc

VP, ISF, KP, SL, L = 2.6, 15.6, 0.8, 0.2, 2.9/24          # L, L, -, -, L/h (70 kg man)
S1, S2, CLP, VLYMPH = 0.883, 0.524, 0.0300, 5.2           # Table 2 adecatumumab Model A; Vlymph inferred
L1, L2 = 0.33*L, 0.67*L
TRUE = gc.model(VP, CLP, {"tight": dict(V=0.65*ISF*KP, a=L1*(1-S1), b=L1*(1-SL), to="lymph"),
                          "leaky": dict(V=0.35*ISF*KP, a=L2*(1-S2), b=L2*(1-SL), to="lymph"),
                          "lymph": dict(V=VLYMPH, a=0.0, b=L, to="central")})
DT, NSTEPS = 1.0, 1344                                    # h; 8 weeks
T_OBS = np.array([1, 6, 24, 48, 96, 168, 336, 504, 672, 1008, 1344]); IOBS = T_OBS.astype(int)

def main():
    # A. the one derived statement I could check: in mouse, CLp is 'five to ten-fold less' than the transcapillary escape rate
    for nm, s1, s2, clp in (("7E3", 0.95, 0.421, 0.499e-5), ("8C2", 0.943, 0.378, 0.525e-5)):
        ter = 0.33*1.2e-4*(1-s1) + 0.67*1.2e-4*(1-s2); print(f"A. mouse {nm}: TER {ter:.3e} L/h, TER/CLp = {ter/clp:.1f} (paper: five to ten-fold)")
    print("   man, adecatumumab: time constants (h):", {k: round(v, 1) for k, v in gc.taus(TRUE).items()}, " Vss %.2f L; AUC*CL/dose %.6f" % (gc.vss(TRUE), gc.auc_inf(TRUE)*CLP))
    c = gc.plasma(TRUE, DT, NSTEPS); print("   terminal half-life from the last 4 weeks: %.1f days" % (np.log(2)/(-np.polyfit(np.arange(672, 1345), np.log(c[672:]), 1)[0])/24))
    rows = []
    for s in (1.0, 1.5, 3.0, 10.0):
        for seed in (1, 2, 3):
            fine, truth = gc.plant(TRUE, s, seed, tau_fast=0.3, split=["tight", "leaky"])
            ref = gc.plasma(fine, DT, NSTEPS)
            if s == 3.0 and seed == 1: print("   fine model, spread 3: two solvers agree to %.1e" % np.max(np.abs(gc.plasma_ode(fine, DT, NSTEPS)/ref-1)))
            pw, pr = gc.metrics(TRUE, ref, DT, NSTEPS, IOBS); tf = gc.taus(fine)
            for use, tol in (("pointwise", 0.03), ("pointwise", 0.10), ("integrated", 0.09)):
                g, log = gc.greedy(fine, ref, tol, use, DT, NSTEPS, IOBS); rec, cross = gc.score(g, truth); w, r = gc.metrics(g, ref, DT, NSTEPS, IOBS)
                rows.append(dict(model="cao2013 adecatumumab", spread=s, seed=seed, criterion=f"{use} {tol}", compartments=1+len(g["nodes"]), recovered=rec,
                                 crossing="; ".join("+".join(c) for c in cross), crossing_taus="; ".join(",".join(f"{tf[m]:.0f}" for m in c if m in tf) for c in cross),
                                 worst_pct=100*w, resid=r, planted_worst_pct=100*pw, planted_resid=pr))
    return rows

if __name__ == "__main__":
    import pandas as pd; df = pd.DataFrame(main()); df.to_csv(pathlib.Path(__file__).with_name("planted_cao2013_results.csv"), index=False); print(df.to_string())
