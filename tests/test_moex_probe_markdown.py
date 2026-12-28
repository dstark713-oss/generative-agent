from __future__ import annotations
import tempfile
import unittest
from pathlib import Path
from scripts.reports.moex_probe_to_markdown import build_report


class MoexProbeMarkdownTests(unittest.TestCase):
    def test_builds_report_with_complete_candleborder_schema_and_board_ids(self):
        payload = {"source": "MOEX ISS", "method": "candles", "transport": "urllib", "results": [{
            "id": "imoex", "secid": "IMOEX", "engine": "stock", "market": "index",
            "board_configured": None, "data_class": "index", "interval": 24,
            "security_metadata": {"status": "ok", "columns": ["secid", "shortname"],
                                 "security": [["IMOEX", "Индекс МосБиржи"]]},
            "market_security": {"status": "ok", "columns": [], "security": []},
            "candleborders": {
                "status": "ok",
                "borders_columns": ["SECID", "BOARDID", "INTERVAL", "FROM", "TILL"],
                "borders": [["IMOEX", "SNDX", 24, "1997-09-22", "2026-12-25"],
                            ["IMOEX", "SNDX", 7, "1997-09-22", "2026-12-25"]],
                "durations_columns": ["INTERVAL", "DURATION"],
                "durations": [[24, "day"], [7, "week"]],
            },
            "candles_first_page": {"status": "ok", "columns": ["begin", "open", "high", "low", "close"],
                                   "sample": [["1997-09-22", 100, 100, 100, 100]]}}]}
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "probe.md"
            build_report(payload, output)
            report = output.read_text(encoding="utf-8")
            self.assertIn("# MOEX ISS probe report", report)
            self.assertIn("Индекс МосБиржи", report)
            self.assertIn("BOARDID", report)
            self.assertIn("SNDX", report)
            self.assertIn("INTERVAL", report)
            self.assertIn("1997-09-22", report)
            self.assertIn("durations", report)
            self.assertIn("DURATION", report)


if __name__ == "__main__":
    unittest.main()
