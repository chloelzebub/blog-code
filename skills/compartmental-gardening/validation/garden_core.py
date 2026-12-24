
"""Shared code for the planted tests of the compartmental-gardening skill.
A model is a central compartment plus nodes. Each node has a volume V, an uptake clearance a (from central plasma),
an exit clearance b (acting on the node's concentration) and a destination ("central" or another node).
Flow-limited tissue: a = Q, b = Q/Kp. Everything is linear, so plasma curves come from a matrix exponential.
The gardening procedure is the skill's: try every single edit, score against the fine model, take the smallest error."""
import copy, itertools
import numpy as np
from scipy.linalg import expm
from scipy.integrate import solve_ivp

def model(Vc, CL, nodes):
    g = dict(central=dict(V=Vc, S=Vc, members=["central"]), CL=CL, nodes={})
    for n, d in nodes.items(): g["nodes"][n] = dict(V=d["V"], a=d["a"], b=d["b"], to=d.get("to", "central"), members=[n])
    return g
def ratios(g):
    """Equilibrium concentration of each node relative to central plasma (no elimination in nodes)."""
    r = {}
    def rr(n):
        if n not in r:
            N = g["nodes"][n]; feed = [m for m in g["nodes"] if g["nodes"][m]["to"] == n]
            r[n] = (N["a"] + sum(g["nodes"][m]["b"]*rr(m) for m in feed))/N["b"]
        return r[n]
    for n in g["nodes"]: rr(n)
    return r
def matrix(g):
    names = list(g["nodes"]); M = np.zeros((len(names)+1,)*2); Sc = g["central"]["S"]
    M[0, 0] = -(g["CL"] + sum(N["a"] for N in g["nodes"].values()))/Sc
    for i, nm in enumerate(names):
        N = g["nodes"][nm]; M[i+1, 0] += N["a"]/Sc; M[i+1, i+1] -= N["b"]/N["V"]
        j = 0 if N["to"] == "central" else names.index(N["to"])+1
        M[j, i+1] += N["b"]/N["V"]
    return M
def plasma(g, dt, nsteps, dose=1.0):
    """Plasma concentration after an i.v. bolus on a uniform grid 0, dt, ..., nsteps*dt."""
    M = matrix(g); P = expm(M*dt); A = np.zeros(M.shape[0]); A[0] = dose; out = [A[0]]
    for _ in range(nsteps): A = P @ A; out.append(A[0])
    return np.array(out)/g["central"]["S"]
def plasma_ode(g, dt, nsteps, dose=1.0):
    M = matrix(g); A0 = np.zeros(M.shape[0]); A0[0] = dose
    s = solve_ivp(lambda t, y: M @ y, (0, dt*nsteps), A0, method="Radau", t_eval=np.arange(nsteps+1)*dt, rtol=1e-10, atol=1e-14, jac=lambda t, y: M)
    return s.y[0]/g["central"]["S"]
def auc_inf(g, dose=1.0):
    M = matrix(g); A0 = np.zeros(M.shape[0]); A0[0] = dose
    return float((-np.linalg.solve(M, A0))[0]/g["central"]["S"])
def vss(g): return g["central"]["S"] + sum(g["nodes"][n]["V"]*r for n, r in ratios(g).items())

# ---- edits ----
def prune(g, n):
    """Remove a node by assuming it is always in equilibrium; its storage joins the central compartment."""
    g = copy.deepcopy(g); r = ratios(g)[n]; N = g["nodes"].pop(n)
    for m in g["nodes"].values():
        if m["to"] == n: m["to"] = N["to"]
    if N["to"] != "central": g["nodes"][N["to"]]["a"] += N["a"]
    g["central"]["S"] += N["V"]*r; g["central"]["V"] += N["V"]; g["central"]["members"] += N["members"]; return g
