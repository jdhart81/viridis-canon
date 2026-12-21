"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Fu's form of the Budyko curve (viridis-research P11.BudykoFu, PROVEN in runs/2026-12-20_P11).
At aridity index phi = E0 / P >= 0 and catchment parameter w >= 1 the long-term evaporative
fraction is fu(phi, w) = 1 + phi - (1 + phi^w)^(1/w). The real power has no exact rational form,
so the runner evaluates it in floating point, rearranged to avoid cancellation:
for phi < 1, fu = phi - expm1(log1p(phi^w) / w); for phi >= 1,
fu = 1 - phi * expm1(log1p(phi^-w) / w). At w = 1 (part 4) and at phi = 0 the value is exactly 0.
Every output is a term of the sealed statement: fu itself, its complement 1 - fu, and the
Budyko limit min(1, phi) that parts 2 and 3 bound it by. Outputs are rounded to 12 places.
"""
import math

from viridis_fn import InputError, round12  # noqa: F401


def _number(inputs, key):
    if key not in inputs:
        raise InputError(f"{key} is required")
    value = inputs[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{key} must be a number")
    value = float(value)
    if not math.isfinite(value):
        raise InputError(f"{key} must be a finite real number")
    return value


def _fu(phi, w):
    if w == 1 or phi == 0:
        return 0.0
    if phi < 1:
        return phi - math.expm1(math.log1p(phi ** w) / w)
    return 1 - phi * math.expm1(math.log1p(phi ** -w) / w)


def run(inputs):
    phi = _number(inputs, "aridity_index")
    w = _number(inputs, "fu_parameter")
    if phi < 0:
        raise InputError("aridity_index must be >= 0 (potential evaporation over precipitation)")
    if w < 1:
        raise InputError("fu_parameter must be >= 1 (below 1 Fu's curve can be negative)")
    fu = _fu(phi, w)
    return {
        "evaporative_fraction": round12(fu),
        "runoff_fraction": round12(1 - fu),
        "budyko_limit": round12(min(1.0, phi)),
    }
