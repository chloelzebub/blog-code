"""garden.py -- a compartment garden as a graph, and the gardening verbs as graph edits.

A garden is a set of nodes (compartments) and edges (arrows). Every node has a volume V and a
partition coefficient Kp. Drug leaves a node through an arrow at rate Q * C_out, where
C_out = A / (V * Kp) is the concentration in the blood leaving it (blood:plasma ratio 1).
Clearance acts on the same C_out. Everything is linear, so the garden is one matrix:

    dA/dt = M A,   M[d, s] += Q / (V_s Kp_s),   M[s, s] -= Q / (V_s Kp_s)

Units: mL, min, ug. Parameters below are illustrative round numbers for a ~25 g mouse with a
small subcutaneous tumor, chosen to show the verbs. They are not sourced values.
"""
from __future__ import annotations

import copy
import numpy as np
from scipy.linalg import expm

# ---- illustrative garden ----
QCO = 10.0                                     # cardiac output, mL/min
TISSUES = {   # name: (V mL, fraction of cardiac output, Kp)
    "heart":   (0.12, 0.066, 2.0),
    "brain":   (0.42, 0.033, 0.5),
    "kidney":  (0.42, 0.091, 4.0),
    "bone":    (2.70, 0.110, 1.0),
    "muscle":  (9.60, 0.159, 3.0),
    "skin":    (4.10, 0.058, 3.0),
    "adipose": (1.80, 0.070, 8.0),
    "gut":     (1.05, 0.140, 3.0),   # portal: drains to liver
    "spleen":  (0.09, 0.011, 3.0),   # portal: drains to liver
    "tumor":   (0.30, 0.010, 2.0),
}
PORTAL = {"gut", "spleen"}
LIVER = (1.37, 0.020, 5.0)           # V, hepatic-artery fraction, Kp
CLINT = 1.7                          # liver clearance on C_out, mL/min
V_VEN, V_ART, V_LUNG, KP_LUNG = 1.2, 0.6, 0.18, 1.0


class Garden:
    def __init__(self):
        self.nodes = {}     # name -> [V, Kp]
        self.edges = []     # [src, dst, Q]
        self.cl = {}        # name -> clearance

    # --- building ---
    def node(self, name, V, Kp=1.0):
        self.nodes[name] = [float(V), float(Kp)]

    def arrow(self, src, dst, Q):
        self.edges.append([src, dst, float(Q)])

    def copy(self):
        return copy.deepcopy(self)

    # --- the matrix ---
    def matrix(self):
        names = list(self.nodes)
        idx = {n: i for i, n in enumerate(names)}
        M = np.zeros((len(names), len(names)))
        for s, d, Q in self.edges:
            V, Kp = self.nodes[s]
            M[idx[d], idx[s]] += Q / (V * Kp)
            M[idx[s], idx[s]] -= Q / (V * Kp)
        for n, cl in self.cl.items():
            V, Kp = self.nodes[n]
            M[idx[n], idx[n]] -= cl / (V * Kp)
        return names, M

    def tau(self, name):
        """time constant V*Kp/Q_out of a node (min)."""
        V, Kp = self.nodes[name]
        qout = sum(Q for s, d, Q in self.edges if s == name)
        return V * Kp / qout if qout > 0 else np.inf

    # --- verbs ---
    def mass(self, members, new):
        """merge nodes into one: V = sum V, Kp = sum(V Kp)/sum V, arrows redirected; arrows inside
        the new node disappear and parallel arrows add up."""
        V = sum(self.nodes[m][0] for m in members)
        VK = sum(self.nodes[m][0] * self.nodes[m][1] for m in members)
        cl = sum(self.cl.pop(m, 0.0) for m in members)
        for m in members:
            del self.nodes[m]
        self.nodes[new] = [V, VK / V]
        if cl:
            self.cl[new] = cl
        e = {}
        for s, d, Q in self.edges:
            s2 = new if s in members else s
            d2 = new if d in members else d
            if s2 == d2:
                continue
            e[(s2, d2)] = e.get((s2, d2), 0.0) + Q
        self.edges = [[s, d, Q] for (s, d), Q in e.items()]
        return self

    def prune(self, name, into):
        """cut a fast node's arrows and keep its capacity in `into` (quasi-steady state).
        Same arithmetic as mass, but the reason differs: the arrows carry gross flow and almost
        no net flow, so they can go."""
        return self.mass([into, name], into)

    def shape_permeability(self, name, PS, f_vasc=0.05):
        """replace a perfusion-limited node by a vascular space and an extravascular space joined
        by a membrane with permeability-surface product PS (mL/min)."""
        V, Kp = self.nodes.pop(name)
        Vv, Ve = f_vasc * V, (1 - f_vasc) * V
        Kpe = (V * Kp - Vv) / Ve           # same total capacity as before
        vas, ext = name + "_vasc", name + "_ext"
        self.nodes[vas] = [Vv, 1.0]
        self.nodes[ext] = [Ve, Kpe]
        self.edges = [[vas if s == name else s, vas if d == name else d, Q] for s, d, Q in self.edges]
        self.arrow(vas, ext, PS)
        self.arrow(ext, vas, PS)
        return self

    def divide(self, name, frac_inner, k_exchange):
        """split a node into outer and inner parts that exchange with conductance k_exchange (mL/min).
        Arrows in and out of the node stay on the outer part."""
        V, Kp = self.nodes.pop(name)
        outer, inner = name + "_rim", name + "_core"
        self.nodes[outer] = [(1 - frac_inner) * V, Kp]
        self.nodes[inner] = [frac_inner * V, Kp]
        self.edges = [[outer if s == name else s, outer if d == name else d, Q] for s, d, Q in self.edges]
        self.arrow(outer, inner, k_exchange)
        self.arrow(inner, outer, k_exchange)
        return self


