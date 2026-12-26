from __future__ import annotations
import tempfile
import unittest
from pathlib import Path
from scripts.reports.moex_probe_to_markdown import build_report

class MoexProbeMarkdownTests(unittest.TestCase):
    def test_builds_report_from_probe_payload(self):
        payload = {"source": "MOEX ISS", "method": "candles", "transport": "urllib", "results": [{
            "id": "imoex", "secid": "IMOEX", "engine": "stock", "market": "index",
            "board_configured": None, "data_class": "index", "interval": 24,
            "security_metadata": {"status": "ok", "columns": ["secid", "shortname"],
                                 "security": [["IMOEX", "Индекс МосБиржи"]]},
            "market_security": {"status": "ok", "columns": [], "security": []},
            "candleborders": {"status": "ok", "borders_columns": ["begin", "end"],
                              "borders": [["2010-01-01", "2026-12-25"]]},
            "candles_first_page": {"status": "ok", "columns": ["begin", "open", "high", "low", "close"],
                                   "sample": [["2026-12-25", 10, 12, 9, 11]]}}]}
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "probe.md"
            build_report(payload, output)
            report = output.read_text(encoding="utf-8")
            self.assertIn("# MOEX ISS probe report", report)
            self.assertIn("IMOEX", report)
            self.assertIn("Индекс МосБиржи", report)
            self.assertIn("Candle columns", report)
            self.assertIn("2010-01-01", report)

if __name__ == "__main__":
    unittest.main()
