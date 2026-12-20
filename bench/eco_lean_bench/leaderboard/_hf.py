"""Download the Eco-Lean Bench dataset from the Hugging Face Hub at one commit (stdlib only).

H1  A passing Hub failure does not fail a scoring run: HTTP 429/500/502/503/504, a timeout or a
    dropped connection is tried again (TRIES in all), waiting the Hub's Retry-After when it gives
    one (capped at MAX_WAIT) and otherwise 5s, 10s, 20s... Any other HTTP status (404, 403...) is
    raised at once, and the last failure is raised unchanged when every try fails.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from _common import DATASET, sha256

API = "https://huggingface.co/api/datasets/" + DATASET
FILES = "https://huggingface.co/datasets/" + DATASET + "/resolve/"
REVISION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,99}$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
WANTED = ("data/", "scorer/", "probe/")


TRIES = 6
MAX_WAIT = 120
TRANSIENT = (429, 500, 502, 503, 504)


def _wait(attempt: int, err: Exception) -> float:
    after = getattr(getattr(err, "headers", None), "get", lambda _k: None)("Retry-After")
    try:
        return min(MAX_WAIT, max(1.0, float(after)))
    except (TypeError, ValueError):
        return min(MAX_WAIT, 5.0 * 2 ** attempt)


def _get(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "eco-lean-bench-leaderboard"})
    for attempt in range(TRIES):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:                      # H1
            if e.code not in TRANSIENT or attempt == TRIES - 1:
                raise
            err = e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == TRIES - 1:
                raise
            err = e
        time.sleep(_wait(attempt, err))
    raise AssertionError("unreachable")


def resolve(revision: str) -> str:
    """Branch, tag or commit -> dataset commit SHA."""
    if not REVISION_RE.match(revision) or ".." in revision:
        raise ValueError(f"not a valid dataset revision: {revision!r}")
    info = json.loads(_get(f"{API}/revision/{urllib.parse.quote(revision, safe='')}"))
    sha = info.get("sha", "")
    if not SHA_RE.match(sha):
        raise ValueError(f"the Hub returned no commit for revision {revision!r}")
    return sha


def download(sha: str, dest: Path, prefixes: tuple[str, ...] = WANTED) -> Path:
    """Fetch data/, scorer/ and probe/ at `sha` into dest, checking LFS hashes."""
    if not SHA_RE.match(sha):
        raise ValueError("download needs a full commit SHA")
    dest = Path(dest)
    tree = json.loads(_get(f"{API}/tree/{sha}?recursive=true"))
    for e in tree:
        path = e.get("path", "")
        if e.get("type") != "file" or not path.startswith(prefixes) or ".." in path.split("/"):
            continue
        body = _get(FILES + sha + "/" + urllib.parse.quote(path), timeout=300)
        lfs = (e.get("lfs") or {}).get("oid")
        if lfs and sha256(body) != lfs:
            raise ValueError(f"{path}: hash does not match the Hub's LFS record")
        out = dest / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(body)
    for need in ("data/tasks.jsonl", "data/extracted.jsonl", "scorer/score.py", "scorer/lean_text.py"):
        if not (dest / need).exists():
            raise ValueError(f"dataset commit {sha[:12]} has no {need}")
    return dest


VERSION_RE = re.compile(r'BENCH_VERSION\s*=\s*"eco-lean-bench",\s*"([0-9][0-9.]*)"|BENCH_VERSION\s*=\s*"([0-9][0-9.]*)"')


def current_version(revision: str = "main") -> str:
    """The bench_version the dataset's scorer declares at ``revision`` ("" when it cannot be read)."""
    try:
        sha = resolve(revision)
        text = _get(FILES + sha + "/scorer/score.py").decode("utf-8")
        m = VERSION_RE.search(text)
        return (m.group(1) or m.group(2)) if m else ""
    except Exception:  # noqa: BLE001 - the board still renders without it
        return ""


def benchmark_listed() -> bool:
    """True once the Hub lists the dataset as a benchmark (Community Evals allow-list: a benchmark:* tag)."""
    try:
        tags = json.loads(_get(API, timeout=20)).get("tags") or []
        return any(str(t).startswith("benchmark:") for t in tags)
    except Exception:  # noqa: BLE001
        return False


def task_targets(sha: str) -> dict[str, list[dict]]:
    """{scorer config: task rows} of data/tasks.jsonl and data/extracted.jsonl at dataset commit ``sha``.
    Raises on any failure; callers decide what a missing task list means."""
    if not SHA_RE.match(sha):
        raise ValueError("task_targets needs a full commit SHA")
    out = {}
    for cfg, name in (("frozen", "tasks.jsonl"), ("extracted", "extracted.jsonl")):
        text = _get(FILES + sha + "/data/" + name, timeout=120).decode("utf-8")
        out[cfg] = [json.loads(l) for l in text.splitlines() if l.strip()]
    return out


def changelog(sha: str) -> str:
    """CHANGELOG.md at ``sha`` ("" when it cannot be read)."""
    try:
        return _get(FILES + sha + "/CHANGELOG.md", timeout=60).decode("utf-8")
    except Exception:  # noqa: BLE001
        return ""
