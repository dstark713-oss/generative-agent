from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from docx import Document

from scripts.reports.moex_probe_to_docx import build_report


class MoexProbeDocxTests(unittest.TestCase):
    def test_builds_compact_report_from_probe_payload(self):
        payload = {
            "source": "MOEX ISS",
            "method": "candles",
            "transport": "urllib",
            "results": [{
                "id": "imoex", "secid": "IMOEX", "engine": "stock",
                "market": "index", "board_configured": None, "interval": 24,
                "security_metadata": {"status": "ok"},
                "market_security": {"status": "ok"},
                "candleborders": {
                    "status": "ok", "borders_columns": ["begin", "end"],
                    "borders": [["2010-01-01", "2026-12-25"]],
                },
                "candles_first_page": {
                    "status": "ok", "columns": ["begin", "open", "high", "low", "close"],
                    "sample": [["2026-12-25", 10, 12, 9, 11]],
                },
            }],
        }
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "probe.docx"
            build_report(payload, output)
            self.assertTrue(output.exists())
            doc = Document(output)
            text = "\n".join(p.text for p in doc.paragraphs)
            self.assertIn("MOEX ISS", text)
            self.assertIn("IMOEX", text)
            self.assertIn("Колонки свечей", text)


if __name__ == "__main__":
    unittest.main()
