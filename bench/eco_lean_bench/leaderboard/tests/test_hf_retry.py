"""_hf._get H1: passing Hub failures are retried, real ones are not. (unittest only: CI has no pytest.)"""
from __future__ import annotations

import io
import sys
import unittest
import urllib.error
from email.message import Message
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _hf  # noqa: E402


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def http(code, retry_after=None):
    h = Message()
    if retry_after is not None:
        h["Retry-After"] = str(retry_after)
    return urllib.error.HTTPError("https://huggingface.co/x", code, "x", h, None)


class HfRetry(unittest.TestCase):
    def run_get(self, outcomes):
        calls, sleeps = [], []

        def urlopen(req, timeout=0):
            calls.append(req.full_url)
            o = outcomes[min(len(calls) - 1, len(outcomes) - 1)]
            if isinstance(o, Exception):
                raise o
            return Resp(o)
        with mock.patch.object(_hf.urllib.request, "urlopen", urlopen), \
                mock.patch.object(_hf.time, "sleep", sleeps.append):
            try:
                return _hf._get("https://huggingface.co/x"), calls, sleeps
            except Exception as e:  # noqa: BLE001
                return e, calls, sleeps

    def test_h1_429_then_success(self):
        out, calls, sleeps = self.run_get([http(429, 7), http(503), b"ok"])
        self.assertEqual((out, len(calls), sleeps), (b"ok", 3, [7.0, 10.0]))   # Retry-After, then backoff

    def test_h1_retry_after_is_capped(self):
        out, _, sleeps = self.run_get([http(429, 99999), b"ok"])
        self.assertEqual((out, sleeps), (b"ok", [_hf.MAX_WAIT]))

    def test_h1_timeouts_and_dropped_connections_retry(self):
        out, calls, _ = self.run_get([TimeoutError(), urllib.error.URLError("reset"), b"ok"])
        self.assertEqual((out, len(calls)), (b"ok", 3))

    def test_h1_real_errors_are_raised_at_once(self):
        for code in (400, 401, 403, 404):
            with self.subTest(code=code):
                out, calls, sleeps = self.run_get([http(code)])
                self.assertIsInstance(out, urllib.error.HTTPError)
                self.assertEqual((out.code, len(calls), sleeps), (code, 1, []))

    def test_h1_gives_up_with_the_last_error(self):
        out, calls, sleeps = self.run_get([http(429)])
        self.assertIsInstance(out, urllib.error.HTTPError)
        self.assertEqual((out.code, len(calls), len(sleeps)), (429, _hf.TRIES, _hf.TRIES - 1))


if __name__ == "__main__":
    unittest.main()
