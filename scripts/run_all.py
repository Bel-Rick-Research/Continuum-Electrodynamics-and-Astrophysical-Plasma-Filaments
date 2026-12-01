#!/usr/bin/env python3
"""
One-command verification for Wave Modes, Coaxial Birkeland Currents, and Z-Pinch Collapse (Paper 5).

    python3 run_all.py                    verify recorded SHA-256 manifest and run all unit tests
    python3 run_all.py --update-manifest  re-record manifest and run tests (after intended change)
"""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(update_manifest: bool) -> int:
    print("=== Wave Modes, Coaxial Birkeland Currents, and Z-Pinch Collapse: Verification ===")
    import generate_manifest as gm
    import wave_modes_solver as wms
    import poynting_riverbanks_solver as prs
    import birkeland_coaxial_solver as bcs
    import zpinch_collapse_solver as zcs

    print("\n1. Regenerating Benchmarks")
    print("\n[Wave Modes Solver]")
    rows_wms = wms.run_benchmark()
    wms.print_summary(rows_wms)

    print("\n[Poynting Riverbanks Solver]")
    rows_prs = prs.run_benchmark()
    prs.print_summary(rows_prs)

    print("\n[Birkeland Coaxial Solver]")
    rows_bcs = bcs.run_benchmark()
    bcs.print_summary(rows_bcs)

    print("\n[Z-Pinch Collapse Solver]")
    rows_zcs = zcs.run_benchmark()
    zcs.print_summary(rows_zcs)

    print("\n2. Manifest Verification")
    if update_manifest:
        count = gm.generate_manifest()
        print(f"  Re-recorded {count} entries into MANIFEST.sha256")
    else:
        problems = gm.verify_manifest()
        if problems:
            print("  MANIFEST MISMATCH:\n    " + "\n    ".join(problems))
            print("  (run with --update-manifest only if the change was intended)")
            return 1
        print("  OK: All data, scripts and results match recorded SHA-256 hashes")

    print("\n3. Unit Tests")
    suite = unittest.defaultTestLoader.discover(str(HERE), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful():
        print(f"\nRESULT: All checks passed ({result.testsRun} unit tests).")
        return 0
    else:
        print(f"\nRESULT: FAILED ({len(result.failures)} failures, {len(result.errors)} errors).")
        return 1


if __name__ == "__main__":
    sys.exit(main("--update-manifest" in sys.argv))
