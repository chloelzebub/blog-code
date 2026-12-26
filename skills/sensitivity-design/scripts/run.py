"""Run a trusted model file or the supplied example. See --help."""
import argparse
import csv
import json
from pathlib import Path
import runpy

import sensitivity as sa


def plot(data, path):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    effects = data["sobol"]["effects"]
    names = sorted(effects, key=lambda k: effects[k]["total"], reverse=True)
    fig, ax = plt.subplots(figsize=(7, 1.8 + .6*len(names)), layout="constrained")
    ax.axvline(0, color="#c3cbce", lw=.9)
    for metric, offset, color, marker in [("first", -.14, "#166459", "o"), ("total", .14, "#b14324", "s")]:
        for i, name in enumerate(names):
            v = effects[name]
            y = i+offset
            if metric+"_ci" in v:
                ax.hlines(y, *v[metric+"_ci"], color=color, lw=1.8)
            ax.plot(v[metric], y, color=color, marker=marker, ms=6, label=metric.title() if not i else None)
    ax.set_yticks(range(len(names)),names)
    ax.set_ylim(len(names)-.45,-.55)
    ax.set_xlabel("Variance fraction" + ("   ·   95% paired bootstrap intervals" if "resamples" in data["sobol"] else ""))
    ax.set_title(data["outcome"],loc="left",pad=34)
    ax.legend(ncols=2,frameon=False,loc="lower left",bbox_to_anchor=(0,1),borderaxespad=0)
    ax.spines[['right','top','left']].set_visible(False)
    fig.savefig(path)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", type=Path, help="trusted .py file defining model, bounds, point, outcome and independent")
    p.add_argument("output", type=Path, help="new output directory")
    p.add_argument("--n",type=int,default=2048)
    p.add_argument("--seed",type=int,default=11)
    p.add_argument("--resamples",type=int,default=300)
    p.add_argument("--plot",action="store_true",help="also write SVG (matplotlib)")
    args = p.parse_args()
    if args.output.exists():
        p.error("choose a fresh output directory")
    spec = runpy.run_path(str(args.model))
    model, bounds, point = (spec[k] for k in ("model","bounds","point"))
    runs = []
    sob = sa.sobol(model,bounds,independent=spec["independent"],n=args.n,seed=args.seed,
                   resamples=args.resamples,save=runs)
    data = dict(outcome=spec["outcome"], point=point, sobol=sob,
                local=sa.local(model,bounds,point), morris=sa.morris(model,bounds,seed=args.seed+2))
    data['scans'] = [sa.scan(model,bounds,point,**s) for s in spec.get("scans",[])]
    dest = args.output
    dest.mkdir(parents=True)
    (dest/"analysis.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    with (dest/"runs.jsonl").open("w") as f:
        for r in runs:
            print(json.dumps(r,allow_nan=False),file=f)
    with (dest/"effects.csv").open("w",newline="") as f:
        w = csv.writer(f)
        w.writerow(["input","first","first_lo","first_hi","total","total_lo","total_hi",
                    "derivative","refined","low_change","high_change","mu_star","sigma"])
        for k,v in sorted(sob["effects"].items(), key=lambda item: item[1]["total"],reverse=True):
            loc, mor = data["local"]["effects"][k], data["morris"]["effects"][k]
            w.writerow([k,v["first"],*v.get("first_ci",["",""]),v["total"],*v.get("total_ci",["",""]),
                        loc["derivative"],loc["refined"],loc["low_change"],loc["high_change"],
                        mor["mu_star"],mor["sigma"]])
    if args.plot:
        plot(data,dest/"indices.svg")
    print(data["outcome"],"at the nominal point",data["local"]["base"])
    for scan in data["scans"]:
        print(scan["name"],"nominal margin",scan["nominal"]["margin"],
              "brackets",[(a["x"],b["x"]) for a,b in scan["brackets"]])
    print("Model calls",sum(r['evaluations'] for r in [sob,data["local"],data["morris"],*data["scans"]]))
    print("Results in",dest)


if __name__ == "__main__":
    main()
