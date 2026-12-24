"""fig 3: what the set predicts. One dot per member of the set (chi2 within CUT of the best) for
each question; color shows the switch that splits the answer, when one does. Diamond: the truth
the data were made from (hidden during fitting).

run: python code/figs/fig3_robust.py    writes figures/fig3_robust.*   (reads results/members.csv)
"""
import numpy as np

from _web import INK, RED, BLUE, GRAY, QUESTIONS, start, members, truth, label, save, figstyle

SPLIT = {"control_day28": ("growth", {"Gompertz": INK, "power law": RED}),
         "single_over_daily_day21": ("effect", {"linear": INK, "Emax": RED})}


def main():
    m, tr = members(), truth()
    fig, axes = start(4.4, cols=1, wobble=False)
    fig.clf()
    axs = fig.subplots(4, 1)
    rng = np.random.default_rng(0)
    for ax, (col, q, xlab, logx) in zip(axs, QUESTIONS):
        v = np.array([r[col] for r in m])
        jit = rng.uniform(-0.3, 0.3, len(v))
        if col in SPLIT:
            key, cols = SPLIT[col]
            for opt, c in cols.items():
                sel = np.array([r[key] == opt for r in m])
                ax.plot(v[sel], jit[sel], "o", ms=3, mfc="white", mec=c, mew=0.8, alpha=0.8)
                x = np.median(v[sel])
                ax.text(x, 0.45, f"{key}: {'saturating' if opt == 'Emax' else opt}", color=c, fontsize=figstyle.label_size(-3), ha="center", va="bottom")
        else:
            ax.plot(v, jit, "o", ms=3, mfc="white", mec=GRAY, mew=0.8, alpha=0.8)
        ax.plot([tr[col]], [0], marker="D", ms=6, mfc=BLUE, mec="white", ls="none", zorder=5)
        if logx:
            ax.set_xscale("log")
        ax.set_ylim(-0.6, 0.9); ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.set_xlabel(xlab, fontsize=figstyle.label_size(-2), labelpad=1)
        ax.text(-0.02, 0.5, q, transform=ax.transAxes, ha="right", va="center", fontsize=figstyle.label_size(0),
                fontweight="bold")
    axs[2].axvline(1, color=GRAY, lw=0.6, ls=(0, (2, 2)))
    save(fig, "fig3_robust")


if __name__ == "__main__":
    main()
