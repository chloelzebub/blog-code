"""Does the filter depend on the noise draw? Refit the 48 structures (best fits only, no profiles)
to data made with other noise seeds, and record which options of each assumption stay within
the cutoff.

run: python code/seed_check.py [seconds]     writes results/seed_check.csv
(about 1.5 minutes per seed on 4 cores; fits are cached in results/cache_seeds/)
"""
import csv
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import multiverse as MV  # noqa: E402

SEEDS = (1, 2, 3, 4, 5)
CUT = 4.0
CACHE = MV.POST / "results" / "cache_seeds"


def slug(seed, s):
    return f"seed{seed}_{s.growth.replace(' ', '')}_{s.effect}_n{s.transit}_r{int(s.resist)}"


def fit_one(job):
    seed, s = job
    f = CACHE / f"{slug(seed, s)}.npz"
    if f.exists():
        return seed, s, float(np.load(f)["chi2"])
    _, chi2, _, _ = MV.fit(s, MV.make_data(seed=seed))
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(f, chi2=chi2)
    return seed, s, chi2


def main():
    t0 = time.time()
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else float("inf")
    jobs = [(seed, s) for seed in SEEDS for s in MV.all_structures()]
    todo = [j for j in jobs if not (CACHE / f"{slug(*j)}.npz").exists()]
    with Pool(4) as pool:
        for _ in pool.imap(fit_one, todo):
            if time.time() - t0 > budget:
                pool.terminate()
                print(f"budget reached with {sum((CACHE / (slug(*j) + '.npz')).exists() for j in jobs)}/{len(jobs)} fits; run again")
                return
    res = [fit_one(j) for j in jobs]
    rows = []
    for seed in SEEDS:
        r = [(s, c) for sd, s, c in res if sd == seed]
        best = min(c for _, c in r)
        sb = min(r, key=lambda x: x[1])[0]
        row = dict(seed=seed, chi2_min=best, best_growth=sb.growth, best_effect=sb.effect, best_transit=sb.transit,
                   structures_in=sum(c <= best + CUT for _, c in r))
        for g in MV.GROWTH:
            row["d_" + g.replace(" ", "_")] = min(c for s, c in r if s.growth == g) - best
        for n in MV.TRANSIT:
            row[f"d_transit{n}"] = min(c for s, c in r if s.transit == n) - best
        row["d_linear"] = min(c for s, c in r if s.effect == "linear") - best
        row["d_Emax"] = min(c for s, c in r if s.effect == "Emax") - best
        rows.append(row)
    with open(MV.POST / "results" / "seed_check.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for row in rows:
            w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in row.items()})
            print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items()})


if __name__ == "__main__":
    main()
