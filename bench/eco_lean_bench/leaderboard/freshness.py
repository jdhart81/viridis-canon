#!/usr/bin/env python3
"""Is the leaderboard branch behind the dataset? Prints "stale" or "fresh" and nothing else.

Run by .github/workflows/eco-lean-bench-freshness.yml after each scheduled bench release.
When it prints "stale", that workflow starts the leaderboard workflow's own re-render
(workflow_dispatch), so open_targets.json and leaderboard.json follow every dataset release.

--- INVARIANTS ---
F1  "stale" only when the dataset's current version is known and differs from the
    bench_version of the leaderboard branch's open_targets.json (or that file is unreadable
    while the version is known). An unknown dataset version is "fresh": no run is started.
F2  Reads only public files (the Hub scorer, the leaderboard branch); writes nothing and
    scores nothing. The re-render itself stays in the leaderboard workflow (L8 unchanged).
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _hf  # noqa: E402
from _common import DATA_URL  # noqa: E402

OPEN_TARGETS_URL = DATA_URL.rsplit("/", 1)[0] + "/open_targets.json"


def verdict(current: str, board_version: str | None) -> str:
    """F1."""
    if not current:
        return "fresh"
    return "fresh" if board_version == current else "stale"


def board_version(url: str = OPEN_TARGETS_URL, timeout: int = 30) -> str | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "eco-lean-bench-freshness"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            v = json.loads(r.read(5_000_000).decode("utf-8")).get("bench_version")
            return v if isinstance(v, str) else None
    except Exception:  # noqa: BLE001 - unreadable counts as behind (F1)
        return None


def read_with_retries(fn, tries: int = 3, wait: float = 10.0):
    import time
    for i in range(tries):
        v = fn()
        if v:
            return v
        if i + 1 < tries:
            time.sleep(wait)
    return None


def main() -> int:
    current = read_with_retries(_hf.current_version) or ""
    print(verdict(current, read_with_retries(board_version)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
