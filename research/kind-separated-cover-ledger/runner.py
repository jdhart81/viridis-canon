"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Kind-separated cover ledger (viridis-research P29.KindSeparatedCover, PROVEN in
runs/2026-12-13_P29a49127917069). Replays a sequence of cover attempts (source, target, amount)
over a finite ledger exactly as the sealed `attempts` does: an attempt is accepted only if the
target is economic or the source ecological (kind 0 is ecological), source and target share a
basin, the target's class is at most the source's, the target's replacement time is within the
horizon H, and 0 < amount <= both the source's assignable gain and the target's open obligation.
Self-cover is ignored. All arithmetic is exact truncated arithmetic on naturals, as in Lean.
"""

from viridis_fn import InputError  # noqa: F401

FIELDS = ("w", "x", "base", "cls", "basin", "repl", "kind", "cover", "out")
MAX_VALUE = 10**11
MAX_ACCOUNTS = 200
MAX_ATTEMPTS = 1000


def _nat(value, where, cap=MAX_VALUE):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{where} must be a whole number")
    if isinstance(value, float):
        if not value.is_integer():
            raise InputError(f"{where} must be a whole number")
        value = int(value)
    if value < 0:
        raise InputError(f"{where} must be >= 0 (the ledger counts in natural numbers)")
    if value > cap:
        raise InputError(f"{where} must be <= {cap}")
    return value


def _sub(a, b):
    return max(0, a - b)


def _gain(a):
    return _sub(a["w"], a["base"])


def _assignable(r, a):
    g = _gain(a)
    return _sub(_sub(g, g * r // 10000), a["out"])


def _open(a):
    return _sub(_sub(a["w"], a["x"]), a["cover"])


def _cover_ok(H, r, s, d, amt):
    return ((d["kind"] != 0 or s["kind"] == 0) and s["basin"] == d["basin"] and d["cls"] <= s["cls"]
            and d["repl"] <= H and 0 < amt and amt <= _assignable(r, s) and amt <= _open(d))


def run(inputs):
    H = _nat(inputs["horizon"], "horizon")
    r = _nat(inputs["reserve_bp"], "reserve_bp", 10000)
    raw = inputs["accounts"]
    if not isinstance(raw, list) or len(raw) > MAX_ACCOUNTS:
        raise InputError(f"accounts needs at most {MAX_ACCOUNTS} accounts")
    ledger = []
    for i, a in enumerate(raw):
        if not isinstance(a, dict):
            raise InputError(f"accounts[{i}] must be an object")
        missing = [k for k in FIELDS if k not in a]
        extra = sorted(k for k in a if k not in FIELDS)
        if missing or extra:
            raise InputError(f"accounts[{i}] needs exactly the fields {', '.join(FIELDS)}")
        ledger.append({k: _nat(a[k], f"accounts[{i}].{k}") for k in FIELDS})
    n = len(ledger)
    ts = inputs["attempts"]
    if not isinstance(ts, list) or len(ts) > MAX_ATTEMPTS:
        raise InputError(f"attempts needs at most {MAX_ATTEMPTS} attempts")
    triples = []
    for i, t in enumerate(ts):
        if not isinstance(t, list) or len(t) != 3:
            raise InputError(f"attempts[{i}] must be [source, target, amount]")
        src = _nat(t[0], f"attempts[{i}] source")
        dst = _nat(t[1], f"attempts[{i}] target")
        if src >= n or dst >= n:
            raise InputError(f"attempts[{i}] must name listed accounts (0 to {n - 1})")
        triples.append((src, dst, _nat(t[2], f"attempts[{i}] amount")))

    before = [dict(a) for a in ledger]
    steps = []
    for src, dst, amt in triples:
        s, d = ledger[src], ledger[dst]
        out0, cover0 = s["out"], d["cover"]
        ok = src != dst and _cover_ok(H, r, s, d, amt)
        if ok:
            s["out"] += amt
            d["cover"] += amt
        steps.append({
            "source": src,
            "target": dst,
            "amount": amt,
            "economic_into_ecological": d["kind"] == 0 and s["kind"] != 0,
            "accepted": ok,
            "source_out_before": out0,
            "source_out_after": s["out"],
            "target_cover_before": cover0,
            "target_cover_after": d["cover"],
        })
    protected = [
        j for j in range(n)
        if before[j]["kind"] == 0 and all(
            i == j or before[i]["kind"] != 0 or before[i]["cls"] < before[j]["cls"]
            or before[i]["basin"] != before[j]["basin"] for i in range(n))
    ]
    return {
        "steps": steps,
        "final_accounts": ledger,
        "kind_protected_nodes": protected,
        "sum_out_before": sum(a["out"] for a in before),
        "sum_cover_before": sum(a["cover"] for a in before),
        "sum_out_after": sum(a["out"] for a in ledger),
        "sum_cover_after": sum(a["cover"] for a in ledger),
    }
