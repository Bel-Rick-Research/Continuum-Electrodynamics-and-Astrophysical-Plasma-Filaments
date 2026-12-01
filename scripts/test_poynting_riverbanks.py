#!/usr/bin/env python3
"""
Unit tests for Poynting Riverbanks & Electron Drift Solver (Paper 5).
Validates 100% external power delivery, glacial electron drift, tiny surface tilt, and AST anti-smuggling.
"""

import ast
import math
import unittest
from pathlib import Path

import poynting_riverbanks_solver as prs

HERE = Path(__file__).resolve().parent
SOLVER_PATH = HERE / "poynting_riverbanks_solver.py"

FORBIDDEN_IDENTIFIERS = {"hbar", "h_planck", "r_nl", "laguerre", "bethe"}


class TestPoyntingRiverbanks(unittest.TestCase):
    def test_poynting_power_equals_vi(self) -> None:
        """Verify integrated external Poynting flux equals V * I exactly."""
        res = prs.evaluate_poynting_vs_drift(current_A=10.0, voltage_V=230.0)
        self.assertAlmostEqual(res["P_total_W"], 2300.0, places=4)

    def test_electron_drift_speed_order_of_magnitude(self) -> None:
        """Verify conduction electron drift velocity is sub-millimeter/sec."""
        res = prs.evaluate_poynting_vs_drift(current_A=10.0, voltage_V=230.0, wire_radius_m=1.0e-3)
        # 10 A in 1 mm radius copper wire gives ~0.23 mm/s
        self.assertLess(res["v_drift_mm_s"], 1.0)
        self.assertGreater(res["v_drift_mm_s"], 0.05)

    def test_speed_ratio_exceeds_trillion(self) -> None:
        """Verify ratio of external wave speed to electron drift velocity exceeds 10^11."""
        res = prs.evaluate_poynting_vs_drift(current_A=10.0, voltage_V=230.0)
        self.assertGreater(res["speed_ratio_c_over_vd"], 1.0e11)

    def test_surface_tilt_angle_is_tiny(self) -> None:
        """Verify electric field vector surface tilt angle theta_tilt << 10^-5 rad."""
        res = prs.evaluate_poynting_vs_drift(current_A=10.0, voltage_V=230.0)
        self.assertLess(res["surface_tilt_rad"], 1.0e-5)

    def test_anti_smuggling_ast(self) -> None:
        """Ensure solver contains no smuggled quantum mechanics or forbidden constants."""
        with open(SOLVER_PATH, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                self.assertNotIn(
                    node.id.lower(),
                    FORBIDDEN_IDENTIFIERS,
                    f"Smuggled identifier '{node.id}' in {SOLVER_PATH.name}",
                )


if __name__ == "__main__":
    unittest.main()
