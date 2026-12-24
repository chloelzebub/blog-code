"""Massing tissues with unequal time constants: the six-compartment garden with a more lipophilic
adipose (larger Kp), against the full garden with the same adipose, judged on the tumor curve and on
the grafted response for a linear and a saturating drug effect.

run: python code/adipose_sweep.py      writes results/adipose_sweep.csv
"""
import csv
from pathlib import Path

import numpy as np

import garden as G
import ladder_results as L

POST = Path(__file__).resolve().parents[1]
KPS = [8, 15, 30, 60, 100, 150, 200]


def gardens(kp):
    """(full, six) with adipose Kp set to kp."""
    base = G.TISSUES["adipose"]
    G.TISSUES["adipose"] = (base[0], base[1], float(kp))
    try:
        full, six = G.full_garden(), G.ladder(True)[8][2]
    finally:
        G.TISSUES["adipose"] = base
    assert len(six.nodes) == 6
    return full, six


def run():
    rows = []
    for kp in KPS:
        full, six = gardens(kp)
        cf, c6 = L.curve(full), L.curve(six)
        ok = (L.T1 >= 30) & (cf > 0.01 * cf.max())
        fold = np.max(np.maximum(c6[ok] / cf[ok], cf[ok] / c6[ok]))
        taus = {n: full.tau(n) for n in ("muscle", "skin", "adipose")}
        wf, w6 = L.w21(full), L.w21(six)
        ef, e6 = L.w21(full, **L.EMAX), L.w21(six, **L.EMAX)
        rows.append(dict(kp_adipose=kp, tau_muscle=taus["muscle"], tau_skin=taus["skin"], tau_adipose=taus["adipose"],
                         tau_spread=max(taus.values()) / min(taus.values()),
                         tumor_auc_ratio=G.auc(six, "tumor") / G.auc(full, "tumor"), worst_fold=fold,
                         w21_linear_full=wf, w21_linear_six=w6, w21_linear_rel=w6 / wf - 1,
                         w21_emax_full=ef, w21_emax_six=e6, w21_emax_rel=e6 / ef - 1))
    return rows


def main():
    rows = run()
    with open(POST / "results" / "adipose_sweep.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: f"{v:.6g}" for k, v in r.items()})
    for r in rows:
        print({k: round(float(v), 4) for k, v in r.items()})


if __name__ == "__main__":
    main()
