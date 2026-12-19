"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Catchment water balance (viridis-research P11.WaterBalance, PROVEN in runs/2026-12-11_P11).
Over periods i = 0 .. n-1 a catchment receives precipitation P_i and loses evaporation E_i and
runoff Q_i; its storage follows S_(i+1) = S_i + P_i - E_i - Q_i from the given S_0. Exact
rational arithmetic; outputs are rounded to 12 places only at the end. Every output is a term of
the sealed statement: the storage path, its change S_n - S_0, the three flux totals, the runoff
ratio, and whether the premises of parts 2, 3 and 4 hold for these inputs.
"""
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401

MAX_PERIODS = 1000


def _number(value, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{where} must be a number")
    if value != value or value in (float("inf"), float("-inf")):
        raise InputError(f"{where} must be a finite real number")
    return Fraction(value)


def _series(inputs, key):
    raw = inputs.get(key)
    if not isinstance(raw, list) or len(raw) > MAX_PERIODS:
        raise InputError(f"{key} must be a list of at most {MAX_PERIODS} periods")
    return [_number(v, f"{key}[{i}]") for i, v in enumerate(raw)]


def _out(value):
    try:
        return round12(float(value))
    except OverflowError:
        raise InputError("a water-balance term is outside the range of a finite number") from None


def run(inputs):
    P, E, Q = (_series(inputs, k) for k in ("precipitation", "evaporation", "runoff"))
    if not len(P) == len(E) == len(Q):
        raise InputError("precipitation, evaporation and runoff must cover the same periods (equal lengths)")
    if "initial_storage" not in inputs:
        raise InputError("initial_storage is required")
    storage = [_number(inputs["initial_storage"], "initial_storage")]
    for p, e, q in zip(P, E, Q):
        storage.append(storage[-1] + p - e - q)
    total_p, total_e, total_q = (sum(xs, Fraction(0)) for xs in (P, E, Q))
    change = storage[-1] - storage[0]
    bound_applies = change >= 0 and all(e >= 0 for e in E)
    ratio_applies = bound_applies and total_p > 0
    return {
        "periods": len(P),
        "storage_path": [_out(s) for s in storage],
        "storage_change": _out(change),
        "total_precipitation": _out(total_p),
        "total_evaporation": _out(total_e),
        "total_runoff": _out(total_q),
        "storage_unchanged": change == 0,
        "runoff_bound_applies": bound_applies,
        "runoff_ratio": _out(total_q / total_p) if total_p > 0 else None,
        "runoff_ratio_bound_applies": ratio_applies,
    }
