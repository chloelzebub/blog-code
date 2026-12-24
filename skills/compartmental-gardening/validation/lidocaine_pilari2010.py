
"""Validation 1 for the compartmental-gardening skill: lidocaine whole-body PBPK.
Source: Pilari and Huisinga 2010, J Pharmacokinet Pharmacodyn 37:365-405, doi 10.1007/s10928-010-9165-1 (Table 1, Table 4).
Step A reproduces the authors' minimal lumped parameters. Step B gardens the 13-compartment model with the skill's rules
applied mechanically and compares the result with the authors' 4- and 2-compartment models."""
import copy, itertools, json
import numpy as np
from scipy.integrate import solve_ivp

BW, CO_NOMINAL, BP = 73.0, 6.5, 0.84                    # kg, L/min, blood:plasma (Table 3)
T1 = {  # Table 1: volume L/kg, flow fraction of CO, Ktis (lidocaine, tissue:blood)
 "adipose": (0.1196, 0.05, 1.548), "bone": (0.0856, 0.05, 1.940), "brain": (0.0200, 0.12, 1.871), "gut": (0.0171, 0.17, 3.780),
 "heart": (0.0047, 0.04, 3.033), "kidney": (0.0044, 0.19, 6.236), "liver": (0.0257, 0.25, 5.923), "lung": (0.0076, 1.00, 4.699),
 "muscle": (0.4000, 0.17, 2.514), "skin": (0.0371, 0.05, 2.175), "spleen": (0.0026, 0.02, 4.144)}
V_ART, V_VEN = 0.0257*BW, 0.0514*BW
# The tabulated fractions (liver's 0.25 taken to include gut and spleen) sum to 0.92; the authors' Table 4 flow (1.91)
# is reproduced only if fractions are renormalized to 1. That renormalization is an inference from Table 4, not stated.
FSUM = sum(f for n,(v,f,k) in T1.items() if n not in ("lung","gut","spleen"))
Q = {n: f/FSUM*CO_NOMINAL for n,(v,f,k) in T1.items() if n != "lung"}
V = {n: v*BW for n,(v,f,k) in T1.items()}; K = {n: k for n,(v,f,k) in T1.items()}
CL_BLOOD = 15.0e-3*BW                                   # L/min (Table 3: 15 mL/min/kg)
CLINT = Q["liver"]*CL_BLOOD/(K["liver"]*(Q["liver"]-CL_BLOOD))   # inverse of the authors' Eq. 15
E_HEP = CLINT*K["liver"]/(Q["liver"]+CLINT*K["liver"])
DOSE, T_INF = 400.0, 60.0                               # mg, min i.v. infusion into the vein
T_OBS = np.array([5,10,15,30,45,60,65,75,90,120,180,240,360,480.])   # my choice of sampling times (min); the paper shows 0-8 h
T_DENSE = np.linspace(0, 480, 961)

def full_rhs(t, y, names):
    C = dict(zip(names, y)); d = {}
    inf = DOSE/T_INF if t <= T_INF else 0.0
    cart = C["art"]
    for n in names:
        if n in ("art","ven","lung","liver"): continue
        d[n] = Q[n]*(cart - C[n]/K[n])/V[n]
    q_ha = Q["liver"]-Q["gut"]-Q["spleen"]
    lin = q_ha*cart + Q["gut"]*C["gut"]/K["gut"] + Q["spleen"]*C["spleen"]/K["spleen"]
    d["liver"] = (lin - Q["liver"]*C["liver"]/K["liver"] - CLINT*C["liver"])/V["liver"]
    qco = sum(Q[n] for n in Q if n not in ("gut","spleen"))
    vin = sum(Q[n]*C[n]/K[n] for n in Q if n not in ("gut","spleen"))
    d["ven"] = (vin - qco*C["ven"] + inf)/V_VEN
    d["lung"] = qco*(C["ven"] - C["lung"]/K["lung"])/V["lung"]
    d["art"] = qco*(C["lung"]/K["lung"] - C["art"])/V_ART
    return [d[n] for n in names]

