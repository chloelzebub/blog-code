# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=1.26", "scipy>=1.11", "matplotlib>=3.8", "pillow>=10"]
# ///
"""part B (sketch lane): pulse dosing. the spheroid sits in drug (bath = 1) for a time Tp, then
the drug is washed out (bath = 0). same shell models as part A (oxygen left out: its use term
does not switch off with the bath).

because the model is linear and starts empty, a pulse is a step on at 0 minus a step on at Tp:
    x_pulse(t) = s(t) - s(t - Tp) H(t - Tp),   s(t) = x_ss + V exp(lam t) a,   a = V^-1 (0 - x_ss)
so the modes from part A give every pulse in closed form.

run: uv run pulses.py     writes results/partB_pulses.csv, results/partB_retention.csv,
                          figures/fig5_pulses_draft.*
"""
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp, trapezoid

HERE = Path(__file__).resolve().parent
POST = HERE.parents[1]
sys.path.insert(0, str(POST / "code" / "partA"))
import molecules as mol                                    # noqa: E402

R = 200 * mol.UM
H = 3600.0
NAMES = ["doxorubicin, free", "doxorubicin", "IgG", "paclitaxel"]


class Pulse:
    """modal step response for one molecule, read out at the center."""

    def __init__(self, name, N=100, K=None):
        self.p, A, b, r, x0 = mol.setup(name, R, N)
        self.A, self.b = A, b
        lam, V, a, x_ss = mol.modal_parts(A, b, np.zeros(len(b)))
        K = len(lam) if K is None else K
        self.lam, self.V, self.a, self.x_ss = lam[:K], V[:, :K], a[:K], x_ss
        self.w = mol.center_readout(self.p, N, len(b))
        self.c_ss = self.w @ x_ss                          # center level under continuous exposure

    def step(self, t):
        t = np.asarray(t, float)
        y = self.w @ self.x_ss + (self.w @ self.V * self.a) @ np.exp(np.outer(self.lam, np.maximum(t, 0)))
        return np.where(t >= 0, y, 0.0)

    def pulse(self, t, Tp):
        """center value during and after a pulse of length Tp, as a fraction of c_ss."""
        t = np.asarray(t, float)
        y = self.step(t) - np.where(t >= Tp, self.step(t - Tp), 0.0)
        return y / self.c_ss


def direct(name, t_eval, Tp, N=100):
    """the same pulse solved directly with the bath switched off at Tp (check only)."""
    p, A, b, r, x0 = mol.setup(name, R, N)
    w = mol.center_readout(p, N, len(b))
    f_on = lambda t, x: A @ x + b
    f_off = lambda t, x: A @ x
    s1 = solve_ivp(f_on, (0, Tp), np.zeros(len(b)), method="BDF", jac=A, rtol=1e-9, atol=1e-12, dense_output=True)
    s2 = solve_ivp(f_off, (Tp, t_eval[-1]), s1.y[:, -1], method="BDF", jac=A, rtol=1e-9, atol=1e-12, dense_output=True)
    x = np.column_stack([s1.sol(t) if t <= Tp else s2.sol(t) for t in t_eval])
    return (w @ x) / (w @ np.linalg.solve(A, -b))


def pulse_metrics(P, Tp):
    """peak, time of peak, exposure (AUC) relative to Tp * c_ss, and time after washout for
    the center to fall below half its peak."""
    t_end = Tp + 40 / abs(P.lam[0])
    t = np.unique(np.r_[np.geomspace(1, t_end, 6000), np.linspace(0, t_end, 6000), Tp])
    y = P.pulse(t, Tp)
    i = np.argmax(y)
    auc = trapezoid(y, t) / Tp
    after = (t > t[i]) & (y < 0.5 * y[i])
    t_half = t[np.argmax(after)] - t[i] if np.any(after) else np.nan
    return dict(peak=float(y[i]), t_peak_h=float(t[i] / H), lag_after_washout_h=float(max(t[i] - Tp, 0) / H),
                auc_ratio=float(auc), fall_to_half_h=float(t_half / H))


def write_csv(path, rows):
    import csv
    keys = list(rows[0])
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for r in rows:
            w.writerow([f"{r[k]:.6g}" if isinstance(r[k], float) else r[k] for k in keys])


def checks():
    print("check 1: closed-form pulse vs direct solve (center, fraction of c_ss)")
    for name in ("paclitaxel", "doxorubicin"):
        P = Pulse(name)
        t = np.linspace(0, 30 * H, 61)[1:]
        err = np.abs(P.pulse(t, 6 * H) - direct(name, t, 6 * H)).max()
        print(f"  {name:12s} 6 h pulse: max difference {err:.1e}")
    print("check 2: exposure at the center equals Tp x continuous level, for any Tp")
    for name in NAMES:
        P = Pulse(name)
        print(f"  {name:18s}", " ".join(f"{pulse_metrics(P, Tp * H)['auc_ratio']:.4f}" for Tp in (0.25, 1, 6, 24)))


