"""Trial 1 of the compartmental-gardening skill: an illustrative 10-compartment model with saturable liver clearance.
The model and its numbers are made up for the trial (not a published model). This file is the three cells that were run
on 2026-12-24, joined in order and otherwise unchanged; it prints the results quoted in SKILL.md under Trials."""


# ---- cell 1: model, runs and the smallest garden ----
import numpy as np, json, copy
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

CO = 10.0  # mL/min, illustrative mouse-scale numbers (not physiology)
FULL = dict(
  Sb = 1.8,                       # blood storage (mL): blood volume, grows when tissues are pruned into it
  tissues = {                     # V mL, flow fraction, Kp, drains to
    "rest":    dict(V=2.00, Q=0.363*CO, Kp=1.0, to="blood"),
    "heart":   dict(V=0.12, Q=0.066*CO, Kp=2.0, to="blood"),
    "brain":   dict(V=0.42, Q=0.033*CO, Kp=0.8, to="blood"),
    "kidney":  dict(V=0.42, Q=0.091*CO, Kp=4.0, to="blood", CL=0.10),          # linear renal clearance on outflow conc
    "gut":     dict(V=1.05, Q=0.140*CO, Kp=3.0, to="liver"),
    "liver":   dict(V=1.37, Q=0.020*CO, Kp=5.0, to="blood", Vmax=3.4, Km=2.0),  # saturable; CLint at low conc = 1.7 mL/min
    "muscle":  dict(V=9.60, Q=0.159*CO, Kp=3.0, to="blood"),
    "skin":    dict(V=4.10, Q=0.058*CO, Kp=3.0, to="blood"),
    "adipose": dict(V=1.80, Q=0.070*CO, Kp=8.0, to="blood"),
  },
  blood_elim = [],                # eliminations acting on blood after merges
  readouts = {},                  # pruned-but-reported compartments: name -> Kp (tissue conc = Kp * C_blood)
)
T_PLASMA = np.array([2,5,15,30,60,120,240,480.])
T_BRAIN  = np.array([15,60,240.])
DOSES = {"low (25 ug)":25.0, "high (750 ug)":750.0}

def hep_qss_rate(Cb, Qh, Vmax, Km):
    # liver at quasi-steady state: Qh*(Cb-Co) = Vmax*Co/(Km+Co); returns elimination rate
    a, b, c = Qh, Vmax + Qh*Km - Qh*Cb, -Qh*Km*Cb
    Co = (-b + np.sqrt(b*b - 4*a*c))/(2*a)
    return Qh*(Cb-Co)

def rhs_factory(g):
    names = list(g["tissues"])
    idx = {n:i+1 for i,n in enumerate(names)}
    def rhs(t, y):
        Cb = y[0]/g["Sb"]; d = np.zeros_like(y); elim = 0.0
        Cout = {n: y[idx[n]]/(g["tissues"][n]["V"]*g["tissues"][n]["Kp"]) for n in names}
        for n in names:
            T = g["tissues"][n]; i = idx[n]; Qout = T["Q"]
            inflow = T["Q"]*Cb
            for m in names:                      # tissues draining into this one
                if g["tissues"][m]["to"] == n:
                    inflow += g["tissues"][m]["Q"]*Cout[m]; Qout += g["tissues"][m]["Q"]
            e = 0.0
            if "CL" in T: e += T["CL"]*Cout[n]
            if "Vmax" in T: e += T["Vmax"]*Cout[n]/(T["Km"]+Cout[n])
            d[i] = inflow - Qout*Cout[n] - e; elim += e
            d[0] -= T["Q"]*Cb
            if T["to"] == "blood": d[0] += Qout*Cout[n]
        for E in g["blood_elim"]:
            e = E["CL"]*Cb if E["kind"]=="linear" else hep_qss_rate(Cb, E["Qh"], E["Vmax"], E["Km"])
            d[0] -= e; elim += e
        d[-2] = elim; d[-1] = Cb                 # cumulative eliminated, plasma AUC
        return d
    return rhs, names, idx

