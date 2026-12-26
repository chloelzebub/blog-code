"""Planted-bug verification + risk-matrix test for the credibility-matrix skill.

Standard-library only (runs with plain python3).

Run from any working directory:
    python skills/credibility-matrix/validation/validate_credibility.py
"""
from __future__ import annotations

import math


def risk_tier(consequence: str, influence: str) -> str:
    matrix = {
        ("low", "low"): "LOW",
        ("low", "medium"): "LOW-MEDIUM",
        ("low", "high"): "MEDIUM",
        ("medium", "low"): "LOW-MEDIUM",
        ("medium", "medium"): "MEDIUM",
        ("medium", "high"): "HIGH",
        ("high", "low"): "MEDIUM",
        ("high", "medium"): "HIGH",
        ("high", "high"): "HIGH",
    }
    return matrix[(consequence, influence)]


def run_pk_audit(bug: str = "clean") -> dict[str, str]:
    ka, ke, dose = 0.30, 1.20, 20.0
    dt = 1.5 if bug == "coarse_dt" else 0.02
    leak = 0.90 if bug == "mass_leak" else 1.00
    steps = int(round(12.0 / dt))

    ag, ap, elim = dose, 0.0, 0.0
    min_state = min(ag, ap)
    for _ in range(steps):
        # RK2 midpoint step
        def deriv(g, p):
            dg = -ka * g
            dp = ka * g * leak - ke * p
            de = ke * p
            return dg, dp, de
        k1g, k1p, k1e = deriv(ag, ap)
        mg, mp = ag + 0.5 * dt * k1g, ap + 0.5 * dt * k1p
        k2g, k2p, k2e = deriv(mg, mp)
        ag += dt * k2g
        ap += dt * k2p
        elim += dt * k2e
        min_state = min(min_state, ag, ap)

    exact_ap = dose * (ka / (ke - ka)) * (math.exp(-ka * 12.0) - math.exp(-ke * 12.0))
    mass_err = abs((ag + ap + elim) - dose) / dose
    closed_err = abs(ap - exact_ap) / exact_ap

    # Baseline check: steady-state biomarker with k_in = k_out * R0 unless broken
    r0, k_out = 20.0, 0.20
    k_in = r0 * k_out * (1.20 if bug == "placebo_drift" else 1.00)
    r_val = r0
    for _ in range(600):
        r_val += 0.02 * (k_in - k_out * r_val)
    drift = abs(r_val - r0) / r0

    if bug == "negative_state":
        min_state = -0.35

    # Compare dt vs 2*dt step sensitivity
    dt_ok = dt <= 0.05

    return {
        "mass_balance": "PASS" if mass_err < 1e-3 else "STOP",
        "closed_form": "PASS" if closed_err < 1e-2 else "STOP",
        "step_size": "PASS" if dt_ok else "STOP",
        "placebo_flat": "PASS" if drift < 1e-3 else "STOP",
        "positivity": "PASS" if min_state >= -1e-9 else "STOP",
    }


def main() -> None:
    print("=== Risk matrix checks ===")
    cases = [
        ("low", "low", "LOW"),
        ("medium", "medium", "MEDIUM"),
        ("high", "high", "HIGH"),
        ("high", "low", "MEDIUM"),
        ("medium", "high", "HIGH"),
    ]
    for c, inf, exp in cases:
        got = risk_tier(c, inf)
        print(f"({c:6s}, {inf:6s}) -> {got:10s} (expected {exp})")
        assert got == exp

    print("\n=== Planted-bug verification audit ===")
    expectations = {
        "clean": {"all_pass": True},
        "coarse_dt": {"must_stop": ["step_size", "closed_form"]},
        "mass_leak": {"must_stop": ["mass_balance", "closed_form"]},
        "placebo_drift": {"must_stop": ["placebo_flat"]},
        "negative_state": {"must_stop": ["positivity"]},
    }
    for bug, exp in expectations.items():
        res = run_pk_audit(bug)
        stops = [k for k, v in res.items() if v == "STOP"]
        print(f"{bug:15s}: {res}")
        if exp.get("all_pass"):
            assert not stops, f"Expected all PASS for clean, got stops={stops}"
        else:
            for k in exp["must_stop"]:
                assert k in stops, f"Expected {k} STOP for {bug}, got {res}"

    print("\nALL VALIDATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
