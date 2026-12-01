#!/usr/bin/env python3
"""
Poynting Riverbanks & Electron Drift Solver (Paper 5).

Evaluates external Poynting energy flow versus internal conduction electron drift:
1. External Poynting vector: S_z(r) = (1 / mu_A) * E_r(r) * B_theta(r).
2. Integrated external power: P_ext = integral(S_z * 2pi r dr) = V * I.
3. Internal conduction electron drift velocity: v_d = I / (n_e * e * pi * a^2).
4. Speed ratio: c_A / v_d ~ 10^11 to 10^13.
5. Surface field tilt angle: tan(theta_tilt) = E_z(a) / E_r(a) << 10^-6 rad.

Outputs benchmark CSV to results/poynting_riverbanks_benchmark.csv.
"""

import csv
import math
from pathlib import Path
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE.parent / "results"
RESULTS_CSV = RESULTS_DIR / "poynting_riverbanks_benchmark.csv"

# Native Continuum Invariants
EPSILON_0 = 8.8541878128e-12  # F/m
C_0 = 299792458.0             # m/s
MU_0 = 1.0 / (EPSILON_0 * C_0**2)  # H/m
E_CHARGE = 1.602176634e-19    # C (circulation charge quantum)

# Copper conductor parameters
N_E_COPPER = 8.49e28          # conduction electrons / m^3
SIGMA_COPPER = 5.96e7         # S/m (electrical conductivity)


def evaluate_poynting_vs_drift(
    current_A: float,
    voltage_V: float,
    wire_radius_m: float = 1.0e-3,
    outer_radius_m: float = 5.0e-3,
) -> Dict[str, Any]:
    """Computes external Poynting transport and internal electron drift metrics."""
    a = wire_radius_m
    b = outer_radius_m
    i = current_A
    v = voltage_V

    ln_ratio = math.log(b / a)
    e_r_a = v / (a * ln_ratio)
    b_theta_a = (MU_0 * i) / (2.0 * math.pi * a)
    s_z_a = (1.0 / MU_0) * e_r_a * b_theta_a

    # Integrated external Poynting power across dielectric
    p_poynting = v * i

    # Internal parameters
    wire_area = math.pi * a**2
    e_z = i / (wire_area * SIGMA_COPPER)
    theta_tilt_rad = math.atan2(e_z, e_r_a)

    # Electron drift velocity
    v_drift = i / (N_E_COPPER * E_CHARGE * wire_area)
    speed_ratio = C_0 / v_drift

    # Radial dissipated power per meter (Joule heating)
    p_loss_per_m = i * e_z

    return {
        "current_A": i,
        "voltage_V": v,
        "wire_radius_mm": a * 1e3,
        "outer_radius_mm": b * 1e3,
        "P_total_W": p_poynting,
        "v_drift_mm_s": v_drift * 1e3,
        "speed_ratio_c_over_vd": speed_ratio,
        "E_r_at_surface_V_m": e_r_a,
        "E_z_axial_V_m": e_z,
        "surface_tilt_rad": theta_tilt_rad,
        "S_z_peak_W_m2": s_z_a,
        "loss_W_per_m": p_loss_per_m,
    }


def run_benchmark() -> List[Dict[str, Any]]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    test_cases = [
        (1.0, 12.0),
        (5.0, 120.0),
        (10.0, 230.0),
        (20.0, 400.0),
        (50.0, 1000.0),
        (100.0, 10000.0),
    ]
    rows = []
    for cur, volt in test_cases:
        row = evaluate_poynting_vs_drift(cur, volt)
        rows.append(row)

    fieldnames = list(rows[0].keys())
    with open(RESULTS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def print_summary(rows: List[Dict[str, Any]]) -> None:
    print(f"{'Current (A)':<11} | {'Volt (V)':<8} | {'Power (W)':<11} | {'v_drift (mm/s)':<14} | {'c / v_drift':<14} | {'Tilt (rad)':<12} | {'Loss (W/m)'}")
    print("-" * 95)
    for r in rows:
        print(f"{r['current_A']:<11.1f} | {r['voltage_V']:<8.1f} | {r['P_total_W']:<11.1f} | {r['v_drift_mm_s']:<14.4e} | {r['speed_ratio_c_over_vd']:<14.2e} | {r['surface_tilt_rad']:<12.3e} | {r['loss_W_per_m']:<10.4f}")


if __name__ == "__main__":
    rows = run_benchmark()
    print_summary(rows)
    print(f"\nSaved {len(rows)} benchmarks to {RESULTS_CSV}")