def run_full(method="LSODA"):
    names = ["ven","art","lung"] + [n for n in T1 if n != "lung"]
    f = lambda t,y: full_rhs(t,y,names)
    tt = np.unique(np.concatenate([T_OBS, T_DENSE]))
    s1 = solve_ivp(f, (0,T_INF), np.zeros(len(names)), method=method, t_eval=tt[tt<=T_INF], rtol=1e-10, atol=1e-13)
    s2 = solve_ivp(f, (T_INF,480), s1.y[:,-1], method=method, t_eval=tt[tt>T_INF], rtol=1e-10, atol=1e-13)
    return np.concatenate([s1.t,s2.t]), np.concatenate([s1.y[0],s2.y[0]])/BP      # venous plasma, mg/L

# ---- reduced models: a central compartment plus lumps -------------------------------------------------
def start_garden():
    """Vein, artery and lung massed into one central compartment; every tissue still separate."""
    g = dict(central=dict(V=V_ART+V_VEN+V["lung"], S=V_ART+V_VEN+V["lung"]*K["lung"], members=["ven","art","lung"]), CLc=0.0, lumps={})
    for n in T1:
        if n == "lung": continue
        g["lumps"][n] = dict(V=V[n], S=V[n]*K[n], Q=Q[n], to=("liver" if n in ("gut","spleen") else "central"), members=[n],
                             CLint=(CLINT if n=="liver" else 0.0))
    return g
def rhs_red(t, y, g, names):
    cen = g["central"]; cb = y[0]/(cen["S"]/cen["V"])                # blood conc leaving central = C/K (authors' Eq. 35)
    inf = DOSE/T_INF if t <= T_INF else 0.0
    d = np.zeros_like(y); d0 = inf - g["CLc"]*cb
    out = {n: y[i+1]/(g["lumps"][n]["S"]/g["lumps"][n]["V"]) for i,n in enumerate(names)}
    for i,n in enumerate(names):
        L = g["lumps"][n]
        feeders = [m for m in names if g["lumps"][m]["to"] == n]
        q_art = L["Q"] - sum(g["lumps"][m]["Q"] for m in feeders)      # a liver lump's Q is total hepatic flow
        inflow = q_art*cb + sum(g["lumps"][m]["Q"]*out[m] for m in feeders)
        d[i+1] = (inflow - L["Q"]*out[n] - L["CLint"]*y[i+1])/L["V"]
        d0 -= q_art*cb
        if L["to"] == "central": d0 += L["Q"]*out[n]
    d[0] = d0/cen["V"]; return d
def run_red(g):
    names = list(g["lumps"]); f = lambda t,y: rhs_red(t,y,g,names)
    tt = np.unique(np.concatenate([T_OBS, T_DENSE])); y0 = np.zeros(len(names)+1)
    s1 = solve_ivp(f, (0,T_INF), y0, method="LSODA", t_eval=tt[tt<=T_INF], rtol=1e-10, atol=1e-13)
    s2 = solve_ivp(f, (T_INF,480), s1.y[:,-1], method="LSODA", t_eval=tt[tt>T_INF], rtol=1e-10, atol=1e-13)
    c = np.concatenate([s1.y[0],s2.y[0]]); cen = g["central"]
    return np.concatenate([s1.t,s2.t]), c/(cen["S"]/cen["V"])/BP

# ---- edits ------------------------------------------------------------------------------------------
def prune(g, n, liver_storage="full"):
    g = copy.deepcopy(g); L = g["lumps"].pop(n); cen = g["central"]
    for m in g["lumps"].values():                                      # anything that drained into it now drains to central
        if m["to"] == n: m["to"] = "central"
    S = L["S"]
    if L["CLint"] > 0:                                                 # a clearing lump: convert clearance (well-stirred)
        Kl = L["S"]/L["V"]; E = L["CLint"]*Kl/(L["Q"]+L["CLint"]*Kl)
        g["CLc"] += L["Q"]*E
        if liver_storage == "scaled": S = L["S"]*(1-E)                 # authors' Eq. 24
    cen["V"] += L["V"]; cen["S"] += S; cen["members"] += L["members"]; return g
