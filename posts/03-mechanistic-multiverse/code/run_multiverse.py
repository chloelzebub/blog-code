"""Fit all 48 structures to the synthetic data, sample the parameter sets that fit well enough,
and compute the four predictions for every member.

run: python code/run_multiverse.py     writes results/data.csv, results/fits.csv, results/members.csv
(about 5 minutes on 4 cores). Each structure's fit is cached in results/cache/, so an interrupted
run picks up where it stopped; delete that folder to refit from scratch.
"""
import csv
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import multiverse as MV  # noqa: E402

DELTA_MAX = 12.0     # keep members up to chi2_min + DELTA_MAX; figures filter to smaller cutoffs
OUT = MV.POST / "results"


CACHE = MV.POST / "results" / "cache"


def slug(s, fixed=None):
    tag = "".join(f"_{k}{v:.3g}" for k, v in (fixed or {}).items())
    return f"{s.growth.replace(' ', '')}_{s.effect}_n{s.transit}_r{int(s.resist)}{tag}"


def fit_one(job):
    s, fixed = job
    f = CACHE / f"{slug(s, fixed)}.npz"
    if f.exists():
        z = np.load(f)
        free = z["free"] if "free" in z.files else np.ones(len(z["th"]), bool)
        return s, fixed, z["th"], float(z["chi2"]), z["J"], free
    d = MV.make_data()
    th, chi2, J, free = MV.fit(s, d, fixed=fixed, starts=6 if not fixed else 3)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(f, th=th, chi2=chi2, J=J, free=free)
    return s, fixed, th, chi2, J, free


def main():
    t0 = time.time()
    d = MV.make_data()
    OUT.mkdir(exist_ok=True)
    with open(OUT / "data.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["day", "control", "treated"])
        for row in zip(d["t"], d["control"], d["treated"]):
            w.writerow([f"{x:.6g}" for x in row])
    structs = MV.all_structures()
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else float("inf")     # seconds; for chunked runs
    jobs = [(s, None) for s in structs] + [(s, fx) for s in structs for fx in MV.profiles(s)]
    todo = [j for j in jobs if not (CACHE / f"{slug(*j)}.npz").exists()]
    with Pool(4) as pool:
        for _ in pool.imap_unordered(fit_one, todo):
            if time.time() - t0 > budget:
                pool.terminate()
                print("budget reached; run again to continue")
                return
    fits = [fit_one(j) for j in jobs]
    chi2_min = min(f[3] for f in fits)
    print(f"fits done in {time.time() - t0:.0f} s; best chi2 {chi2_min:.2f}")
    with open(OUT / "fits.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["growth", "effect", "transit", "resist", "n_params", "chi2", "params"])
        for s, fixed, th, chi2, _, _ in sorted(fits, key=lambda x: x[3]):
            if fixed:
                continue
            names = [n for n, _ in s.params()]
            w.writerow([s.growth, s.effect, s.transit, int(s.resist), len(names), f"{chi2:.4f}",
                        json.dumps({n: float(f"{v:.5g}") for n, v in zip(names, th)})])
    rows = []
    for i, (s, fixed, th, chi2, J, free) in enumerate(fits):
        if chi2 > chi2_min + DELTA_MAX:
            continue
        members, c2 = MV.sample_set(s, th, J, d, chi2_min + DELTA_MAX, free=free, seed=i,
                                    keep=40 if not fixed else 8)
        if len(members) == 0:
            continue
        pr = MV.predictions(s, members)
        names = [n for n, _ in s.params()]
        for j in range(len(members)):
            rows.append(dict(growth=s.growth, effect=s.effect, transit=s.transit, resist=int(s.resist),
                             source="best fit" if not fixed else "profile " + ",".join(f"{k}={v:.3g}" for k, v in fixed.items()),
                             member=j, chi2=c2[j], delta=c2[j] - chi2_min,
                             **{k: v[j] for k, v in pr.items()},
                             params=json.dumps({n: float(f"{v:.5g}") for n, v in zip(names, members[j])})))
    with open(OUT / "members.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    print(f"{len(rows)} members from {len({(r['growth'], r['effect'], r['transit'], r['resist']) for r in rows})} "
          f"structures; total {time.time() - t0:.0f} s")
    truth = MV.predictions(MV.truth_structure(), MV.truth_theta())
    with open(OUT / "truth.json", "w") as f:
        json.dump({k: float(v[0]) for k, v in truth.items()} | {"chi2_truth": float(
            (MV.residuals(MV.truth_structure(), MV.truth_theta(), d) ** 2).sum())}, f, indent=1)


if __name__ == "__main__":
    main()