def full_garden():
    g = Garden()
    g.node("venous", V_VEN)
    g.node("arterial", V_ART)
    g.node("lung", V_LUNG, KP_LUNG)
    g.arrow("venous", "lung", QCO)
    g.arrow("lung", "arterial", QCO)
    g.node("liver", LIVER[0], LIVER[2])
    q_portal = 0.0
    for t, (V, f, Kp) in TISSUES.items():
        g.node(t, V, Kp)
        g.arrow("arterial", t, f * QCO)
        if t in PORTAL:
            g.arrow(t, "liver", f * QCO)
            q_portal += f * QCO
        else:
            g.arrow(t, "venous", f * QCO)
    q_rest = QCO * (1 - sum(f for _, f, _ in TISSUES.values()) - LIVER[1])
    g.node("rest", 1.0, 1.0)                  # everything not listed, so flows sum to cardiac output
    g.arrow("arterial", "rest", q_rest)
    g.arrow("rest", "venous", q_rest)
    g.arrow("arterial", "liver", LIVER[1] * QCO)
    g.arrow("liver", "venous", LIVER[1] * QCO + q_portal)
    g.cl["liver"] = CLINT
    return g


def simulate(g, t_min, dose=250.0, into="venous", dose_times=(0.0,)):
    """amounts (ug) at times t_min after bolus doses into `into` (a merged node keeps working
    if `into` was merged: pass its new name)."""
    names, M = g.matrix()
    t = np.asarray(t_min, float)
    A = np.zeros((len(t), len(names)))
    for td in dose_times:
        a0 = np.zeros(len(names)); a0[names.index(into)] = dose
        w, V = np.linalg.eig(M)
        c = np.linalg.solve(V, a0)
        for k, tk in enumerate(t):
            if tk >= td:
                A[k] += np.real(V @ (c * np.exp(w * (tk - td))))
    return names, A


def conc(g, names, A, node):
    """blood-equivalent concentration leaving a node (for blood: blood concentration)."""
    V, Kp = g.nodes[node]
    return A[:, names.index(node)] / (V * Kp)


def tissue_conc(g, names, A, node):
    """concentration in the tissue itself (amount / volume)."""
    V, _ = g.nodes[node]
    return A[:, names.index(node)] / V


# ---- graft: Simeoni-style tumor growth inhibition (illustrative parameters) ----
def _row(g, node, names, V, c):
    """coefficients of the eigen-expansion of the tissue concentration in `node`; a list of nodes
    gives their volume-weighted mean (the whole tumor after it has been shaped or divided)."""
    nodes = [node] if isinstance(node, str) else list(node)
    vol = sum(g.nodes[n][0] for n in nodes)
    return sum(V[names.index(n)] for n in nodes) * c / vol


def conc_fn(g, node, dose_times=(0.0,), dose=250.0, into=None):
    """exact tissue concentration (ug/mL) in `node` (or the mean over a list of nodes) as a function
    of time (min), for bolus doses into blood at dose_times (min). Built from the eigenvectors of the
    garden's matrix, so the sharp peak in the first minutes after each dose is not lost to a
    sampling grid."""
    names, M = g.matrix()
    w, V = np.linalg.eig(M)
    a0 = np.zeros(len(names)); a0[names.index(into or blood_node(g))] = dose
    row = _row(g, node, names, V, np.linalg.solve(V, a0))
    td = np.asarray(dose_times, float)

    def C(t_min):
        dt = t_min - td
        dt = dt[dt >= 0]
        return float(np.real((row[None, :] * np.exp(np.outer(dt, w))).sum())) if dt.size else 0.0
    return C