def mass(g, a, b):
    g = copy.deepcopy(g); A = g["lumps"][a]; B = g["lumps"].pop(b)
    if B["to"] == a:                                                   # feeder merged into what it feeds (gut into liver): flow stays the receiver's
        A.update(V=A["V"]+B["V"], S=A["S"]+B["S"], members=A["members"]+B["members"])
    else:
        A.update(V=A["V"]+B["V"], S=A["S"]+B["S"], Q=A["Q"]+B["Q"], members=A["members"]+B["members"])
    for m in g["lumps"].values():
        if m["to"] == b: m["to"] = a
    return g
def candidates(g, liver_storage):
    out = []
    for n,L in g["lumps"].items():
        if L["CLint"] > 0 and any(m["to"] == n for m in g["lumps"].values()): continue   # keep liver while gut or spleen still feed it
        out.append((f"prune {'+'.join(L['members'])} into central", lambda x,n=n: prune(x,n,liver_storage)))
    for a,b in itertools.combinations(g["lumps"], 2):
        A,B = g["lumps"][a], g["lumps"][b]
        if A["to"] == B["to"] and A["CLint"] == 0 and B["CLint"] == 0:
            out.append((f"mass {'+'.join(A['members'])} with {'+'.join(B['members'])}", lambda x,a=a,b=b: mass(x,a,b)))
        if B["to"] == a: out.append((f"mass {'+'.join(B['members'])} into {'+'.join(A['members'])}", lambda x,a=a,b=b: mass(x,a,b)))
        if A["to"] == b: out.append((f"mass {'+'.join(A['members'])} into {'+'.join(B['members'])}", lambda x,a=a,b=b: mass(x,b,a)))
    return out

def metrics(g, ref):
    t, c = run_red(g); tr, cr = ref
    io = np.isin(t, T_OBS); idn = np.isin(t, T_DENSE)
    worst = float(np.max(np.abs(c[io]/cr[io]-1)))                       # skill: every output at every sampled time
    resid = float(np.trapezoid(np.abs(c[idn]-cr[idn]), t[idn])/np.trapezoid(cr[idn], t[idn]))   # authors' Eq. 18
    return worst, resid
def greedy(ref, tol, use="worst", liver_storage="full"):
    g = start_garden(); log = []; w,r = metrics(g, ref); log.append(("mass vein+artery+lung into central", 1+len(g["lumps"]), w, r))
    while True:
        best = None
        for name,f in candidates(g, liver_storage):
            gg = f(g); w,r = metrics(gg, ref); score = w if use == "worst" else r
            if score <= tol and (best is None or score < best[0]): best = (score, name, gg, w, r)
        if best is None: return g, log
        g = best[2]; log.append((best[1], 1+len(g["lumps"]), best[3], best[4]))

def describe(g):
    return {"central": sorted(g["central"]["members"]), **{f"lump{i+1}": sorted(L["members"]) for i,L in enumerate(g["lumps"].values())}}

