"""_hf._get H1: passing Hub failures are retried, real ones are not."""
from __future__ import annotations

import io
import sys
import urllib.error
from email.message import Message
from pathlib import Path

import pytest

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


def patch(monkeypatch, outcomes):
    calls, sleeps = [], []

    def urlopen(req, timeout=0):
        calls.append(req.full_url)
        o = outcomes[min(len(calls) - 1, len(outcomes) - 1)]
        if isinstance(o, Exception):
            raise o
        return Resp(o)
    monkeypatch.setattr(_hf.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(_hf.time, "sleep", sleeps.append)
    return calls, sleeps


def test_h1_429_then_success(monkeypatch):
    calls, sleeps = patch(monkeypatch, [http(429, 7), http(503), b"ok"])
    assert _hf._get("https://huggingface.co/x") == b"ok"
    assert len(calls) == 3 and sleeps == [7.0, 10.0]             # Retry-After, then backoff


def test_h1_retry_after_is_capped(monkeypatch):
    _, sleeps = patch(monkeypatch, [http(429, 99999), b"ok"])
    _hf._get("https://huggingface.co/x")
    assert sleeps == [_hf.MAX_WAIT]


def test_h1_timeouts_and_dropped_connections_retry(monkeypatch):
    calls, _ = patch(monkeypatch, [TimeoutError(), urllib.error.URLError("reset"), b"ok"])
    assert _hf._get("https://huggingface.co/x") == b"ok" and len(calls) == 3


@pytest.mark.parametrize("code", [400, 401, 403, 404])
def test_h1_real_errors_are_raised_at_once(monkeypatch, code):
    calls, sleeps = patch(monkeypatch, [http(code)])
    with pytest.raises(urllib.error.HTTPError) as e:
        _hf._get("https://huggingface.co/x")
    assert e.value.code == code and len(calls) == 1 and sleeps == []


def test_h1_gives_up_with_the_last_error(monkeypatch):
    calls, sleeps = patch(monkeypatch, [http(429)])
    with pytest.raises(urllib.error.HTTPError) as e:
        _hf._get("https://huggingface.co/x")
    assert e.value.code == 429 and len(calls) == _hf.TRIES and len(sleeps) == _hf.TRIES - 1
