"""checks on the garden and the edits (run: python -m pytest code/tests)."""
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import garden as G  # noqa: E402


def test_mass_balance():
    names, M = G.full_garden().matrix()
    sums = M.sum(axis=0)
    liver = names.index("liver")
    assert np.max(np.abs(np.delete(sums, liver))) < 1e-12
    assert sums[liver] < 0


def test_eigen_solution_matches_ode_solver():
    g = G.full_garden()
    names, M = g.matrix()
    t = np.linspace(0, 600, 61)
    _, A = G.simulate(g, t)
    a0 = np.zeros(len(names)); a0[names.index("venous")] = 250.0
    sol = solve_ivp(lambda _, a: M @ a, [0, 600], a0, t_eval=t, method="LSODA", rtol=1e-10, atol=1e-12)
    v = names.index("venous")
    rel = np.abs(A[1:, v] - sol.y[v, 1:]) / sol.y[v, 1:]
    assert rel.max() < 1e-5


def test_mass_is_exact_for_equal_time_constants():
    g = G.full_garden()
    V_m, Kp_m = g.nodes["muscle"]; V_s, _ = g.nodes["skin"]
    tau_m = g.tau("muscle")
    q_s = sum(Q for s, d, Q in g.edges if s == "skin")
    g.nodes["skin"][1] = tau_m * q_s / V_s           # skin's tau now equals muscle's
    h = g.copy().mass(["muscle", "skin"], "ms")
    t = np.linspace(0, 1440, 97)
    n1, A1 = G.simulate(g, t); n2, A2 = G.simulate(h, t)
    assert np.max(np.abs(G.conc(g, n1, A1, "venous") - G.conc(h, n2, A2, "venous"))) < 1e-10


def test_ladder_sizes_and_clearance():
    lad = G.ladder(True)
    assert [len(g.nodes) for _, _, g in lad][-1] == 3
    assert [len(g.nodes) for _, _, g in lad][8] == 6
    cl = lad[-1][2].cl["central"]
    assert abs(cl - G.well_stirred(1.71, 1.7)) < 1e-12
    assert G.ladder(False)[-1][2].cl["central"] == G.CLINT


def test_total_amount_conserved_without_clearance():
    g = G.full_garden(); g.cl = {}
    t = np.linspace(0, 1440, 25)
    _, A = G.simulate(g, t)
    assert np.allclose(A.sum(axis=1), 250.0, rtol=1e-8)


def test_tumor_auc_is_kp_times_dose_over_blood_clearance():
    g = G.full_garden()
    qh = (G.LIVER[1] + G.Q_PORTAL_FRAC) * G.QCO
    expected = G.TISSUES["tumor"][2] * 250.0 / G.well_stirred(qh, G.CLINT)
    assert abs(G.auc(g, "tumor") / expected - 1) < 1e-12
    for _, _, h in G.ladder(True):
        assert abs(G.auc(h, "tumor") / expected - 1) < 1e-12


def test_conc_fn_matches_simulate():
    g = G.full_garden()
    t = np.array([0.5, 3.0, 30.0, 300.0])
    names, A = G.simulate(g, t)
    C = G.conc_fn(g, "tumor")
    assert np.allclose([C(x) for x in t], G.tissue_conc(g, names, A, "tumor"), rtol=1e-9)


def test_linear_effect_depends_on_exposure_only():
    doses = [d * 1440.0 for d in range(5)]
    w = [G.tgi(G.conc_fn(g, "tumor", doses), range(5), [0.0, 21.0])[-1]
         for g in (G.full_garden(), G.ladder(True)[-1][2])]
    assert abs(w[1] / w[0] - 1) < 1e-3


def test_untreated_growth_is_exponential_then_linear():
    w = G.tgi(None, [], [0.0, 1.0, 20.0, 21.0], w0=0.01)
    assert abs(w[1] / w[0] - np.exp(0.30)) < 1e-3          # exponential at small weight
    assert abs((w[3] - w[2]) - 0.10) < 2e-3                # linear, slope lam1, at large weight