if __name__ == "__main__":
    # ---- A. reproduce the authors' minimal lumped parameters (Table 4) ----
    per = ["adipose","bone","muscle"]; cenm = [n for n in T1 if n not in per]
    Vp = sum(V[n] for n in per); Kp = sum(V[n]*K[n] for n in per)/Vp; Qp = sum(Q[n] for n in per)
    Vc = V_ART+V_VEN+sum(V[n] for n in cenm)
    Kc = (V_ART+V_VEN+sum(V[n]*K[n]*((1-E_HEP) if n=="liver" else 1) for n in cenm))/Vc
    RESULT = dict(reproduce=dict(Vcen=Vc, Vp=Vp, Q=Qp, Kcen=Kc, Kp=Kp, CL=CL_BLOOD, published=dict(Vcen=14.33, Vp=44.18, Q=1.91, Kcen=2.07, Kp=2.24, CL=1.10)))
    print("A. reproduce Table 4 (minimal lumped model)")
    for k in ("Vcen","Vp","Q","Kcen","Kp","CL"): print(f"   {k:5s} computed {RESULT['reproduce'][k]:.3f}   published {RESULT['reproduce']['published'][k]}")
    print(f"   flow fractions sum to {FSUM:.2f} before renormalizing; hepatic extraction {E_HEP:.3f}; CLint {CLINT:.4f} L/min")
    # ---- checks on the full model ----
    ref = run_full(); alt = run_full("Radau")
    auc = np.trapezoid(ref[1][np.isin(ref[0],T_DENSE)], T_DENSE)
    print(f"B. full model: two solvers agree to {np.max(np.abs(alt[1][1:]/ref[1][1:]-1)):.1e}; plasma AUC(0-8 h) {auc:.1f} mg.min/L; "
          f"Dose/CL_blood/BP = {DOSE/CL_BLOOD/BP:.1f} (AUC to infinity)")
    tau = {n: V[n]*K[n]/(Q[n] + (CLINT*K[n] if n=="liver" else 0)) for n in T1 if n!="lung"}; tau["lung"] = V["lung"]*K["lung"]/(CO_NOMINAL)
    print("   time constants (min):", {k: round(v,1) for k,v in sorted(tau.items(), key=lambda kv: kv[1])})
    # ---- authors' two models, scored ----
    g4 = start_garden()
    for n in ["brain","heart","kidney"]: g4 = prune(g4, n, "scaled")
    g4 = mass(g4,"liver","gut"); g4 = mass(g4,"liver","spleen"); g4 = prune(g4,"liver","scaled"); g4 = mass(g4,"adipose","bone")
    g2 = mass(mass(prune(copy.deepcopy(g4),"skin","scaled"),"adipose","muscle"),"adipose","adipose") if False else None
    g2 = prune(g4,"skin","scaled"); g2 = mass(g2,"adipose","muscle")
    for name,gg in [("authors' 4-compartment model", g4), ("authors' minimal 2-compartment model", g2)]:
        w,r = metrics(gg, ref); print(f"   {name}: worst error at sampled times {100*w:.1f}%, authors' residual {r:.3f} (their threshold 0.09)")
    RESULT["authors"] = {"four": metrics(g4,ref), "two": metrics(g2,ref)}
    # ---- the skill, applied mechanically ----
    runs = {}
    for label, tol, use, ls in [("skill as written: 1% on every sampled output, full liver storage", 0.01, "worst", "full"),
                                ("same, liver storage scaled by (1-E)", 0.01, "worst", "scaled"),
                                ("5% on every sampled output, scaled", 0.05, "worst", "scaled"),
                                ("authors' criterion: residual below 0.09, scaled", 0.09, "resid", "scaled"),
                                ("authors' criterion, full liver storage", 0.09, "resid", "full")]:
        g, log = greedy(ref, tol, use, ls); w,r = metrics(g, ref)
        print(f"C. {label}\n   ends with {1+len(g['lumps'])} compartments: {describe(g)}\n   worst {100*w:.2f}%, residual {r:.3f}; steps:")
        for s in log: print(f"      {s[0]:55s} -> {s[1]:2d} comps, worst {100*s[2]:.2f}%, residual {s[3]:.3f}")
        runs[label] = dict(compartments=1+len(g["lumps"]), garden=describe(g), worst=w, resid=r, steps=[list(s) for s in log])
    RESULT["runs"] = runs
    import pathlib
    out = pathlib.Path(__file__).with_name("lidocaine_result.json") if "__file__" in globals() else None
