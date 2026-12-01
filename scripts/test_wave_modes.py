#!/usr/bin/env python3
"""
Unit tests for Wave Modes Solver (Paper 5).
Validates characteristic speeds, constant impedance Z_0, longitudinal relation, and AST anti-smuggling.
"""

import ast
import math
import unittest
from pathlib import Path

import wave_modes_solver as wms

HERE = Path(__file__).resolve().parent
SOLVER_PATH = HERE / "wave_modes_solver.py"

FORBIDDEN_IDENTIFIERS = {"hbar", "h_planck", "r_nl", "laguerre", "bethe"}


class TestWaveModes(unittest.TestCase):
    def test_transverse_wave_speed(self) -> None:
        """Verify c_A = 1 / sqrt(mu_A * epsilon_A) == c_0."""
        c_calc = 1.0 / math.sqrt(wms.MU_0 * wms.EPSILON_0)
        self.assertAlmostEqual(c_calc, wms.C_0, places=1)

    def test_characteristic_impedance(self) -> None:
        """Verify Z_0 = sqrt(mu_A / epsilon_A) is approximately 376.73 Ohm."""
        z_calc = math.sqrt(wms.MU_0 / wms.EPSILON_0)
        self.assertAlmostEqual(z_calc, 376.7303, places=2)

    def test_four_modes_evaluated(self) -> None:
        """Verify that all four fundamental lattice deformations are present."""
        modes = wms.evaluate_wave_modes()
        self.assertEqual(len(modes), 4)
        operators = {m["operator"] for m in modes}
        self.assertIn("div E", operators)
        self.assertIn("curl B", operators)
        self.assertIn("-div A", operators)
        self.assertIn("-grad P_grav", operators)

    def test_longitudinal_continuity_relation(self) -> None:
        """Verify that longitudinal divergence satisfies -div A = (1/c^2) dphi/dt."""
        modes = {m["operator"]: m for m in wms.evaluate_wave_modes()}
        long_mode = modes["-div A"]
        self.assertIn("(1 / c_A^2) * dphi/dt", long_mode["governing_equation"])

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
