"""fig 5: which edits move the prediction when the drug effect saturates. Change in day-21 tumor
weight for every edit in the post: the reduction ladder (against the full garden), massing a
lipophilic adipose (six against full, adipose Kp 60 to 200), shaping the tumor's arrow and dividing
the tumor (against the six-compartment garden).

run: python code/figs/fig5_edits.py    writes figures/fig5_edits.*
     (reads results/ladder.csv, adipose_sweep.csv, shape_divide.csv)
"""
import csv

from _web import INK, RED, BLUE, GRAY, POST, start, save, read, label, figstyle


def main():
    lad, adi = read("ladder.csv"), read("adipose_sweep.csv")
    with open(POST / "results" / "shape_divide.csv") as f:
        sd = list(csv.DictReader(f))
    conv = [r for r in lad if r["clearance"] == "converted" and r["step"] > 0]
    rows = [
        ("prune and mass, 15 to 4", [100 * r["w21_emax_rel"] for r in conv[:-1]], INK),
        ("liver into blood, 4 to 3", [100 * conv[-1]["w21_emax_rel"]], INK),
        ("mass a lipophilic adipose", [100 * r["w21_emax_rel"] for r in adi if r["kp_adipose"] >= 60], INK),
        ("shape the tumor's arrow", [100 * float(r["w21_emax_rel"]) for r in sd if r["verb"] == "shape"], BLUE),
        ("divide the tumor", [100 * float(r["w21_emax_rel"]) for r in sd if r["verb"] == "divide"], RED),
    ]
    lin = [abs(100 * r["w21_linear_rel"]) for r in conv] + [abs(100 * r["w21_linear_rel"]) for r in adi] + \
          [abs(100 * float(r["w21_linear_rel"])) for r in sd]
    fig, ax = start(2.9, wobble=False)
    fs = figstyle.label_size(-2)
    for i, (name, vals, col) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([min(vals + [0]), max(vals + [0])], [y, y], color=col, lw=1.0, alpha=0.5)
        ax.plot(vals, [y] * len(vals), "o", ms=5.5, mfc="white", mec=col, mew=1.1)
        ax.text(-106, y, name, ha="right", va="center", fontsize=fs, color=col)
    ax.axvline(0, color=GRAY, lw=0.6, ls=(0, (2, 2)))
    ax.axvspan(-max(lin), max(lin), color=GRAY, alpha=0.25, lw=0)
    label(ax, f"gray band: linear effect, every edit within {max(lin):.1f}%", (0, len(rows) - 1), color=GRAY, dx=-10, dy=0, ha="right", size=-3)
    ax.set_xlim(-104, 6); ax.set_ylim(-0.7, len(rows) - 0.4)
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("Change in day-21 tumor weight, saturating effect (%)")
    save(fig, "fig5_edits")
    for name, vals, _ in rows:
        print(name, [round(v, 1) for v in vals])
    print("linear max", max(lin))


if __name__ == "__main__":
    main()
