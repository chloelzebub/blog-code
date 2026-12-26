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
        ("low", "medium"): "LOW",
        ("low", "high"): "MEDIUM",
        ("medium", "low"): "LOW",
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
    def solve(h):
        ag, ap, elim = dose, 0.0, 0.0
        amounts = [ap]
        min_state = min(ag, ap)
        mass_err = closed_err = 0.0
        for i in range(1, int(round(12.0 / h)) + 1):
            mg = ag - h * ka * ag / 2
            mp = ap + h * (ka * ag * leak - ke * ap) / 2
            ag -= h * ka * mg
            ap += h * (ka * mg * leak - ke * mp)
            elim += h * ke * mp
            amounts.append(ap)
            min_state = min(min_state, ag, ap)
            exact = dose * ka / (ke - ka) * (math.exp(-ka*i*h) - math.exp(-ke*i*h))
            mass_err = max(mass_err, abs(ag + ap + elim - dose))
            closed_err = max(closed_err, abs(ap - exact))
        return amounts, mass_err, closed_err, min_state

    coarse, mass_err, closed_err, min_state = solve(dt)
    fine, *_ = solve(dt/2)
    step_error = max(abs(value - fine[2*i]) for i, value in enumerate(coarse))

    # Baseline check: steady-state biomarker with k_in = k_out * R0 unless broken
    r0, k_out = 20.0, 0.20
    k_in = 3.0 if bug == "placebo_drift" else r0 * k_out
    r_val = r0
    for _ in range(600):
        r_val += 0.02 * (k_in - k_out * r_val)
    drift = abs(r_val - r0)

    if bug == "negative_state":
        min_state = -0.35

    k_ren = 0.212 if bug == "negative_flow" else 0.190

    return {
        "mass_balance": "PASS" if mass_err < 1e-6 else "STOP",
        "closed_form": "PASS" if closed_err < 1e-2 else "STOP",
        "step_size": "PASS" if step_error < 1e-3 else "STOP",
        "placebo_flat": "PASS" if drift < 1e-8 else "STOP",
        "feasibility": "PASS" if k_out - k_ren >= 0 else "STOP",
        "positivity": "PASS" if min_state >= -1e-9 else "STOP",
    }


def main() -> None:
    print("=== Risk matrix checks ===")
    cases = [
        ("low", "low", "LOW"),
        ("low", "medium", "LOW"),
        ("medium", "low", "LOW"),
        ("low", "high", "MEDIUM"),
        ("high", "medium", "HIGH"),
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
        "negative_flow": {"must_stop": ["feasibility"]},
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
