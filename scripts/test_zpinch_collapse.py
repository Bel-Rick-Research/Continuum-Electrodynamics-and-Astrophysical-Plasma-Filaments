#!/usr/bin/env python3
"""
Unit tests for Dynamic Z-Pinch Runaway Collapse Solver (Paper 5).
Validates Bennett threshold, inward Poynting surge, runaway compression, and AST anti-smuggling.
"""

import ast
import math
import unittest
from pathlib import Path

import zpinch_collapse_solver as zcs

HERE = Path(__file__).resolve().parent
SOLVER_PATH = HERE / "zpinch_collapse_solver.py"

FORBIDDEN_IDENTIFIERS = {"hbar", "h_planck", "r_nl", "laguerre", "bethe"}


class TestZPinchCollapse(unittest.TestCase):
    def test_overdrive_threshold_triggers_collapse(self) -> None:
        """Verify that when current exceeds I_crit, overdrive ratio > 1 and compression occurs."""
        res = zcs.simulate_zpinch_collapse(r_0=5.0e-3, current_A=1.0e5, e_z_surge_V_m=5.0e5)
        self.assertGreater(res["overdrive_ratio"], 1.0)
        self.assertGreater(res["compression_ratio"], 1.0)
        self.assertLess(res["r_min_mm"], res["r_0_mm"])

    def test_subcritical_current_does_not_collapse(self) -> None:
        """Verify that when current is below I_crit, overdrive ratio < 1."""
        res = zcs.simulate_zpinch_collapse(r_0=5.0e-3, current_A=1.0e3, e_z_surge_V_m=1.0e2)
        self.assertLess(res["overdrive_ratio"], 1.0)

    def test_inward_poynting_surge_is_positive(self) -> None:
        """Verify S_r inward flux magnitude scales with surging E_z."""
        res_low = zcs.simulate_zpinch_collapse(r_0=5.0e-3, current_A=1.0e5, e_z_surge_V_m=1.0e5)
        res_high = zcs.simulate_zpinch_collapse(r_0=5.0e-3, current_A=1.0e5, e_z_surge_V_m=1.0e6)
        self.assertGreater(res_high["S_r_inward_GW_m2"], res_low["S_r_inward_GW_m2"])

    def test_collapse_timescale_microsecond_order(self) -> None:
        """Verify dynamic implosion timescale is on the order of microseconds for lab pinch."""
        res = zcs.simulate_zpinch_collapse(r_0=5.0e-3, current_A=2.5e5, e_z_surge_V_m=2.0e6)
        self.assertGreater(res["tau_implode_us"], 0.01)
        self.assertLess(res["tau_implode_us"], 100.0)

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
