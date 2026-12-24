"""checks on the multiverse models (run: python -m pytest code/tests)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import multiverse as MV  # noqa: E402

T = np.array([0.0, 3.0, 7.0, 14.0])


def test_structure_count():
    assert len(MV.all_structures()) == 48


def test_exponential_matches_closed_form():
    s = MV.Structure("exponential", "linear", 0, False)
    _, V = MV.simulate(s, [100.0, 0.2, 1.0], doses=(), t_end=14, t_out=T)
    assert np.allclose(V[0], 100 * np.exp(0.2 * T), rtol=1e-6)


def test_gompertz_matches_closed_form():
    s = MV.Structure("Gompertz", "linear", 0, False)
    V0, a, K = 80.0, 0.12, 3000.0
    _, V = MV.simulate(s, [V0, a, K, 1.0], doses=(), t_end=14, t_out=T)
    exact = K * np.exp(np.log(V0 / K) * np.exp(-a * T))
    assert np.allclose(V[0], exact, rtol=1e-5)


def test_resistant_cells_ignore_drug():
    s = MV.Structure("exponential", "linear", 1, True)
    th = [100.0, 0.2, 5.0, 1.0, 0.5]
    _, Vd = MV.simulate(s, th, doses=MV.schedule(), t_end=14, t_out=T)
    _, V0 = MV.simulate(s, th, doses=(), t_end=14, t_out=T)
    assert np.all(Vd[0] <= V0[0] + 1e-9) and Vd[0, -1] >= 0.5 * V0[0, -1] * 0.999


def test_drug_input_is_linear_in_dose():
    t = np.linspace(7, 8, 50)
    c1 = MV.concentration(t, MV.schedule((7,), 250.0))
    c2 = MV.concentration(t, MV.schedule((7,), 500.0))
    assert np.allclose(c2, 2 * c1, rtol=1e-9)


def test_batch_equals_single():
    s = MV.truth_structure()
    th = MV.truth_theta()
    _, Vb = MV.simulate(s, np.vstack([th, th * 1.1]), doses=MV.schedule(), t_end=14, t_out=T)
    _, Vs = MV.simulate(s, th, doses=MV.schedule(), t_end=14, t_out=T)
    assert np.allclose(Vb[0], Vs[0])
