
"""Validation 2 for the compartmental-gardening skill: basic target-mediated drug disposition (TMDD).
Source: Peletier and Gabrielsson 2012, J Pharmacokinet Pharmacodyn 39:429-451, doi 10.1007/s10928-012-9260-6 (Table 3; Eq. 42).
The paper's data are simulated, so this is a published reduction with known parameters, not a model validated on real data.
States: ligand L, target R, complex RL (mg/L). Edits tested: prune RL (quasi-steady state), prune R and RL (Michaelis-Menten)."""
import numpy as np, json
from scipy.integrate import solve_ivp
P = dict(keL=0.0015, kon=0.091, koff=0.001, kin=0.11, kout=0.0089, keRL=0.003, R0=12.0)   # per h, (mg/L)^-1/h, mg/L/h, mg/L
DOSES = [0.3, 1, 3, 10, 30, 100, 300, 900]                    # initial ligand concentration L0, mg/L (the paper's two dose sets)
T_OBS = np.array([1, 6, 24, 72, 168, 336, 504, 672, 1008, 1344, 2016, 2688.])   # h; my choice of sampling times
LLOQ = 0.01                                                   # mg/L; errors are scored only where the full model is above this (my choice)

def full(L0, method="LSODA"):
    def f(t, y):
        L, R, C = y; b = P["kon"]*L*R - P["koff"]*C
        return [-P["keL"]*L - b, P["kin"] - P["kout"]*R - b, b - P["keRL"]*C]
    s = solve_ivp(f, (0, T_OBS[-1]), [L0, P["R0"], 0.0], method=method, t_eval=T_OBS, rtol=1e-10, atol=1e-13)
    return s.y
def qss(L0):                                                  # prune the complex as a state (Gibiansky et al. 2008 form)
    Kss = (P["koff"]+P["keRL"])/P["kon"]
    def free(Lt, Rt): 
        a = Lt - Rt - Kss; return 0.5*(a + np.sqrt(a*a + 4*Kss*Lt))
    def f(t, y):
        Lt, Rt = y; L = free(Lt, Rt); C = Lt - L
        return [-P["keL"]*L - P["keRL"]*C, P["kin"] - P["kout"]*(Rt - C) - P["keRL"]*C]
    s = solve_ivp(f, (0, T_OBS[-1]), [L0, P["R0"]], method="LSODA", t_eval=T_OBS, rtol=1e-10, atol=1e-13)
    return free(s.y[0], s.y[1])
def mm(L0, Vmax, KM):                                         # prune target and complex: one state
    f = lambda t, y: [-P["keL"]*y[0] - Vmax*y[0]/(KM + y[0])]
    return solve_ivp(f, (0, T_OBS[-1]), [L0], method="LSODA", t_eval=T_OBS, rtol=1e-10, atol=1e-13).y[0]

if __name__ == "__main__":
    Kd = P["koff"]/P["kon"]; Rstar = P["kin"]/P["keRL"]
    y = full(900.0); late = (y[0] > 1e-6) 
    s = solve_ivp(lambda t,y: [-P["keL"]*y[0]-(P["kon"]*y[0]*y[1]-P["koff"]*y[2]), P["kin"]-P["kout"]*y[1]-(P["kon"]*y[0]*y[1]-P["koff"]*y[2]), (P["kon"]*y[0]*y[1]-P["koff"]*y[2])-P["keRL"]*y[2]],
                  (0, 12000), [30.0, P["R0"], 0.0], method="LSODA", t_eval=[9000, 11000], rtol=1e-10, atol=1e-16)
    slope = np.log(s.y[0][0]/s.y[0][1])/2000
    print(f"A. reproduce: Kd = {Kd:.4f} mg/L (paper 0.011); R* = kin/keRL = {Rstar:.1f} mg/L (paper 36.7); terminal slope of ligand = {slope:.5f} /h (paper: about keRL = 0.003)")
    print(f"   time scales: binding 1/(kon*R0) = {1/(P['kon']*P['R0']):.2f} h; complex loss 1/(koff+keRL) = {1/(P['koff']+P['keRL']):.0f} h; ligand elimination 1/keL = {1/P['keL']:.0f} h; target turnover 1/kout = {1/P['kout']:.0f} h")
    alt = full(300.0, "Radau"); ref300 = full(300.0); print(f"   two solvers agree to {np.max(np.abs(alt[0]/ref300[0]-1)):.1e}")
    rows = []
    for L0 in DOSES:
        ref = full(L0)[0]; ok = ref > LLOQ
        e_qss = np.abs(qss(L0)/ref - 1); e_mm = np.abs(mm(L0, P["kin"], Kd)/ref - 1)
        e_mm2 = np.abs(mm(L0, P["keRL"]*P["R0"], (P["koff"]+P["keRL"])/P["kon"])/ref - 1)
        rows.append(dict(L0=L0, n_scored=int(ok.sum()), qss_worst=float(e_qss[ok].max()) if ok.any() else np.nan,
                         mm_paper_worst=float(e_mm[ok].max()) if ok.any() else np.nan, mm_gibiansky_worst=float(e_mm2[ok].max()) if ok.any() else np.nan,
                         mm_paper_first_h=float(e_mm[0]), mm_paper_by_time=[round(float(100*x),1) for x in e_mm[ok]]))
    import pandas as pd
    df = pd.DataFrame(rows); show = df.drop(columns=["mm_paper_by_time"]).copy()
    for c in show.columns[2:]: show[c] = (100*show[c]).round(2)
    print("B. worst error in free ligand (%) over sampled times above LLOQ, by dose"); print(show.to_string(index=False))
    print("   Michaelis-Menten (paper's Vmax = kin, KM = Kd), error (%) at each scored time, L0 = 900:", df.loc[df.L0==900,"mm_paper_by_time"].iloc[0])
    print("   same, L0 = 30:", df.loc[df.L0==30,"mm_paper_by_time"].iloc[0])
    RESULT2 = dict(reproduce=dict(Kd=Kd, Rstar=Rstar, terminal_slope=float(slope)), rows=rows)
