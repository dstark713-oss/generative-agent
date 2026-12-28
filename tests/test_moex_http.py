from __future__ import annotations

import io
import json
import unittest
from unittest.mock import patch

from scripts.data.moex_http import request_json


class _Response:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps({"candles": {"columns": [], "data": []}}).encode("utf-8")


class MoexHttpTests(unittest.TestCase):
    @patch("scripts.data.moex_http.urllib.request.urlopen", return_value=_Response())
    def test_uses_urllib_and_returns_json(self, urlopen):
        payload = request_json(
            "https://iss.moex.com/iss/index.json",
            {"iss.meta": "off"},
            delay=0,
        )
        self.assertIn("candles", payload)
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 60)
        request = urlopen.call_args.args[0]
        self.assertIn("iss.meta=off", request.full_url)
        self.assertEqual(request.get_header("User-agent"), "Generative-Agent-MOEX-Downloader/1.0")

    def test_rejects_zero_retries(self):
        with self.assertRaises(ValueError):
            request_json("https://example.test", max_retries=0, delay=0)


if __name__ == "__main__":
    unittest.main()
