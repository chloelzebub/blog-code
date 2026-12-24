"""fig 4: the fit cutoff is a choice too. (A) structures in the set against the cutoff;
(B) the range of the two fragile answers (Q1, Q3) against the cutoff.

run: python code/figs/fig4_cutoff.py    writes figures/fig4_cutoff.*   (reads results/members.csv)
"""
import numpy as np

from _web import INK, RED, GRAY, CUT, start, read, save, label, figstyle


def main():
    rows = read("members.csv")
    cuts = np.linspace(0.25, 12, 48)
    n_struct, ranges = [], {"control_day28": [], "single_over_daily_day21": []}
    for c in cuts:
        m = [r for r in rows if r["delta"] <= c]
        n_struct.append(len({(r["growth"], r["effect"], r["transit"], r["resist"]) for r in m}))
        for k in ranges:
            v = [r[k] for r in m]
            ranges[k].append((min(v), max(v)))
    fig, (a, b) = start(2.7, cols=2)
    a.step(cuts, n_struct, where="post", color=INK, lw=1.2)
    figstyle.reference_line(a, x=CUT)
    label(a, "cutoff used", (CUT, 44), color=GRAY, dx=3, size=-2)
    a.set_xlabel("Cutoff, Δχ² from best fit"); a.set_ylabel("Configurations in set")
    a.set_ylim(0, 48); a.set_xlim(0, 12)
    for k, col, lab in (("control_day28", INK, "Q1 untreated day 28"), ("single_over_daily_day21", RED, "Q3 one dose ÷ five")):
        lo, hi = np.array(ranges[k]).T
        b.fill_between(cuts, hi / lo, 1, step="post", color=col, alpha=0.15, lw=0)
        b.step(cuts, hi / lo, where="post", color=col, lw=1.2)
        i = np.searchsorted(cuts, 2.6)
        label(b, lab, (cuts[-1], hi[-1] / lo[-1]), color=col, dx=-3, dy=-9 if col == RED else 9, ha="right", size=-2)
    figstyle.reference_line(b, x=CUT)
    b.set_xlabel("Cutoff, Δχ² from best fit"); b.set_ylabel("Largest ÷ smallest")
    b.set_xlim(0, 12); b.set_ylim(1, 6.6)
    save(fig, "fig4_cutoff", panels=[a, b])


if __name__ == "__main__":
    main()
