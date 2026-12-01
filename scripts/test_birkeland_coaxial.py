#!/usr/bin/env python3
"""
Unit tests for Birkeland Coaxial Current & Taylor-State Solver (Paper 5).
Validates Bessel zero crossings, pitch angle reversal, multi-scale hierarchy, and AST anti-smuggling.
"""

import ast
import math
import unittest
from pathlib import Path

import birkeland_coaxial_solver as bcs

HERE = Path(__file__).resolve().parent
SOLVER_PATH = HERE / "birkeland_coaxial_solver.py"

FORBIDDEN_IDENTIFIERS = {"hbar", "h_planck", "r_nl", "laguerre", "bethe"}


class TestBirkelandCoaxial(unittest.TestCase):
    def test_bessel_j0_first_zero(self) -> None:
        """Verify J0(2.4048255577) is within 1e-6 of zero."""
        val = bcs.j0_native(bcs.BESSEL_J0_ZERO_1)
        self.assertAlmostEqual(val, 0.0, places=6)

    def test_bessel_j1_first_zero(self) -> None:
        """Verify J1(3.8317059702) is within 1e-6 of zero."""
        val = bcs.j1_native(bcs.BESSEL_J1_ZERO_1)
        self.assertAlmostEqual(val, 0.0, places=6)

    def test_counter_flowing_reversal(self) -> None:
        """Verify that past r_1, J0 changes sign to negative, creating reverse return flow."""
        core_val = bcs.j0_native(1.0)
        sleeve_val = bcs.j0_native(3.0)
        self.assertGreater(core_val, 0.0)
        self.assertLess(sleeve_val, 0.0)

    def test_coaxial_hierarchy_orders_of_magnitude(self) -> None:
        """Verify multi-scale hierarchy spans at least 20 orders of magnitude in radius."""
        rows = bcs.evaluate_coaxial_hierarchy()
        r_min = min(r["R_core_m"] for r in rows)
        r_max = max(r["R_core_m"] for r in rows)
        ratio = r_max / r_min
        self.assertGreater(ratio, 1.0e20)

    def test_transit_frequency_scaling(self) -> None:
        """Verify f_char = c_A / R_core scale-variance."""
        rows = bcs.evaluate_coaxial_hierarchy()
        for r in rows:
            expected_f = bcs.C_0 / r["R_core_m"]
            self.assertAlmostEqual(r["characteristic_f_Hz"], expected_f, delta=expected_f * 1e-6)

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
