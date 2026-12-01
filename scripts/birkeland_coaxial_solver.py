#!/usr/bin/env python3
"""
Birkeland Coaxial Current & Taylor-State Solver (Paper 5).

Solves the cylindrical force-free Lundquist/Taylor state:
    curl B = alpha * B
    B_z(r) = B_0 * J_0(alpha * r)
    B_theta(r) = B_0 * J_1(alpha * r)

Evaluates:
1. Exact Bessel zero-crossings (r_1 = 2.4048/alpha, r_2 = 3.8317/alpha, r_3 = 5.5201/alpha).
2. Counter-flowing concentric sleeves (J_0 inverts sign past r_1).
3. Helical pitch angle rotation: theta_pitch(r) = atan(B_theta / B_z).
4. Scale-invariant fractal hierarchy across 21 orders of magnitude (Lab arc to Galactic jet).

Outputs benchmark CSV to results/birkeland_coaxial_benchmark.csv.
"""

import csv
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE.parent / "results"
RESULTS_CSV = RESULTS_DIR / "birkeland_coaxial_benchmark.csv"

# Native Continuum Invariants
C_0 = 299792458.0
EPSILON_0 = 8.8541878128e-12
MU_0 = 1.0 / (EPSILON_0 * C_0**2)

# Dimensionless Bessel constants
BESSEL_J0_ZERO_1 = 2.4048255577  # First zero of J0 (core boundary)
BESSEL_J1_MAX_X = 1.8411837813   # Peak of J1 (max azimuthal shear)
BESSEL_J1_MAX_VAL = 0.5818652294
BESSEL_J1_ZERO_1 = 3.8317059702  # First zero of J1
BESSEL_J0_ZERO_2 = 5.5200781103  # Second zero of J0 (outer return sleeve boundary)


def j0_native(x: float, terms: int = 50) -> float:
    """Exact Taylor series expansion of Bessel function J0(x)."""
    val = 0.0
    half_x = x / 2.0
    term = 1.0
    for m in range(terms):
        if m > 0:
            term *= -1.0 * (half_x**2) / (m * m)
        val += term
        if abs(term) < 1e-16:
            break
    return val


def j1_native(x: float, terms: int = 50) -> float:
    """Exact Taylor series expansion of Bessel function J1(x)."""
    val = 0.0
    half_x = x / 2.0
    term = half_x
    for m in range(terms):
        if m > 0:
            term *= -1.0 * (half_x**2) / (m * (m + 1))
        val += term
        if abs(term) < 1e-16:
            break
    return val


def evaluate_coaxial_hierarchy() -> List[Dict[str, Any]]:
    """Evaluates coaxial Birkeland current parameters across physical scales."""
    scales = [
        {"system": "Laboratory Z-Pinch", "R_core_m": 1.0e-3, "current_A": 1.0e5},
        {"system": "Lightning Stepped Leader", "R_core_m": 1.0e-2, "current_A": 3.0e4},
        {"system": "Terrestrial Aurora Curtain", "R_core_m": 1.0e5, "current_A": 1.0e6},
        {"system": "Solar Coronal Loop", "R_core_m": 1.0e7, "current_A": 1.0e12},
        {"system": "Interstellar Molecular Filament", "R_core_m": 1.0e16, "current_A": 1.0e18},
        {"system": "Galactic Core Jet", "R_core_m": 1.0e19, "current_A": 1.0e20},
    ]

    rows = []
    for s in scales:
        r_core = s["R_core_m"]
        i_tot = s["current_A"]

        # alpha is fixed by core radius matching first zero of J0
        alpha = BESSEL_J0_ZERO_1 / r_core
        r_peak = BESSEL_J1_MAX_X / alpha
        r_sleeve = BESSEL_J0_ZERO_2 / alpha

        # In a Bessel column, enclosed axial current within r_core:
        # I(r) = (2 * pi * r / mu_A) * B_theta(r) = (2 * pi * r / mu_A) * B_0 * J1(alpha * r)
        # At r_core, x = 2.4048, J1(x) = 0.519147
        j1_at_core = j1_native(BESSEL_J0_ZERO_1)
        b_0 = (MU_0 * i_tot) / (2.0 * math.pi * r_core * j1_at_core)

        b_theta_peak = b_0 * BESSEL_J1_MAX_VAL
        p_mag_peak = (b_0**2) / (2.0 * MU_0)

        transit_time_s = r_core / C_0
        f_char_hz = C_0 / r_core

        rows.append({
            "system": s["system"],
            "R_core_m": r_core,
            "R_sleeve_m": r_sleeve,
            "current_A": i_tot,
            "alpha_m_inv": alpha,
            "B_0_axial_T": b_0,
            "B_theta_peak_T": b_theta_peak,
            "P_mag_peak_Pa": p_mag_peak,
            "transit_time_s": transit_time_s,
            "characteristic_f_Hz": f_char_hz,
        })
    return rows


def run_benchmark() -> List[Dict[str, Any]]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    rows = evaluate_coaxial_hierarchy()
    fieldnames = list(rows[0].keys())
    with open(RESULTS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def print_summary(rows: List[Dict[str, Any]]) -> None:
    print(f"{'System':<32} | {'R_core (m)':<11} | {'Current (A)':<12} | {'B_0 (T)':<11} | {'Peak P (Pa)':<12} | {'f_char (Hz)'}")
    print("-" * 98)
    for r in rows:
        print(f"{r['system']:<32} | {r['R_core_m']:<11.2e} | {r['current_A']:<12.2e} | {r['B_0_axial_T']:<11.3e} | {r['P_mag_peak_Pa']:<12.3e} | {r['characteristic_f_Hz']:<10.2e}")


if __name__ == "__main__":
    rows = run_benchmark()
    print_summary(rows)
    print(f"\nSaved {len(rows)} benchmarks to {RESULTS_CSV}")
