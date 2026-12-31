import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.run_test2_audit import block_inference, build_report, holm_adjust


class TestTest2Audit(unittest.TestCase):
    def test_holm_adjustment_preserves_missing_values(self):
        adjusted = holm_adjust([0.01, 0.04, None, 0.03], family_size=4)
        self.assertAlmostEqual(adjusted[0], 0.04)
        self.assertAlmostEqual(adjusted[1], 0.09)
        self.assertIsNone(adjusted[2])
        self.assertAlmostEqual(adjusted[3], 0.09)

    def test_block_inference_is_deterministic_and_reports_support(self):
        values = np.linspace(0.1, 1.0, 80) + np.sin(np.arange(80)) * 0.1
        first = block_inference(values, 4, reps=100)
        second = block_inference(values, 4, reps=100)
        self.assertEqual(first, second)
        self.assertEqual(first["n"], 80)
        self.assertIsNotNone(first["effective_n"])
        self.assertIsNotNone(first["mde80_abs"])
        self.assertIn("0.02", first["power"])

    def test_build_report_uses_machine_artifacts_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "run_manifest.json").write_text(
                json.dumps({"signature": "f8449739b4a1cf717f259b219004d5ced1f74caa852f0dfe8c91967541dd4289"}), encoding="utf-8")
            ledger, scores = [], []
            series_ids = ["mcftr", "rgb_itr", "cny_rub", "gold_rub"]
            candidates = ["A-EGARCH-L0", "A-EGARCH-L1"]
            candidates += [f"B-{feature}-R{ridge}" for feature in ["volatility", "volatility_tail"]
                           for ridge in ["0.03", "0.3", "3.0"]]
            for origin in range(40):
                for sid in series_ids:
                    for candidate in candidates:
                        ledger.append({"origin": origin, "split": "development", "series": sid,
                            "candidate": candidate, "status": "FIT_OK", "converged": True,
                            "message": "CONVERGENCE: REL_REDUCTION_OF_F_<=_FACTR*EPSMCH",
                            "parameters": json.dumps({"theta": [-4, .08, .9, 0, 0, 1.5]})
                            if candidate.startswith("A-") else
                            json.dumps({"coef": [0.0] * 18})})
                    for horizon in [5, 20]:
                        for candidate in ["MBB"] + candidates:
                            base = 1.0 + 0.01 * origin
                            factor = 0.95 if candidate != "MBB" else 1.0
                            scores.append({"origin": origin, "split": "development", "series": sid,
                                "horizon": horizon, "candidate": candidate,
                                "fit_converged": True, "crps": base * factor,
                                "q05_loss": .2 * factor, "q50_loss": .3 * factor,
                                "q95_loss": .2 * factor, "pit": .5,
                                "q05_hit": 0, "q95_hit": 0})
            pd.DataFrame(ledger).to_csv(root / "candidate_ledger.csv", index=False)
            pd.DataFrame(scores).to_csv(root / "origin_scores.csv", index=False)
            output = root / "TEST_2_AUDIT_REPORT.md"
            result = build_report(root, output, reps=100)
            report = result.read_text(encoding="utf-8")
            self.assertIn("f8449739b4a1cf717f259b219004d5ced1f74caa852f0dfe8c91967541dd4289", report)
            self.assertIn("Converged-only rows are a sensitivity analysis", report)
            self.assertIn("Individual feature predictive information is unresolved", report)


    def test_gap_preserving_bootstrap_keeps_full_calendar(self):
        values = np.asarray([0.1, 0.2, 0.3, 0.4])
        origins = np.asarray([0, 1, 8, 9])
        result = block_inference(values, 4, reps=100, origins=origins,
                                 calendar_origins=np.arange(10))
        self.assertEqual(result["calendar_n"], 10)
        self.assertEqual(result["missing_n"], 6)
        self.assertEqual(result["n"], 4)

    def test_parameter_summary_excludes_sealed_and_stratifies_convergence(self):
        from scripts.research.run_test2_audit import parameter_summary
        ledger = pd.DataFrame([
            {"split": "development", "candidate": "A-EGARCH-L0", "series": "mcftr",
             "converged": True, "parameters": json.dumps({"theta": [1, 2, 3, 4, 5, 6]})},
            {"split": "sealed", "candidate": "A-EGARCH-L0", "series": "mcftr",
             "converged": True, "parameters": json.dumps({"theta": [100, 200, 300, 400, 500, 600]})},
            {"split": "development", "candidate": "A-EGARCH-L0", "series": "mcftr",
             "converged": False, "parameters": json.dumps({"theta": [10, 20, 30, 40, 50, 60]})},
        ])
        result = parameter_summary(ledger)
        omega = result[result.parameter.eq("omega")]
        self.assertEqual(int(omega.n.sum()), 2)
        self.assertEqual(set(omega.converged), {True, False})
        self.assertLess(float(omega.maximum.max()), 100)


if __name__ == "__main__":
    unittest.main()
