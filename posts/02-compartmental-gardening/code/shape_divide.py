"""Shape and divide, applied to the tumor of the six-compartment garden, judged on the graft.

Shape: the tumor's arrow goes from perfusion-limited to permeability-limited (a vascular and an
extravascular space joined by a membrane with permeability-surface product PS). The graft is driven
by the whole-tumor concentration (vascular plus extravascular amount over tumor volume).
Divide: the tumor splits into a rim (40% of volume) that exchanges with blood and a core (60%)
that exchanges only with the rim. The graft is driven by the rim, the core, or the whole tumor.

For each variant: exact tumor AUC and peak after one 250 ug bolus relative to the unshaped, undivided
six-compartment garden, and day-21 tumor weight under five daily boluses for a linear and a
saturating drug effect.

run: python code/shape_divide.py      writes results/shape_divide.csv
"""
import csv
from pathlib import Path

import garden as G
import ladder_results as L

POST = Path(__file__).resolve().parents[1]
Q_TUMOR = G.TISSUES["tumor"][1] * G.QCO          # mL/min


def six():
    g = G.ladder(True)[8][2]
    assert len(g.nodes) == 6
    return g


def row(label, verb, g, node, ref):
    pk, tpk = G.peak(g, node)
    return dict(variant=label, verb=verb, auc_ratio=G.auc(g, node) / ref["auc"], peak_ratio=pk / ref["peak"],
                t_peak_min=tpk, w21_linear=L.w21(g, node), w21_emax=L.w21(g, node, **L.EMAX))


def main():
    base = six()
    ref = dict(auc=G.auc(base, "tumor"), peak=G.peak(base, "tumor")[0])
    rows = [row("tumor as is", "-", base, "tumor", ref)]
    for ratio in (100.0, 1.0, 0.1, 0.01):
        g = six().shape_permeability("tumor", PS=ratio * Q_TUMOR)
        rows.append(row(f"PS/Q = {ratio:g}", "shape", g, ["tumor_vasc", "tumor_ext"], ref))
    for kx in (0.05, 0.005, 0.0005):
        g = six().divide("tumor", frac_inner=0.6, k_exchange=kx)
        for part, node in (("rim", "tumor_rim"), ("core", "tumor_core"), ("whole", ["tumor_rim", "tumor_core"])):
            rows.append(row(f"exchange {kx:g} mL/min, graft on {part}", "divide", g, node, ref))
    for r in rows:
        r["w21_linear_rel"] = r["w21_linear"] / rows[0]["w21_linear"] - 1
        r["w21_emax_rel"] = r["w21_emax"] / rows[0]["w21_emax"] - 1
    with open(POST / "results" / "shape_divide.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.5g}" if isinstance(v, float) else v) for k, v in r.items()})
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == "__main__":
    main()
