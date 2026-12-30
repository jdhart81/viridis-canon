"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Proportional benefit sharing (viridis-research P13.ProportionalShare, PROVEN in
runs/2026-12-23_P13). Member i of a co-op contributes c_i >= 0, with total C = sum c_j > 0, and
the co-op earns a value V >= 0 in the same unit; the proportional rule pays member i the share
V * c_i / C. Exact rational arithmetic; outputs are rounded to 12 places only at the end, and the
comparison C <= V is decided exactly before rounding. Every output is a term of the sealed
statement: each share, their sum (part 1), the total contribution and whether V covers it (the
hypothesis of part 3), and each member's share minus contribution (the conclusion of part 3).
"""
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401

MAX_MEMBERS = 1000


def _real(value, key):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{key} must be a number")
    if value != value or value in (float("inf"), float("-inf")):
        raise InputError(f"{key} must be a finite real number")
    return Fraction(value)


def _out(value):
    try:
        return round12(float(value))
    except OverflowError:
        raise InputError("a share is outside the range of a finite number") from None


def share(v, c, i):
    return v * c[i] / sum(c)


def run(inputs):
    if "value" not in inputs:
        raise InputError("value is required")
    v = _real(inputs["value"], "value")
    if "contributions" not in inputs:
        raise InputError("contributions is required")
    raw = inputs["contributions"]
    if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_MEMBERS:
        raise InputError(f"contributions must be a list of 1 to {MAX_MEMBERS} numbers, one per member")
    c = [_real(x, "each contribution") for x in raw]
    if any(x < 0 for x in c):
        raise InputError("every contribution must be >= 0")
    total = sum(c)
    if total <= 0:
        raise InputError("the total contribution must be > 0 (someone must have put something in)")
    if v < 0:
        raise InputError("value must be >= 0")
    shares = [share(v, c, i) for i in range(len(c))]
    return {
        "member_count": len(c),
        "total_contribution": _out(total),
        "shares": [_out(s) for s in shares],
        "share_sum": _out(sum(shares)),
        "value_covers_contributions": total <= v,
        "net_returns": [_out(s - x) for s, x in zip(shares, c)],
    }
