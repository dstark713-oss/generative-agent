import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.run_test2_audit import (
    block_inference, build_report, holm_adjust, _implementation_checks,
    _bootstrap_block_means, _sample_blocks,
)


class TestFullTest2Audit(unittest.TestCase):
    def test_holm_keeps_missing_registered_slots(self):
        adjusted = holm_adjust([0.01, 0.04, None, 0.03], family_size=4)
        self.assertAlmostEqual(adjusted[0], 0.04)
        self.assertAlmostEqual(adjusted[1], 0.09)
        self.assertIsNone(adjusted[2])
        self.assertAlmostEqual(adjusted[3], 0.09)
        # Missing registered tests count as p=1 in the family size.
        self.assertAlmostEqual(holm_adjust([0.01, 0.02], family_size=4)[0], 0.04)


    def test_vectorized_block_bootstrap_preserves_scalar_rng_sequence(self):
        x = np.array([0.2, np.nan, -0.1, 0.4, 0.7, 0.3, np.nan, -0.2, 0.1])
        scalar_rng = np.random.default_rng(20261231)
        expected = np.asarray([
            np.nanmean(_sample_blocks(x, 4, scalar_rng)) for _ in range(250)
        ])
        vector_rng = np.random.default_rng(20261231)
        actual = _bootstrap_block_means(x, 4, 250, vector_rng)
        self.assertTrue(np.array_equal(expected, actual))
        self.assertEqual(scalar_rng.bit_generator.state, vector_rng.bit_generator.state)

    def test_calendar_bootstrap_preserves_gaps_and_is_deterministic(self):
        values = np.linspace(0.1, 1.0, 80) + np.sin(np.arange(80))*0.1
        origins = np.r_[np.arange(40), np.arange(60, 100)]
        calendar = np.arange(100)
        a = block_inference(values, origins, calendar, 4, 100)
        b = block_inference(values, origins, calendar, 4, 100)
        self.assertEqual(a, b)
        self.assertEqual(a["n"], 80)
        self.assertEqual(a["calendar_n"], 100)
        self.assertEqual(a["missing_n"], 20)
        self.assertIsNotNone(a["effective_n"])
        self.assertIsNotNone(a["mde80_abs"])
        self.assertEqual(set(a["power"]), {"0.01", "0.02", "0.03", "0.05"})

    def test_manifest_accepts_historical_hash_for_revised_sources_only(self):
        import hashlib
        import subprocess
        from scripts.research.run_test2_audit import _verify_manifest_hashes

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/"generative-agent"
            root.mkdir()
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "audit-test@example.com"],
                           cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Audit Test"],
                           cwd=root, check=True)
            relative = "src/generative_agent/research/test2.py"
            source = root/relative
            source.parent.mkdir(parents=True)
            source.write_text("historical source\\n", encoding="utf-8")
            subprocess.run(["git", "add", relative], cwd=root, check=True)
            subprocess.run(["git", "commit", "-m", "historical source"],
                           cwd=root, check=True, capture_output=True)
            # Simulate the original manifest hashing a Windows CRLF worktree.
            expected = hashlib.sha256(b"historical source\\r\\n").hexdigest()
            source.write_text("current corrected source\\n", encoding="utf-8")
            recorded = {str(source): expected}
            signature = hashlib.sha256(json.dumps(recorded, sort_keys=True).encode()).hexdigest()
            result = _verify_manifest_hashes(root, {"input_hashes": recorded, "signature": signature})
            self.assertEqual(result["checked"], 1)
            self.assertEqual(result["changed"], [])

    def test_manifest_does_not_accept_historical_hash_for_unapproved_file(self):
        import hashlib
        import subprocess
        from scripts.research.run_test2_audit import _verify_manifest_hashes

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/"generative-agent"
            root.mkdir()
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "audit-test@example.com"],
                           cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Audit Test"],
                           cwd=root, check=True)
            relative = "data/immutable.csv"
            target = root/relative
            target.parent.mkdir(parents=True)
            target.write_text("historical data\\n", encoding="utf-8")
            subprocess.run(["git", "add", relative], cwd=root, check=True)
            subprocess.run(["git", "commit", "-m", "historical data"],
                           cwd=root, check=True, capture_output=True)
            expected = hashlib.sha256(target.read_bytes()).hexdigest()
            target.write_text("modified data\\n", encoding="utf-8")
            recorded = {str(target): expected}
            signature = hashlib.sha256(json.dumps(recorded, sort_keys=True).encode()).hexdigest()
            with self.assertRaisesRegex(ValueError, "Frozen provenance mismatch"):
                _verify_manifest_hashes(root, {"input_hashes": recorded, "signature": signature})

    def test_implementation_check_detects_incorrect_softplus_in_both_kernels(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root/"src/generative_agent/research"
            target.mkdir(parents=True)
            (target/"test2_kernels.py").write_text(
                "def regression_nll():\n nu = 2.1 + (en + math.log1p(math.exp(-abs(en))))\n"
                "def regression_parameters():\n nu[i] = 2.1 + en + math.log1p(math.exp(-abs(en)))\n",
                encoding="utf-8")
            result = _implementation_checks(root)
            self.assertEqual(len(result), 2)
            self.assertTrue(result.status.eq("CONFIRMED DEFECT").all())

    def test_finite_difference_gradient_matches_quadratic_reference(self):
        from scripts.research.run_test2_audit import _finite_difference_gradient
        def objective(x):
            return float(3*x[0]**2 + 2*x[0]*x[1] + 4*x[1]**2)
        x = np.array([0.7, -1.2])
        expected = np.array([6*x[0]+2*x[1], 2*x[0]+8*x[1]])
        actual = _finite_difference_gradient(objective, x)
        self.assertTrue(np.allclose(actual, expected, rtol=1e-7, atol=1e-7))

    def test_report_uses_local_machine_artifacts_and_marks_empirical_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"run_manifest.json").write_text(json.dumps({
                "signature": "f8449739b4a1cf717f259b219004d5ced1f74caa852f0dfe8c91967541dd4289"
            }), encoding="utf-8")
            series = ["mcftr", "rgb_itr", "cny_rub", "gold_rub"]
            candidates = ["A-EGARCH-L0", "A-EGARCH-L1"]
            candidates += [f"B-{f}-R{r}" for f in ["volatility", "volatility_tail"]
                           for r in ["0.03", "0.3", "3.0"]]
            ledger, scores = [], []
            for origin in range(40):
                for sid in series:
                    for cand in candidates:
                        ledger.append({
                            "origin": origin, "split": "development", "series": sid,
                            "candidate": cand, "status": "FIT_OK", "converged": True,
                            "message": "converged",
                            "parameters": json.dumps({"theta": [-4, .08, .9, 0, 0, 1.5]})
                            if cand.startswith("A-") else json.dumps({"coef": [0.0]*18}),
                        })
                    for h in (5, 20):
                        for cand in ["MBB"]+candidates:
                            base = 1.0+0.01*origin
                            factor = .95 if cand != "MBB" else 1.0
                            scores.append({
                                "origin": origin, "split": "development", "series": sid,
                                "horizon": h, "candidate": cand, "crps": base*factor,
                                "q05_loss": .2*factor, "q50_loss": .3*factor,
                                "q95_loss": .2*factor, "pit": .5, "q05_hit": 0, "q95_hit": 0,
                            })
            pd.DataFrame(ledger).to_csv(root/"candidate_ledger.csv", index=False)
            pd.DataFrame(scores).to_csv(root/"origin_scores.csv", index=False)
            output = root/"audit.md"
            build_report(root, output, reps=100, reconstruct=False)
            report = output.read_text(encoding="utf-8")
            self.assertIn("Full First-WF Audit", report)
            self.assertIn("Fit attempts: 1,280", report)
            self.assertIn("Feature-to-forward-target predictive diagnostics", report)
            self.assertIn("Skipped only for synthetic unit-test mode", report)
            self.assertIn("final audit layer", report.lower())


if __name__ == "__main__":
    unittest.main()
