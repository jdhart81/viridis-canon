"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Linear public-goods game (viridis-research P13.CommonsDilemma, PROVEN in runs/2026-12-14_P13).
n >= 2 members each hold endowment e > 0 and put x_j in [0, e] into a pool that is multiplied by
r with 1 < r < n and shared equally, so member i gets payoff_i = e - x_i + (r / n) * sum x_j.
Exact rational arithmetic; outputs are rounded to 12 places only at the end, and the strict
comparison of part 2 is decided exactly before rounding. Every output is a term of the sealed
statement: each member's payoff, the payoff after dropping their contribution to 0 (part 2) and
after raising it to e (part 1, d = e - x_i), the per-unit private return r / n and loss
1 - r / n (part 1), and the all-contribute and nobody-contributes payoffs r * e and e (part 3).
"""
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401


def _real(value, key):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{key} must be a number")
    if value != value or value in (float("inf"), float("-inf")):
        raise InputError(f"{key} must be a finite real number")
    return Fraction(value)


def _number(inputs, key):
    if key not in inputs:
        raise InputError(f"{key} is required")
    return _real(inputs[key], key)


def _out(value):
    try:
        return round12(float(value))
    except OverflowError:
        raise InputError("a payoff is outside the range of a finite number") from None


def payoff(r, e, x, i):
    return e - x[i] + r / len(x) * sum(x)


def run(inputs):
    r = _number(inputs, "multiplier")
    e = _number(inputs, "endowment")
    if "contributions" not in inputs:
        raise InputError("contributions is required")
    raw = inputs["contributions"]
    if not isinstance(raw, list):
        raise InputError("contributions must be a list of numbers, one per member")
    x = [_real(v, "each contribution") for v in raw]
    n = len(x)
    if n < 2:
        raise InputError("contributions needs at least 2 members")
    if r <= 1:
        raise InputError("multiplier must be > 1 (otherwise the pool never pays the group)")
    if r >= n:
        raise InputError("multiplier must be < the number of members (at r >= n contributing pays the contributor and part 2 fails)")
    if e <= 0:
        raise InputError("endowment must be > 0")
    if any(v < 0 or v > e for v in x):
        raise InputError("every contribution must be between 0 and the endowment")
    mpcr = r / n
    paid = [payoff(r, e, x, i) for i in range(n)]
    dropped = [payoff(r, e, x[:i] + [Fraction(0)] + x[i + 1:], i) for i in range(n)]
    raised = [payoff(r, e, x[:i] + [e] + x[i + 1:], i) for i in range(n)]
    everyone = payoff(r, e, [e] * n, 0)
    nobody = payoff(r, e, [Fraction(0)] * n, 0)
    return {
        "member_count": n,
        "per_unit_private_return": _out(mpcr),
        "per_unit_private_loss": _out(1 - mpcr),
        "payoffs": [_out(p) for p in paid],
        "free_ride_payoffs": [_out(p) for p in dropped],
        "free_ride_gains": [_out(d - p) for d, p in zip(dropped, paid)],
        "free_riding_pays": [p < d for d, p in zip(dropped, paid)],
        "full_contribution_payoffs": [_out(p) for p in raised],
        "all_contribute_payoff": _out(everyone),
        "none_contribute_payoff": _out(nobody),
        "cooperation_gain": _out(everyone - nobody),
    }
