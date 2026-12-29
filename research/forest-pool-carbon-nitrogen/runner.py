"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Carbon held in pools of different C:N ratio (viridis-research P12.PoolStoichiometry, PROVEN in
runs/2026-12-21_P12). Pool i holds nitrogen N_i at C:N ratio r_i, so the pools hold
carbon = sum_i r_i * N_i. Exact rational arithmetic; outputs are rounded to 12 places only at the
end. Every output is a term of the sealed statement: the carbon held, the bound rmax * sum_i N_i
at the largest ratio, and the nitrogen and carbon after moving delta of nitrogen from pool lo to a
distinct pool hi, whose carbon change is (r_hi - r_lo) * delta.
"""
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401

MAX_POOLS = 64


def _real(value, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{where} must be a number")
    if value != value or value in (float("inf"), float("-inf")):
        raise InputError(f"{where} must be a finite real number")
    return Fraction(value)


def _pools(inputs, key):
    if key not in inputs:
        raise InputError(f"{key} is required")
    raw = inputs[key]
    if not isinstance(raw, list) or not 2 <= len(raw) <= MAX_POOLS:
        raise InputError(f"{key} needs 2 to {MAX_POOLS} pools (a transfer needs two distinct pools)")
    values = [_real(v, f"{key}[{i}]") for i, v in enumerate(raw)]
    for i, v in enumerate(values):
        if v < 0:
            raise InputError(f"{key}[{i}] must be >= 0")
    return values


def _pool_index(inputs, key, n):
    if key not in inputs:
        raise InputError(f"{key} is required")
    value = inputs[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise InputError(f"{key} must be an integer pool index")
    if not 0 <= value < n:
        raise InputError(f"{key} must name one of the pools (0 to {n - 1})")
    return value


def _out(value):
    try:
        return round12(float(value))
    except OverflowError:
        raise InputError("a carbon term is outside the range of a finite number") from None


def carbon(nitrogen, ratios):
    return sum((r * n for r, n in zip(ratios, nitrogen)), Fraction(0))


def run(inputs):
    nitrogen = _pools(inputs, "nitrogen")
    ratios = _pools(inputs, "cn_ratios")
    if len(ratios) != len(nitrogen):
        raise InputError("cn_ratios must give one ratio for each pool in nitrogen")
    n = len(nitrogen)
    lo = _pool_index(inputs, "from_pool", n)
    hi = _pool_index(inputs, "to_pool", n)
    if lo == hi:
        raise InputError("from_pool and to_pool must be different pools")
    if "transfer_amount" not in inputs:
        raise InputError("transfer_amount is required")
    delta = _real(inputs["transfer_amount"], "transfer_amount")
    held = carbon(nitrogen, ratios)
    total = sum(nitrogen, Fraction(0))
    rmax = max(ratios)
    after = list(nitrogen)
    after[lo] = nitrogen[lo] - delta
    after[hi] = nitrogen[hi] + delta
    held_after = carbon(after, ratios)
    return {
        "pool_carbon": [_out(r * x) for r, x in zip(ratios, nitrogen)],
        "carbon_held": _out(held),
        "total_nitrogen": _out(total),
        "max_ratio": _out(rmax),
        "carbon_bound": _out(rmax * total),
        "nitrogen_after": [_out(x) for x in after],
        "carbon_after": _out(held_after),
        "carbon_change": _out(held_after - held),
        "carbon_per_nitrogen_moved": _out(ratios[hi] - ratios[lo]),
    }