def mass(g, x, y):
    """Merge two nodes that drain to the same place: volumes, uptake and equilibrium storage add."""
    g = copy.deepcopy(g); r = ratios(g); A = g["nodes"][x]; B = g["nodes"].pop(y)
    S = A["V"]*r[x] + B["V"]*r[y]; a = A["a"] + B["a"]; V = A["V"] + B["V"]
    A.update(V=V, a=a, b=a*V/S, members=A["members"]+B["members"]); return g
def candidates(g):
    out = []; nodes = g["nodes"]; fed = {N["to"] for N in nodes.values()}
    for n in nodes: out.append((f"prune {'+'.join(nodes[n]['members'])}", lambda x, n=n: prune(x, n)))
    for x, y in itertools.combinations(nodes, 2):
        if nodes[x]["to"] == nodes[y]["to"] and x not in fed and y not in fed:
            out.append((f"mass {'+'.join(nodes[x]['members'])} with {'+'.join(nodes[y]['members'])}", lambda g_, x=x, y=y: mass(g_, x, y)))
    return out
def metrics(g, ref, dt, nsteps, iobs):
    c = plasma(g, dt, nsteps); t = np.arange(nsteps+1)*dt
    worst = float(np.max(np.abs(c[iobs]/ref[iobs]-1)))
    resid = float(np.trapezoid(np.abs(c-ref), t)/np.trapezoid(ref, t))
    return worst, resid
def greedy(g, ref, tol, use, dt, nsteps, iobs):
    log = []
    while True:
        best = None
        for name, f in candidates(g):
            gg = f(g); w, r = metrics(gg, ref, dt, nsteps, iobs); sc = w if use == "pointwise" else r
            if sc <= tol and (best is None or sc < best[0]): best = (sc, name, gg, w, r)
        if best is None: return g, log
        g = best[2]; log.append((best[1], 1+len(g["nodes"]), best[3], best[4]))
def groups(g): return [frozenset(g["central"]["members"])] + [frozenset(N["members"]) for N in g["nodes"].values()]

# ---- planting ----
def plant(true, s, seed, tau_fast, split=None):
    """Hide `true` in a finer model. Each node in `split` becomes three parts whose time constants (V/b) are
    tau/s, tau, tau*s, with shares chosen so that volume, uptake and storage add back to the planted values.
    One fast side compartment is cut out of the central compartment. s = 1 is an exact split."""
    rng = np.random.default_rng(seed); fine = dict(central=copy.deepcopy(true["central"]), CL=true["CL"], nodes={}); truth = {}
    split = list(true["nodes"]) if split is None else split
    for n, N in true["nodes"].items():
        if n not in split:
            fine["nodes"][n] = copy.deepcopy(N); truth[n] = {n}; continue
        f2 = rng.uniform(0.2, 0.6); f = [(1-f2)/(s+1), f2, (1-f2)*s/(s+1)]; m = [1/s, 1.0, s]; tau = N["V"]/N["b"]; truth[n] = set()
        for i in range(3):
            V = f[i]*N["V"]; b = V/(tau*m[i]); nm = f"{n}_{'abc'[i]}"
            fine["nodes"][nm] = dict(V=V, a=N["a"]/N["b"]*b, b=b, to=N["to"], members=[nm]); truth[n].add(nm)
    phi = rng.uniform(0.10, 0.25); Sf = phi*true["central"]["S"]
    fine["central"]["S"] -= Sf; fine["central"]["V"] -= Sf
    fine["nodes"]["fast"] = dict(V=Sf, a=Sf/tau_fast, b=Sf/tau_fast, to="central", members=["fast"])
    truth["central"] = {"central", "fast"}
    return fine, truth
def score(g, truth):
    gs = groups(g); planted = {frozenset(v) for v in truth.values()}
    crossing = [sorted(G) for G in gs if sum(bool(G & p) for p in planted) > 1]
    return set(gs) == planted, crossing
def taus(g): return {n: N["V"]/N["b"] for n, N in g["nodes"].items()}
