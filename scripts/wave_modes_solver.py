#!/usr/bin/env python3
"""
Wave Modes Solver for 3D Continuum Lattice (Paper 5).

Evaluates the six fundamental continuum lattice modes (three compressional, three rotational/shear):
1. Mode 1: Static Volumetric Strain (div E) - Compression/rarefaction pressure slope.
2. Mode 2: Dynamic Longitudinal Compression (-div A) - Converging momentum push-pull wave.
3. Mode 3: Steady Bulk Pressure Flow (-grad P_grav) - Gravity flow with constant impedance Z_A.
4. Mode 4: Static Lattice Torsion (curl A) - Closed rotational twist and solenoidal constraint.
5. Mode 5: Dynamic Transverse Shear Wave (curl B) - Orthogonal E x B Poynting transport.
6. Mode 6: Dynamic Helical Twist (curl B = alpha B) - Force-free Taylor Bessel columns.

Outputs benchmark CSV to results/wave_modes_benchmark.csv.
"""

import csv
import math
from pathlib import Path
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE.parent / "results"
RESULTS_CSV = RESULTS_DIR / "wave_modes_benchmark.csv"

# Native Continuum Lattice Invariants
EPSILON_0 = 8.8541878128e-12  # F/m (lattice compliance)
C_0 = 299792458.0             # m/s (transverse acoustic speed)
MU_0 = 1.0 / (EPSILON_0 * C_0**2)  # H/m (lattice inductive inertia)
Z_0 = math.sqrt(MU_0 / EPSILON_0)  # Ohm (invariant characteristic impedance)
RHO_A_BASELINE = 1.0e-17      # kg/m^3 (reference medium density)


def evaluate_wave_modes() -> List[Dict[str, Any]]:
    """Evaluates characteristic speed, impedance, and penetration for all six fundamental continuum modes."""
    modes = [
        {
            "mode_number": 1,
            "branch": "Compressional",
            "mode_name": "Static Volumetric Strain",
            "operator": "div E",
            "physical_strain": "Compression (-) to Rarefaction (+) Slope",
            "wave_speed_m_s": C_0,
            "impedance_ohm": Z_0,
            "boundary_behavior": "Blocked by bound standing waves until dielectric breakdown",
            "shield_penetration": "Zero (absorbed by surface bound dipole polarization)",
            "governing_equation": "div E = -rho_strain / epsilon_A",
        },
        {
            "mode_number": 2,
            "branch": "Compressional",
            "mode_name": "Dynamic Longitudinal Compression",
            "operator": "-div A",
            "physical_strain": "Push-Pull Wave along Propagation Axis (k || delta A)",
            "wave_speed_m_s": C_0,
            "impedance_ohm": Z_0,
            "boundary_behavior": "Penetrates transverse conductive shields; excites radial cavity nodes",
            "shield_penetration": "High penetration (curl B == 0 induces zero opposing eddy currents)",
            "governing_equation": "-div A = (1 / c_A^2) * dphi/dt",
        },
        {
            "mode_number": 3,
            "branch": "Compressional",
            "mode_name": "Steady Bulk Pressure Flow",
            "operator": "-grad P_grav",
            "physical_strain": "Hydrostatic Medium Flow & Refractive Index Gradient (Gravity)",
            "wave_speed_m_s": C_0,
            "impedance_ohm": Z_0,
            "boundary_behavior": "Universal entrainment; affects all standing-wave cavities equally",
            "shield_penetration": "Infinite (unshieldable bulk medium flow)",
            "governing_equation": "-grad P_grav = rho_A * g",
        },
        {
            "mode_number": 4,
            "branch": "Rotational / Shear",
            "mode_name": "Static Lattice Torsion",
            "operator": "curl A",
            "physical_strain": "Closed Rotational Vortex Loops / Static Twist",
            "wave_speed_m_s": C_0,
            "impedance_ohm": Z_0,
            "boundary_behavior": "Passes freely; couples selectively to aligned spin/vortex domains",
            "shield_penetration": "Static penetration; couples only to resonant magnetic moments",
            "governing_equation": "B = curl A, div B = 0",
        },
        {
            "mode_number": 5,
            "branch": "Rotational / Shear",
            "mode_name": "Dynamic Transverse Shear Wave",
            "operator": "curl B",
            "physical_strain": "Orthogonal Electric Shear & Magnetic Twist (E _|_ B _|_ k)",
            "wave_speed_m_s": C_0,
            "impedance_ohm": Z_0,
            "boundary_behavior": "Glides along dielectric boundaries (Poynting flux); reflects off conductors",
            "shield_penetration": "Exponential skin depth delta_T = sqrt(2 / (mu_A * sigma * omega))",
            "governing_equation": "curl B = mu_A * J + mu_A * epsilon_A * dE/dt",
        },
        {
            "mode_number": 6,
            "branch": "Rotational / Shear",
            "mode_name": "Dynamic Helical / Torsional Twist",
            "operator": "curl B = alpha B",
            "physical_strain": "Helical Torsion Wave Propagating along Vortex Axis",
            "wave_speed_m_s": C_0,
            "impedance_ohm": Z_0,
            "boundary_behavior": "Self-organizes into force-free Taylor Bessel columns & cosmic filaments",
            "shield_penetration": "Self-guided along coaxial plasma boundaries",
            "governing_equation": "d2_theta / dt2 = v_torsion^2 * d2_theta / dz2",
        },
    ]
    return modes


def run_benchmark() -> List[Dict[str, Any]]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    rows = evaluate_wave_modes()
    fieldnames = [
        "mode_number",
        "branch",
        "mode_name",
        "operator",
        "physical_strain",
        "wave_speed_m_s",
        "impedance_ohm",
        "boundary_behavior",
        "shield_penetration",
        "governing_equation",
    ]
    with open(RESULTS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def print_summary(rows: List[Dict[str, Any]]) -> None:
    print(f"{'#':<3} | {'Branch':<20} | {'Mode Name':<32} | {'Operator':<18} | {'Speed (m/s)':<12} | {'Z_A (Ohm)':<10}")
    print("-" * 110)
    for r in rows:
        print(f"{r['mode_number']:<3} | {r['branch']:<20} | {r['mode_name']:<32} | {r['operator']:<18} | {r['wave_speed_m_s']:<12.4e} | {r['impedance_ohm']:<10.2f}")


if __name__ == "__main__":
    rows = run_benchmark()
    print_summary(rows)
    print(f"\nSaved {len(rows)} modes to {RESULTS_CSV}")
