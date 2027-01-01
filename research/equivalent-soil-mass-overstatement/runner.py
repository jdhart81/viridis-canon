"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Equivalent soil mass: how much a fixed-depth soil carbon comparison overstates the change
(viridis-research P9.EquivalentSoilMass, PROVEN in runs/2026-12-18_P9, conditional on the
uniform-profile premise). For a profile uniform over depth d, the fixed-depth stock is
c * rho * d and the equivalent-mass stock at the later concentration is c1 * rho0 * d; the
overstatement is the fixed-depth change minus the equivalent-mass change, c1 * d * (rho1 - rho0).
With c in percent, rho in g/cm3 and d in cm, c * rho * d is in Mg C per ha. Exact rational
arithmetic (decimal inputs are read at their written value); outputs are rounded to 12 places
only at the end, and the sign of the overstatement is taken before rounding.
"""
import math
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401

NAMES = ("carbon_baseline", "carbon_later", "bulk_density_baseline", "bulk_density_later", "depth")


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


def _sign(x):
    return (x > 0) - (x < 0)


def run(inputs):
    c0, c1, rho0, rho1, d = (_number(inputs, name) for name in NAMES)
    if c1 <= 0:
        raise InputError("carbon_later must be > 0 (the statement needs 0 < c1)")
    if d <= 0:
        raise InputError("depth must be > 0 (the statement needs 0 < d)")
    fd_baseline = c0 * rho0 * d
    fd_later = c1 * rho1 * d
    esm_later = c1 * rho0 * d
    fd_change = fd_later - fd_baseline
    esm_change = esm_later - fd_baseline
    over = fd_change - esm_change
    return {
        "fixed_depth_stock_baseline": round12(float(fd_baseline)),
        "fixed_depth_stock_later": round12(float(fd_later)),
        "fixed_depth_change": round12(float(fd_change)),
        "equivalent_mass_stock_later": round12(float(esm_later)),
        "equivalent_mass_change": round12(float(esm_change)),
        "overstatement": round12(float(over)),
        "overstatement_sign": _sign(over),
    }