def run(g, dose, method="LSODA"):
    rhs, names, idx = rhs_factory(g)
    y0 = np.zeros(len(names)+3); y0[0] = dose
    tt = np.unique(np.concatenate([T_PLASMA, T_BRAIN]))
    s = solve_ivp(rhs, (0, 480), y0, method=method, t_eval=tt, rtol=1e-10, atol=1e-12)
    Cb = s.y[0]/g["Sb"]
    if "brain" in idx: Cbrain = s.y[idx["brain"]]/g["tissues"]["brain"]["V"]
    else:              Cbrain = g["readouts"]["brain"]*Cb
    pl = np.array([Cb[np.where(tt==t)[0][0]] for t in T_PLASMA]); br = np.array([Cbrain[np.where(tt==t)[0][0]] for t in T_BRAIN])
    total = s.y[0,-1] + s.y[1:len(names)+1,-1].sum() + s.y[-2,-1]
    return dict(plasma=pl, brain=br, auc=s.y[-1,-1], balance=total/dose - 1)

# ---- edits -----------------------------------------------------------------------------------
def prune(g, n, keep_readout=False):
    g = copy.deepcopy(g); T = g["tissues"].pop(n)
    g["Sb"] += T["V"]*T["Kp"]
    if keep_readout: g["readouts"][n] = T["Kp"]
    if "CL" in T:   g["blood_elim"].append(dict(kind="linear", CL=T["Q"]*T["CL"]/(T["Q"]+T["CL"])))  # flow-limited conversion
    return g
def mass(g, members, name):
    g = copy.deepcopy(g); Ts = [g["tissues"].pop(m) for m in members]
    V = sum(t["V"] for t in Ts); S = sum(t["V"]*t["Kp"] for t in Ts)
    g["tissues"][name] = dict(V=V, Q=sum(t["Q"] for t in Ts), Kp=S/V, to="blood")
    return g
def mass_gut_into_liver(g):
    g = copy.deepcopy(g); G = g["tissues"].pop("gut"); L = g["tissues"]["liver"]
    S = G["V"]*G["Kp"] + L["V"]*L["Kp"]; L["V"] += G["V"]; L["Kp"] = S/L["V"]; L["Q"] += G["Q"]
    return g
def liver_into_blood(g, how):
    g = copy.deepcopy(g); L = g["tissues"].pop("liver"); g["Sb"] += L["V"]*L["Kp"]
    if how == "qss":       g["blood_elim"].append(dict(kind="qss", Qh=L["Q"], Vmax=L["Vmax"], Km=L["Km"]))
    if how == "low-dose":  # linear well-stirred conversion using the low-concentration intrinsic clearance
        cli = L["Vmax"]/L["Km"]; g["blood_elim"].append(dict(kind="linear", CL=L["Q"]*cli/(L["Q"]+cli)))
    return g

# ---- step 0: checks on the fine model --------------------------------------------------------
tau = {n: T["V"]*T["Kp"]/(T["Q"] + sum(t["Q"] for t in FULL["tissues"].values() if t["to"]==n)) for n,T in FULL["tissues"].items()}
print("time constants (min):", {k: round(v,2) for k,v in sorted(tau.items(), key=lambda kv: kv[1])})
ref = {d: run(FULL, D) for d,D in DOSES.items()}
for d,D in DOSES.items():
    alt = run(FULL, D, method="Radau")
    print(f"{d}: mass balance {ref[d]['balance']:+.1e}; LSODA vs Radau max rel diff {np.max(np.abs(alt['plasma']/ref[d]['plasma']-1)):.1e}; "
          f"liver outflow conc at 2 min vs Km: plasma {ref[d]['plasma'][0]:.2f} ug/mL (Km 2)")

# ---- data in hand and tolerance --------------------------------------------------------------
rng = np.random.default_rng(7); sd = 0.15
res = []
for d in DOSES:
    for key in ("plasma","brain"):
        obs = ref[d][key]*np.exp(rng.normal(0, sd, ref[d][key].size)); res.append(np.log(obs/ref[d][key]))
misfit = float(np.sqrt(np.mean(np.concatenate(res)**2)))
TOL = misfit/5
print(f"synthetic data: 15% log-normal noise; fine-model misfit to them (RMS log residual) = {misfit:.3f}; tolerance = one fifth = {100*TOL:.1f}%")

