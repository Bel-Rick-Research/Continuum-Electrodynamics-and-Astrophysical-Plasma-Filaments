#!/usr/bin/env python3
"""
Dynamic Z-Pinch Runaway Collapse & Poynting Overdrive Solver (Paper 5).

Evaluates the radial force balance, critical current overdrive threshold,
inward radial Poynting flux surge, and dynamic collapse trajectory:
    P_pinch(r) = (mu_A * I^2) / (8 * pi^2 * r^2)
    S_r = (1 / mu_A) * E_z * B_theta(r) = -S_r * r_hat
    M_line * d^2r/dt^2 = - (mu_A * I^2) / (4 * pi * r) + 2 * pi * r * P_restore(r)

Outputs benchmark CSV to results/zpinch_collapse_benchmark.csv.
"""

import csv
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE.parent / "results"
RESULTS_CSV = RESULTS_DIR / "zpinch_collapse_benchmark.csv"

# Native Continuum Invariants
C_0 = 299792458.0
EPSILON_0 = 8.8541878128e-12
MU_0 = 1.0 / (EPSILON_0 * C_0**2)
Z_0 = math.sqrt(MU_0 / EPSILON_0)


def simulate_zpinch_collapse(
    r_0: float,
    current_A: float,
    e_z_surge_V_m: float,
    rho_plasma_kg_m3: float = 1.0e-3,
    p_core_0: float = 1.0e4,
    b_z0: float = 0.1,
    gamma_adia: float = 5.0 / 3.0,
    steps: int = 2000,
) -> Dict[str, Any]:
    """Simulates radial implosion of a Z-pinch current sheath under surging current."""
    m_line = math.pi * r_0**2 * rho_plasma_kg_m3

    # Initial magnetic field and Poynting surge at outer radius
    b_theta_0 = (MU_0 * current_A) / (2.0 * math.pi * r_0)
    p_pinch_0 = (b_theta_0**2) / (2.0 * MU_0)
    p_restore_0 = p_core_0 + (b_z0**2) / (2.0 * MU_0)

    # Critical current required for collapse
    i_crit = math.sqrt((8.0 * math.pi**2 * r_0**2 * p_restore_0) / MU_0)
    overdrive_ratio = (current_A / i_crit)**2

    # Inward Poynting flux at r_0
    s_r_inward = (1.0 / MU_0) * e_z_surge_V_m * b_theta_0

    # Characteristic collapse timescale estimate
    tau_scale = r_0 * math.sqrt(m_line / ((MU_0 * current_A**2) / (4.0 * math.pi)))

    # Numerical integration (Velocity-Verlet)
    dt = (tau_scale * 0.8) / steps
    r = r_0
    v = 0.0
    r_min = r_0
    v_max = 0.0
    time_to_min = 0.0

    def calc_acc(radius: float) -> float:
        # Inward pinch force per unit length: - mu_A * I^2 / (4 * pi * r)
        f_pinch = - (MU_0 * current_A**2) / (4.0 * math.pi * radius)
        # Outward restoring force: 2 * pi * r * [ P_core * (r_0/r)^(2*gamma) + (B_z0^2 / 2*mu_A) * (r_0/r)^4 ]
        ratio = r_0 / radius
        p_restore = p_core_0 * (ratio**(2.0 * gamma_adia)) + ((b_z0**2) / (2.0 * MU_0)) * (ratio**4)
        f_restore = 2.0 * math.pi * radius * p_restore
        return (f_pinch + f_restore) / m_line

    t = 0.0
    acc = calc_acc(r)
    for _ in range(steps * 2):
        v_half = v + 0.5 * acc * dt
        r_new = r + v_half * dt
        if r_new <= 1e-7 or r_new > r_0 * 1.5:
            break
        acc_new = calc_acc(r_new)
        v_new = v_half + 0.5 * acc_new * dt

        t += dt
        r = r_new
        v = v_new

        if abs(v) > v_max:
            v_max = abs(v)

        if r < r_min:
            r_min = r
            time_to_min = t

        # Stop once rebounding significantly
        if v > 0 and r > r_min * 1.1:
            break

    compression_ratio = (r_0 / r_min)**2
    ratio_min = r_0 / r_min
    peak_p_core = p_core_0 * (ratio_min**(2.0 * gamma_adia))
    kinetic_energy_per_m = 0.5 * m_line * v_max**2

    return {
        "r_0_mm": r_0 * 1e3,
        "current_kA": current_A / 1e3,
        "I_crit_kA": i_crit / 1e3,
        "overdrive_ratio": overdrive_ratio,
        "S_r_inward_GW_m2": s_r_inward / 1e9,
        "tau_implode_us": time_to_min * 1e6,
        "v_max_km_s": v_max / 1e3,
        "r_min_mm": r_min * 1e3,
        "compression_ratio": compression_ratio,
        "peak_P_core_MPa": peak_p_core / 1e6,
        "E_kinetic_J_per_m": kinetic_energy_per_m,
    }


def run_benchmark() -> List[Dict[str, Any]]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    test_cases = [
        {"r_0": 5.0e-3, "current": 5.0e4, "e_z": 1.0e5},
        {"r_0": 5.0e-3, "current": 1.0e5, "e_z": 5.0e5},
        {"r_0": 5.0e-3, "current": 2.5e5, "e_z": 2.0e6},
        {"r_0": 5.0e-3, "current": 5.0e5, "e_z": 1.0e7},
        {"r_0": 1.0e-2, "current": 1.0e6, "e_z": 2.0e7},
    ]

    rows = []
    for tc in test_cases:
        row = simulate_zpinch_collapse(
            r_0=tc["r_0"],
            current_A=tc["current"],
            e_z_surge_V_m=tc["e_z"],
        )
        rows.append(row)

    fieldnames = list(rows[0].keys())
    with open(RESULTS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def print_summary(rows: List[Dict[str, Any]]) -> None:
    print(f"{'Current (kA)':<13} | {'I_crit (kA)':<12} | {'Overdrive':<10} | {'S_r (GW/m^2)':<13} | {'v_max (km/s)':<13} | {'r_min (mm)':<11} | {'Comp Ratio'}")
    print("-" * 98)
    for r in rows:
        print(f"{r['current_kA']:<13.1f} | {r['I_crit_kA']:<12.1f} | {r['overdrive_ratio']:<10.2f} | {r['S_r_inward_GW_m2']:<13.3e} | {r['v_max_km_s']:<13.2f} | {r['r_min_mm']:<11.4f} | {r['compression_ratio']:<10.1f}")


if __name__ == "__main__":
    rows = run_benchmark()
    print_summary(rows)
    print(f"\nSaved {len(rows)} benchmarks to {RESULTS_CSV}")