def tgi(C, dose_days, t_eval, lam0=0.30, lam1=0.10, k1=1.0, k2=2.5, w0=0.3, psi=20.0, emax=None, ec50=None):
    """tumor weight (g) at times t_eval (days), driven by the concentration function C(t in min)
    (ug/mL), or C=None for no drug.
    x1 proliferating; x2..x4 damaged cells in transit; w = x1 + x2 + x3 + x4.

    Drug effect on x1 is linear, k2 * C, unless emax and ec50 are given; then it saturates,
    emax * C / (ec50 + C) (per day).

    Numerics: the concentration peaks about 3 min after a bolus, while the tumor changes over days.
    A fixed step or a sampled concentration misses part of each peak (a 5-min grid loses 4% of the
    exposure and shifted day-21 weights by up to 10%), so the integration restarts at every dose with
    an adaptive stiff solver and evaluates C exactly."""
    from scipy.integrate import solve_ivp
    t_eval = np.asarray(t_eval, float)

    def kill(c):
        return k2 * c if emax is None else emax * c / (ec50 + c)

    def f(t, x):
        c = C(t * 1440.0) if C is not None else 0.0
        w = x.sum()
        grow = lam0 * x[0] / (1 + (lam0 / lam1 * w) ** psi) ** (1 / psi)
        d = kill(c) * x[0]
        return [grow - d, d - k1 * x[1], k1 * x[1] - k1 * x[2], k1 * x[2] - k1 * x[3]]

    edges = sorted({float(t_eval[0]), float(t_eval[-1]), *[float(d) for d in dose_days if t_eval[0] < d < t_eval[-1]]})
    x = np.array([w0, 0.0, 0.0, 0.0])
    out = np.empty_like(t_eval)
    for a, b in zip(edges[:-1], edges[1:]):
        sol = solve_ivp(f, [a, b], x, method="LSODA", rtol=1e-9, atol=1e-12, first_step=1e-6, dense_output=True)
        sel = (t_eval >= a) & (t_eval <= b)
        if sel.any():
            out[sel] = sol.sol(t_eval[sel]).sum(axis=0)
        x = sol.y[:, -1]
    return out


def auc(g, node, into=None, dose=250.0):
    """exact AUC from 0 to infinity (ug min / mL) of the tissue concentration in `node` (or the mean
    over a list of nodes) after one bolus: integrating dA/dt = M A gives the integral of A as -M^-1 A(0)."""
    names, M = g.matrix()
    a0 = np.zeros(len(names)); a0[names.index(into or blood_node(g))] = dose
    nodes = [node] if isinstance(node, str) else list(node)
    x = -np.linalg.solve(M, a0)
    return float(sum(x[names.index(n)] for n in nodes) / sum(g.nodes[n][0] for n in nodes))


def peak(g, node, into=None):
    """peak tissue concentration (ug/mL) after one bolus, and its time (min)."""
    C = conc_fn(g, node, into=into)
    t = np.geomspace(0.01, 3000, 4000)
    c = np.array([C(x) for x in t])
    return float(c.max()), float(t[c.argmax()])


# ---- the reduction ladder: one verb per step, from 15 compartments down to 3 ----
Q_PORTAL_FRAC = sum(TISSUES[n][1] for n in PORTAL)      # 0.151 of cardiac output


def well_stirred(q, clint):
    """blood clearance of a flow-limited eliminating organ: what clint becomes once the organ is
    merged into blood and its flow limit is gone."""
    return q * clint / (q + clint)


def ladder(convert_clearance=True):
    """list of (label, verb, garden), each one edit smaller than the one before."""
    g = full_garden()
    out = [("full", "-", g.copy())]

    def step(label, verb, fn):
        fn(g)
        out.append((label, verb, g.copy()))

    step("venous + arterial", "mass", lambda g: g.mass(["venous", "arterial"], "blood"))
    for n in ["lung", "heart", "brain", "rest", "kidney"]:
        step(n, "prune", lambda g, n=n: g.prune(n, "blood"))
    step("muscle + skin + adipose", "mass", lambda g: g.mass(["muscle", "skin", "adipose"], "slow"))
    step("gut + spleen", "mass", lambda g: g.mass(["gut", "spleen"], "portal"))
    step("bone", "prune", lambda g: g.prune("bone", "blood"))
    step("portal + liver", "mass", lambda g: g.mass(["portal", "liver"], "liver"))

    def last(g):
        cl = g.cl.get("liver", 0.0)
        g.mass(["blood", "liver"], "central")
        if convert_clearance:
            g.cl["central"] = well_stirred((LIVER[1] + Q_PORTAL_FRAC) * QCO, cl)
    step("liver into blood", "mass", last)
    return out


def blood_node(g):
    for b in ("central", "blood", "venous"):
        if b in g.nodes:
            return b
