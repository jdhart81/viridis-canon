"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

GHG inventory scope partition (viridis-research P10.InventoryPartition, PROVEN in
runs/2026-12-08_P10). An inventory is total = sum_i a_i * f_i over activities with amount a_i,
emission factor f_i and a scope label in {1, 2, 3} (Lean indexes them as Fin 3 = 0, 1, 2).
Exact rational arithmetic; outputs are rounded to 12 places only at the end. Every output is a
term of the sealed statement: the total, the three scope totals that partition it, each
activity's amount times factor, the total under a unit scale u applied to every factor, and
whether the premises of part 3 (sign, monotonicity in the factors) hold for these inputs.
"""
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401

MAX_ACTIVITIES = 1000
SCOPES = (1, 2, 3)


def _number(value, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{where} must be a number")
    if value != value or value in (float("inf"), float("-inf")):
        raise InputError(f"{where} must be a finite real number")
    return Fraction(value)


def _scope(value, i):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value:
        raise InputError(f"scopes[{i}] must be 1, 2 or 3")
    if value not in SCOPES:
        raise InputError(f"scopes[{i}] must be 1, 2 or 3 (Scope 1, 2 or 3)")
    return int(value)


def _list(inputs, key):
    raw = inputs.get(key)
    if not isinstance(raw, list) or len(raw) > MAX_ACTIVITIES:
        raise InputError(f"{key} must be a list of at most {MAX_ACTIVITIES} activities")
    return raw


def _out(value):
    try:
        return round12(float(value))
    except OverflowError:
        raise InputError("the inventory total is outside the range of a finite number") from None


def run(inputs):
    amounts_raw, factors_raw, scopes_raw = (_list(inputs, k) for k in ("amounts", "factors", "scopes"))
    if not len(amounts_raw) == len(factors_raw) == len(scopes_raw):
        raise InputError("amounts, factors and scopes must list the same activities (equal lengths)")
    if "unit_scale" not in inputs:
        raise InputError("unit_scale is required")
    a = [_number(v, f"amounts[{i}]") for i, v in enumerate(amounts_raw)]
    f = [_number(v, f"factors[{i}]") for i, v in enumerate(factors_raw)]
    scope = [_scope(v, i) for i, v in enumerate(scopes_raw)]
    u = _number(inputs["unit_scale"], "unit_scale")
    emissions = [x * y for x, y in zip(a, f)]
    total = sum(emissions, Fraction(0))
    by_scope = {j: sum((e for e, s in zip(emissions, scope) if s == j), Fraction(0)) for j in SCOPES}
    scaled = sum((x * (u * y) for x, y in zip(a, f)), Fraction(0))
    amounts_nonnegative = all(x >= 0 for x in a)
    return {
        "total": _out(total),
        "scope_1_total": _out(by_scope[1]),
        "scope_2_total": _out(by_scope[2]),
        "scope_3_total": _out(by_scope[3]),
        "activity_emissions": [_out(e) for e in emissions],
        "scaled_total": _out(scaled),
        "nonnegative_guaranteed": amounts_nonnegative and all(y >= 0 for y in f),
        "monotone_in_factors": amounts_nonnegative,
    }
