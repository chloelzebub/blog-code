"""The reduction ladder: how each one-verb step changes tumor exposure and the grafted tumor response.

For every garden on the ladder (garden.ladder), with and without converting the liver's clearance
at the last step:
  - tumor AUC (exact, 0 to infinity) and peak over the full garden's, single 250 ug bolus
  - worst fold error of the tumor curve, where the full curve is above 1% of its peak, after 30 min
  - day-21 tumor weight under five daily boluses, for a linear drug effect and for a saturating one
    (Emax), relative to the full garden

run: python code/ladder_results.py      writes results/ladder.csv
"""
import csv
from pathlib import Path

import numpy as np

import garden as G

POST = Path(__file__).resolve().parents[1]
T1 = np.concatenate([np.arange(0, 60, 0.5), np.arange(60, 7 * 1440 + 1, 5.0)])      # min, for curve shape
DOSE_DAYS = [0.0, 1.0, 2.0, 3.0, 4.0]
DOSES = [d * 1440.0 for d in DOSE_DAYS]
TD = np.linspace(0, 21, 421)                                                        # days, for time courses
EMAX = dict(emax=4.0, ec50=0.5)     # per day, ug/mL: the tumor peak (11 ug/mL) is far above EC50, so the effect saturates


def curve(g, node="tumor", t=T1):
    C = G.conc_fn(g, node)
    return np.array([C(x) for x in t])


def w21(g, node="tumor", **kw):
    return float(G.tgi(G.conc_fn(g, node, DOSES), DOSE_DAYS, [0.0, 21.0], **kw)[-1])


def rows():
    full = G.full_garden()
    c_full = curve(full)
    auc_full, (peak_full, _) = G.auc(full, "tumor"), G.peak(full, "tumor")
    w_lin_full, w_emax_full = w21(full), w21(full, **EMAX)
    w_none = float(G.tgi(None, [], [0.0, 21.0])[-1])
    n_steps = len(G.ladder())
    out = []
    for convert in (True, False):
        for i, (label, verb, g) in enumerate(G.ladder(convert)):
            if not convert and i < n_steps - 1:
                continue                      # the two ladders differ only at the last step
            c = curve(g)
            ok = (T1 >= 30) & (c_full > 0.01 * c_full.max())
            fold = np.max(np.maximum(c[ok] / c_full[ok], c_full[ok] / c[ok]))
            wl, we = w21(g), w21(g, **EMAX)
            out.append(dict(
                step=i, label=label, verb=verb, compartments=len(g.nodes),
                clearance="converted" if convert else "carried over",
                tumor_auc_ratio=G.auc(g, "tumor") / auc_full,
                tumor_peak_ratio=G.peak(g, "tumor")[0] / peak_full,
                worst_fold=fold,
                w21_linear=wl, w21_linear_rel=wl / w_lin_full - 1,
                w21_emax=we, w21_emax_rel=we / w_emax_full - 1,
                w21_untreated=w_none, tumor_peak_full=peak_full,
            ))
    return out


def main():
    r = rows()
    out = POST / "results" / "ladder.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(r[0]))
        w.writeheader()
        for row in r:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in row.items()})
    for row in r:
        print(f"{row['step']:2d} {row['compartments']:2d} {row['verb']:5s} {row['label']:24s} {row['clearance']:12s} "
              f"AUC {row['tumor_auc_ratio']:.4f} peak {row['tumor_peak_ratio']:.3f} fold {row['worst_fold']:.3f} "
              f"W21lin {row['w21_linear']:.4f} ({100*row['w21_linear_rel']:+.2f}%) "
              f"W21emax {row['w21_emax']:.4f} ({100*row['w21_emax_rel']:+.2f}%)")
    print("untreated W21", r[0]["w21_untreated"], "tumor peak (full)", r[0]["tumor_peak_full"])


if __name__ == "__main__":
    main()
