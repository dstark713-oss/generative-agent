from __future__ import annotations

import unittest

from scripts.data.moex_download_candles import earliest_available_start, normalize_rows, valid_ohlc
from datetime import date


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

    def test_earliest_available_start_uses_requested_interval_and_all_boards(self):
        borders = [
            {"SECID": "IMOEX", "BOARDID": "A", "INTERVAL": 24, "FROM": "1997-09-22", "TILL": "2026-12-25"},
            {"SECID": "IMOEX", "BOARDID": "B", "INTERVAL": 24, "FROM": "2001-01-01", "TILL": "2026-12-25"},
            {"SECID": "IMOEX", "BOARDID": "A", "INTERVAL": 7, "FROM": "1990-01-01", "TILL": "2026-12-25"},
        ]
        self.assertEqual(earliest_available_start(borders, 24), date(1997, 9, 22))

    def test_earliest_available_start_fails_closed_without_interval_bounds(self):
        with self.assertRaises(ValueError):
            earliest_available_start([{"BOARDID": "A", "INTERVAL": 24}], 24)

    def test_earliest_available_start_reads_actual_moex_board_group_schema(self):
        borders = [
            {"begin": "1997-09-22 00:00:00", "end": "2026-12-26 17:49:46",
             "interval": 24, "board_group_id": 9},
            {"begin": "2011-12-15 10:00:00", "end": "2026-12-26 17:49:46",
             "interval": 1, "board_group_id": 9},
            {"begin": "2002-12-30 00:00:00", "end": "2026-12-26 17:49:46",
             "interval": 24, "board_group_id": 13},
        ]
        self.assertEqual(earliest_available_start(borders, 24), date(1997, 9, 22))


if __name__ == "__main__":
    unittest.main()