# ---- the ladder ------------------------------------------------------------------------------
steps = [("full model", "-", lambda g: g)]
steps += [("prune rest", "prune", lambda g: prune(g,"rest")),
          ("prune heart", "prune", lambda g: prune(g,"heart")),
          ("prune brain as a state, keep as readout", "prune", lambda g: prune(g,"brain",keep_readout=True)),
          ("prune kidney, clearance converted", "prune", lambda g: prune(g,"kidney")),
          ("mass muscle + skin + adipose", "mass", lambda g: mass(g,["muscle","skin","adipose"],"slow")),
          ("mass gut into liver", "mass", mass_gut_into_liver)]
rows = []; g = FULL
for label, verb, f in steps:
    g = f(g); row = dict(step=label, verb=verb, compartments=1+len(g["tissues"]))
    for d,D in DOSES.items():
        r = run(g, D); k = "low" if d.startswith("low") else "high"
        row[f"plasma_{k}"] = float(np.max(np.abs(r["plasma"]/ref[d]["plasma"]-1))); row[f"brain_{k}"] = float(np.max(np.abs(r["brain"]/ref[d]["brain"]-1)))
        row[f"auc_{k}"] = float(r["auc"]/ref[d]["auc"]-1)
    rows.append(row)
base = g
for label, how in [("liver into blood, liver at quasi-steady state", "qss"), ("liver into blood, low-dose clearance carried over", "low-dose")]:
    g2 = liver_into_blood(base, how); row = dict(step=label, verb="prune", compartments=1+len(g2["tissues"]))
    for d,D in DOSES.items():
        r = run(g2, D); k = "low" if d.startswith("low") else "high"
        row[f"plasma_{k}"] = float(np.max(np.abs(r["plasma"]/ref[d]["plasma"]-1))); row[f"brain_{k}"] = float(np.max(np.abs(r["brain"]/ref[d]["brain"]-1)))
        row[f"auc_{k}"] = float(r["auc"]/ref[d]["auc"]-1)
    rows.append(row)

import pandas as pd
df = pd.DataFrame(rows)
df["worst"] = df[[c for c in df.columns if c.startswith(("plasma","brain"))]].max(axis=1)
df["inside_tolerance"] = df["worst"] <= TOL
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
show = df.copy()
for c in show.columns:
    if c.startswith(("plasma","brain","auc","worst")): show[c] = (100*show[c]).round(2)
print(show.to_string(index=False))
# where in time does the brain readout miss?
gb = prune(prune(prune(FULL,"rest"),"heart"),"brain",keep_readout=True)
for d,D in DOSES.items():
    r = run(gb, D); print(d, "brain readout error at 15, 60, 240 min (%):", np.round(100*(r["brain"]/ref[d]["brain"]-1),2))
slow = base["tissues"]["slow"]; print("massed slow compartment: V", round(slow["V"],2), "Kp", round(slow["Kp"],3), "= sum(V*Kp)/sum(V) of muscle, skin, adipose")
df.to_csv("gardening_trial_ladder.csv", index=False)


# ---- cell 2: single-edit errors ----
def errs(g, tmin=0.0):
    out = {}
    for d,D in DOSES.items():
        r = run(g, D); k = "low" if d.startswith("low") else "high"
        mp = T_PLASMA >= tmin; mb = T_BRAIN >= tmin
        out[k] = dict(plasma=np.abs(r["plasma"]/ref[d]["plasma"]-1), brain=np.abs(r["brain"]/ref[d]["brain"]-1), mp=mp, mb=mb)
    return out
def worst(g, tmin=0.0):
    e = errs(g, tmin); return max(max(e[k]["plasma"][e[k]["mp"]].max(), e[k]["brain"][e[k]["mb"]].max()) for k in e)

# 1. the 6-compartment garden from part 1: plasma error by sample time
g6 = prune(prune(prune(prune(FULL,"rest"),"heart"),"brain",True),"kidney")
e = errs(g6)
print("6-compartment garden, plasma error (%) at", T_PLASMA.astype(int), "min")
for k in e: print("  ", k, np.round(100*e[k]["plasma"],2))