def figure(rows, P_pac):
    import matplotlib
    matplotlib.use("Agg")
    import figstyle
    figstyle.use()
    fig, (a, b, c) = figstyle.figure("double", height=2.6, rows=1, cols=3)
    colors = {"doxorubicin, free": "#D55E00", "doxorubicin": "#D55E00", "IgG": "#009E73", "paclitaxel": "#CC79A7"}

    # A: paclitaxel center for three pulse lengths, against the bath
    t = np.linspace(0, 72 * H, 1500)
    shades = {1: "#E7B9D6", 6: "#D88CBB", 24: "#CC79A7"}
    for Tp in (1, 6, 24):
        y = P_pac.pulse(t, Tp * H)
        a.plot(t / H, y, color=shades[Tp], linewidth=1.2)
        i = np.argmax(y)
        a.annotate(f"{Tp} h pulse", (t[i] / H, y[i]), xytext=(6, 6), textcoords="offset points", fontsize=7,
                   color="#555555" if Tp == 1 else shades[Tp])
    a.set_xlabel("Time (h)")
    a.set_ylabel("Paclitaxel at center\n(fraction of continuous level)")
    a.set_ylim(0, 1.02); a.set_xticks([0, 24, 48, 72])

    # B: peak at the center vs pulse length
    for name in NAMES:
        sub = [r for r in rows if r["molecule"] == name]
        ls = (0, (4, 2)) if name == "doxorubicin, free" else "-"
        b.plot([r["Tp_h"] for r in sub], [r["peak"] for r in sub], color=colors[name], linewidth=1.2, linestyle=ls)
    lab = {"doxorubicin, free": (0.15, "dox free", (0, -9), "left"), "doxorubicin": (1, "dox total", (6, 0), "left"),
           "IgG": (30, "IgG", (4, -6), "left"), "paclitaxel": (8, "paclitaxel", (-4, 5), "right")}
    for name, (x, text, off, ha) in lab.items():
        sub = [r for r in rows if r["molecule"] == name]
        yv = np.interp(np.log(x), np.log([r["Tp_h"] for r in sub]), [r["peak"] for r in sub])
        b.annotate(text, (x, yv), xytext=off, textcoords="offset points", fontsize=7, color=colors[name], ha=ha,
                   va="center")
    b.set_xscale("log"); b.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    b.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    b.set_xlabel("Pulse length (h)")
    b.set_ylabel("Peak at center\n(fraction of continuous level)")
    b.set_ylim(0, 1.02)

    # C: truncation error at the center, paclitaxel, 6 h pulse, M = 3 modes
    t = np.linspace(1, 24 * H, 3000)
    full = P_pac.pulse(t, 6 * H)
    for M, col in [(3, "#000000"), (10, "#888888")]:
        Pm = Pulse("paclitaxel", K=M)
        c.semilogy(t / H, np.abs(Pm.pulse(t, 6 * H) - full) + 1e-12, color=col, linewidth=1)
        xl = 13 if M == 3 else 7.6
        yl = np.abs(Pm.pulse(np.array([xl * H]), 6 * H) - P_pac.pulse(np.array([xl * H]), 6 * H))[0]
        c.annotate(f"{M} modes", (xl, max(yl, 1e-8)), xytext=(4, 6) if M == 3 else (4, 4), textcoords="offset points",
                   fontsize=7, color=col)
    figstyle.reference_line(c, x=6)
    c.annotate("washout", (6, 1e-6), xytext=(-3, 0), textcoords="offset points", fontsize=7, color="#888888", ha="right")
    c.set_ylim(1e-8, 1); c.set_xticks([0, 6, 12, 18, 24])
    c.set_xlabel("Time (h)")
    c.set_ylabel("Error at center, 6 h pulse")
    figstyle.label_panels([a, b, c])
    figstyle.save(fig, "fig5_pulses_draft", outdir=POST / "figures")


def main():
    checks()
    rows = []
    Tps = np.geomspace(0.1, 100, 31)
    for name in NAMES:
        P = Pulse(name)
        for Tp in Tps:
            rows.append(dict(molecule=name, Tp_h=float(Tp), **pulse_metrics(P, Tp * H)))
    out = POST / "results"
    write_csv(out / "partB_pulses.csv", rows)
    print(f"\n{'molecule':18s} {'pulse':>6s} {'peak':>6s} {'peak at':>8s} {'lag after':>10s} {'fall to half':>13s}")
    for name in NAMES:
        P = Pulse(name)
        for Tp in (1, 6, 24):
            m = pulse_metrics(P, Tp * H)
            print(f"{name:18s} {Tp:5d}h {m['peak']:6.2f} {m['t_peak_h']:7.1f}h {m['lag_after_washout_h']:9.1f}h {m['fall_to_half_h']:12.1f}h")
    figure(rows, Pulse("paclitaxel"))


if __name__ == "__main__":
    main()
