"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Soil turnover: steady state and yearly approach of a one-pool soil carbon model
(viridis-research P9.SoilTurnover, PROVEN in runs/2026-12-09_P9, conditional on the one-pool,
first-order premise and the constant-input premise). One year of the model is
C' = C + I - k * C with 0 < k <= 1 and 0 <= I; the steady state is I / k and the gap to it after
n years is (1 - k)^n times the initial gap. Exact rational arithmetic (decimal inputs are read
at their written value); outputs are rounded to 12 places only at the end, and the comparison of
the initial stock with the steady state is taken before rounding.
"""
import math
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401

NAMES = ("turnover_rate", "carbon_input", "initial_stock")
MAX_YEARS = 1000


def _number(inputs, name):
    if name not in inputs:
        raise InputError(f"{name} is required")
    value = inputs[name]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{name} must be a number")
    if isinstance(value, float):
        if not math.isfinite(value):
            raise InputError(f"{name} must be finite")
        return Fraction(repr(value))
    return Fraction(value)


def _years(inputs):
    if "years" not in inputs:
        raise InputError("years is required")
    value = inputs["years"]
    if isinstance(value, bool) or not isinstance(value, int):
        raise InputError("years must be a whole number of years")
    if value < 0:
        raise InputError("years must be >= 0")
    if value > MAX_YEARS:
        raise InputError(f"years must be at most {MAX_YEARS}")
    return value


def _step(k, i, c):
    return c + i - k * c


def run(inputs):
    k, i, c = (_number(inputs, name) for name in NAMES)
    n = _years(inputs)
    if k <= 0:
        raise InputError("turnover_rate must be > 0 (the statement needs 0 < k)")
    if k > 1:
        raise InputError("turnover_rate must be <= 1 (the statement needs k <= 1)")
    if i < 0:
        raise InputError("carbon_input must be >= 0 (the statement needs 0 <= I)")
    steady = i / k
    stock = c
    for _ in range(n):
        stock = _step(k, i, stock)
    stock_next = _step(k, i, stock)
    factor = (1 - k) ** n
    return {
        "steady_state": round12(float(steady)),
        "stock_after": round12(float(stock)),
        "stock_next_year": round12(float(stock_next)),
        "initial_gap": round12(float(c - steady)),
        "gap_after": round12(float(stock - steady)),
        "gap_factor": round12(float(factor)),
        "at_or_below_steady_state": c <= steady,
    }
