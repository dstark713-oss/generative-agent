from __future__ import annotations

import unittest

from scripts.data.moex_download_candles import normalize_rows, valid_ohlc


class MoexCandleTests(unittest.TestCase):
    def test_valid_ohlc(self):
        self.assertTrue(valid_ohlc({"open": 10, "high": 12, "low": 9, "close": 11}))

    def test_rejects_broken_ohlc_invariants(self):
        self.assertFalse(valid_ohlc({"open": 10, "high": 9, "low": 8, "close": 11}))
        self.assertFalse(valid_ohlc({"open": 10, "high": 12, "low": 11, "close": 9}))
        self.assertFalse(valid_ohlc({"open": 0, "high": 12, "low": 9, "close": 11}))
        self.assertFalse(valid_ohlc({"open": 10, "high": None, "low": 9, "close": 11}))

    def test_normalize_drops_invalid_source_candles(self):
        rows = [
            {"begin": "2026-01-05 00:00:00", "open": 10, "high": 12, "low": 9, "close": 11},
            {"begin": "2026-01-06 00:00:00", "open": 10, "high": 9, "low": 8, "close": 11},
        ]
        frame, invalid = normalize_rows(rows)
        self.assertEqual(len(frame), 1)
        self.assertEqual(invalid, 1)


if __name__ == "__main__":
    unittest.main()
