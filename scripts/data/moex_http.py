"""MOEX ISS HTTP transport copied from pipeline's urllib-based downloader."""
from __future__ import annotations

import json
import random
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

USER_AGENT = "Generative-Agent-MOEX-Downloader/1.0"
REQUEST_TIMEOUT = 60
MAX_RETRIES = 5


def request_json(
    url: str,
    params: dict[str, Any] | None = None,
    *,
    timeout: int = REQUEST_TIMEOUT,
    max_retries: int = MAX_RETRIES,
    delay: float = 0.25,
) -> dict[str, Any]:
    """GET JSON using urllib/system TLS trust, with pipeline-style retries."""
    if max_retries < 1:
        raise ValueError("max_retries must be at least 1")

    if params:
        query = urllib.parse.urlencode(params)
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}{query}"

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }

    for attempt in range(max_retries):
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                if response.status != 200:
                    raise RuntimeError(f"Unexpected HTTP status: {response.status}")
                payload = json.loads(response.read().decode("utf-8"))
                if not isinstance(payload, dict):
                    raise ValueError("Invalid MOEX ISS JSON response: expected object")
                if delay:
                    time.sleep(delay)
                return payload
        except urllib.error.HTTPError as exc:
            retryable = exc.code in (408, 425, 429, 500, 502, 503, 504)
            if not retryable or attempt == max_retries - 1:
                raise
            wait = min(120.0, 2 ** attempt + random.uniform(0, 1))
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
            if attempt == max_retries - 1:
                raise
            wait = min(120.0, 2 ** attempt + random.uniform(0, 1))
            time.sleep(wait)

    raise RuntimeError(f"Request failed after retries: {url}")
