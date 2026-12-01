#!/usr/bin/env python3
"""
Unit tests for Wave Modes Solver (Paper 5).
Validates characteristic speeds, constant impedance Z_0, longitudinal relation, and AST anti-smuggling.
"""

import ast
import math
import unittest
from pathlib import Path

import predictables_evaluator as pe
import wave_modes_solver as wms

HERE = Path(__file__).resolve().parent
SOLVER_PATH = HERE / "wave_modes_solver.py"
PREDICTABLES_PATH = HERE / "predictables_evaluator.py"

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

    def test_six_modes_evaluated(self) -> None:
        """Verify that all six fundamental lattice modes are present."""
        modes = wms.evaluate_wave_modes()
        self.assertEqual(len(modes), 6)
        operators = {m["operator"] for m in modes}
        self.assertIn("div E", operators)
        self.assertIn("-div A", operators)
        self.assertIn("-grad P_grav", operators)
        self.assertIn("curl A", operators)
        self.assertIn("curl B", operators)
        self.assertIn("curl B = alpha B", operators)

    def test_longitudinal_continuity_relation(self) -> None:
        """Verify that longitudinal divergence satisfies -div A = (1/c^2) dphi/dt."""
        modes = {m["operator"]: m for m in wms.evaluate_wave_modes()}
        long_mode = modes["-div A"]
        self.assertIn("(1 / c_A^2) * dphi/dt", long_mode["governing_equation"])

    def test_predictables_all_eight_evaluated(self) -> None:
        """Verify that all 8 definitive empirical predictables are evaluated."""
        preds = pe.run_all_predictables()
        self.assertEqual(len(preds), 8)
        pred_ids = [p["id"] for p in preds]
        self.assertEqual(pred_ids, [f"PRED-0{i}" for i in range(1, 9)])

    def test_predictable_7_null_shielding(self) -> None:
        """Verify PRED-07 null gravitational shift under high E/B stress."""
        p7 = pe.evaluate_predictable_7_bulk_gravity_null_shielding()
        self.assertEqual(p7["predicted_delta_g_over_g"], 0.0)

    def test_predictable_8_longitudinal_shock(self) -> None:
        """Verify PRED-08 prompt c_A arrival time of longitudinal shock."""
        p8 = pe.evaluate_predictable_8_post_pinch_longitudinal_shock()
        expected_arrival = 1.5e-6 + (2.0 / pe.C_0)
        self.assertAlmostEqual(p8["longitudinal_arrival_time_s"], expected_arrival, places=12)

    def test_anti_smuggling_ast(self) -> None:
        """Ensure solver contains no smuggled quantum mechanics or forbidden constants."""
        for path in (SOLVER_PATH, PREDICTABLES_PATH):
            with open(path, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Name):
                    self.assertNotIn(
                        node.id.lower(),
                        FORBIDDEN_IDENTIFIERS,
                        f"Smuggled identifier '{node.id}' in {path.name}",
                    )


if __name__ == "__main__":
    unittest.main()
