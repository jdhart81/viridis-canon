"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Nitrogen ceiling on carbon gain (viridis-research P12.StoichiometricCeiling, PROVEN in
runs/2026-12-12_P12). New biomass is built at a fixed C:N ratio r, so with nitrogen N and a
carbon potential Cpot the carbon gain is min(Cpot, r * N). Exact rational arithmetic; outputs are
rounded to 12 places only at the end. Every output is a term of the sealed statement: the gain
before and after adding nitrogen d, their difference and its ceiling r * d, and whether the
premises of part 3 (nitrogen-limited) and part 4 (saturated) hold for these inputs.
"""
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401


def _number(inputs, key):
    if key not in inputs:
        raise InputError(f"{key} is required")
    value = inputs[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{key} must be a number")
    if value != value or value in (float("inf"), float("-inf")):
        raise InputError(f"{key} must be a finite real number")
    return Fraction(value)


def _out(value):
    try:
        return round12(float(value))
    except OverflowError:
        raise InputError("a carbon term is outside the range of a finite number") from None


def gain(r, n, cpot):
    return min(cpot, r * n)


def run(inputs):
    r = _number(inputs, "cn_ratio")
    n = _number(inputs, "nitrogen")
    cpot = _number(inputs, "carbon_potential")
    d = _number(inputs, "added_nitrogen")
    if r <= 0:
        raise InputError("cn_ratio must be > 0")
    if n < 0:
        raise InputError("nitrogen must be >= 0")
    if cpot < 0:
        raise InputError("carbon_potential must be >= 0")
    if d < 0:
        raise InputError("added_nitrogen must be >= 0 (removing nitrogen is outside the statement)")
    before = gain(r, n, cpot)
    after = gain(r, n + d, cpot)
    return {
        "carbon_gain": _out(before),
        "nitrogen_ceiling": _out(r * n),
        "carbon_gain_with_added": _out(after),
        "added_carbon": _out(after - before),
        "added_carbon_bound": _out(r * d),
        "nitrogen_limited": r * (n + d) <= cpot,
        "saturated": cpot <= r * n,
    }