# 2. each edit alone, applied to the full model, for two windows
single = {
 "prune heart (tau 0.36)":   lambda g: prune(g,"heart"),
 "prune rest (tau 0.55)":    lambda g: prune(g,"rest"),
 "prune brain, keep readout (tau 1.02)": lambda g: prune(g,"brain",True),
 "prune kidney, convert clearance (tau 1.85)": lambda g: prune(g,"kidney"),
 "mass muscle+skin+adipose (tau 18-21)": lambda g: mass(g,["muscle","skin","adipose"],"slow"),
 "mass gut into liver (tau 2.3, 4.3)":   mass_gut_into_liver,
 "liver into blood, quasi-steady state": lambda g: liver_into_blood(mass_gut_into_liver(g),"qss"),
}
print(f"\neach edit alone against the full model; worst error (%) over plasma and brain samples, both doses; tolerance {100*TOL:.1f}%")
tab = []
for name,f in single.items():
    gg = f(FULL); tab.append(dict(edit=name, all_samples=round(100*worst(gg),2), from_15_min=round(100*worst(gg,15),2)))
print(pd.DataFrame(tab).to_string(index=False))

# 3. greedy smallest garden inside tolerance, for each window: add the cheapest edit while the result stays inside
def greedy(tmin):
    g = FULL; done = []; avail = dict(single)
    avail.pop("liver into blood, quasi-steady state")
    while True:
        best = None
        cands = dict(avail)
        if "mass gut into liver (tau 2.3, 4.3)" in done and "liver" in g["tissues"]:
            cands["liver into blood, quasi-steady state"] = lambda x: liver_into_blood(x,"qss")
        for name,f in cands.items():
            if name in done: continue
            try: w = worst(f(g), tmin)
            except KeyError: continue
            if w <= TOL and (best is None or w < best[1]): best = (name, w, f)
        if best is None: return g, done
        g = best[2](g); done.append(best[0])
for tmin,label in [(0,"all samples (from 2 min)"), (15,"samples from 15 min on")]:
    g, done = greedy(tmin)
    print(f"\n{label}: smallest garden inside tolerance has {1+len(g['tissues'])} compartments: blood + {list(g['tissues'])}; readouts {list(g['readouts'])}")
    print("   edits in order:", done); print(f"   worst error {100*worst(g,tmin):.2f}%")
    for d,D in DOSES.items(): print(f"   {d}: plasma AUC change {100*(run(g,D)['auc']/ref[d]['auc']-1):+.2f}%")


# ---- cell 3: liver into blood with scaled storage ----
def liver_into_blood_scaled(g):
    g = copy.deepcopy(g); L = g["tissues"].pop("liver")
    cli = L["Vmax"]/L["Km"]; ratio = L["Q"]/(L["Q"]+cli)          # liver outflow conc / blood conc at low concentration
    g["Sb"] += L["V"]*L["Kp"]*ratio
    g["blood_elim"].append(dict(kind="qss", Qh=L["Q"], Vmax=L["Vmax"], Km=L["Km"]))
    return g, ratio
base3 = mass_gut_into_liver(FULL)
gA = liver_into_blood(base3, "qss"); gB, ratio = liver_into_blood_scaled(base3)
print(f"liver outflow/blood concentration ratio at low concentration: {ratio:.3f}")
for name, gg in [("full storage added (as the skill says)", gA), ("storage scaled by outflow ratio", gB)]:
    e = errs(gg)
    print(name)
    for k in e: print(f"   {k:4s} plasma error (%) at 2..480 min:", np.round(100*e[k]["plasma"],1))
# brain: lag of a fast tissue behind falling blood
for d,D in DOSES.items():
    r = ref[d]; i15 = list(T_PLASMA).index(15); i30 = list(T_PLASMA).index(30)
    rate = np.log(r["plasma"][i15]/r["plasma"][i30])/15
    print(f"{d}: plasma falls {100*rate:.1f}% per min between 15 and 30 min; brain tau 1.02 min -> expected readout lag about {100*rate*1.02:.1f}%")

