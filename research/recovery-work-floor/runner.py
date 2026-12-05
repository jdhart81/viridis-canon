"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Recovery-adjusted work floor (viridis-research P3.RecoveryWorkFloor, PROVEN in
runs/2026-11-17_P3). Fresh supply wf and recovered supply wr are converted at modeled
efficiencies ef and er, both capped by emax > 0; useful work is U = ef*wf + er*wr. If U reaches
the target T then wf >= (T - emax*wr)/emax (part 1); when emax*wr <= T that floor is
nonnegative and, run at the cap, delivers exactly T (part 2). Exact rational arithmetic; outputs
are rounded to 12 places only at the end. Every output is a term of the sealed statement.
"""
import math
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401


def _number(inputs, name):
    value = inputs.get(name)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{name} must be a number")
    if isinstance(value, float) and not math.isfinite(value):
        raise InputError(f"{name} must be finite")
    return Fraction(value)


def run(inputs):
    T = _number(inputs, "target")
    wr = _number(inputs, "recovered_supply")
    emax = _number(inputs, "efficiency_cap")
    wf = _number(inputs, "fresh_supply")
    ef = _number(inputs, "fresh_efficiency")
    er = _number(inputs, "recovered_efficiency")
    if emax <= 0:
        raise InputError("efficiency_cap must be > 0")
    if wf < 0:
        raise InputError("fresh_supply must be >= 0")
    if wr < 0:
        raise InputError("recovered_supply must be >= 0")
    if ef < 0 or ef > emax:
        raise InputError("fresh_efficiency must lie between 0 and efficiency_cap")
    if er < 0 or er > emax:
        raise InputError("recovered_efficiency must lie between 0 and efficiency_cap")
    useful = ef * wf + er * wr
    floor = (T - emax * wr) / emax
    attainable = emax * wr <= T
    return {
        "fresh_floor": round12(float(floor)),
        "floor_without_recovery": round12(float(T / emax)),
        "useful_work": round12(float(useful)),
        "meets_target": T <= useful,
        "fresh_supply_at_or_above_floor": floor <= wf,
        "floor_attainable": attainable,
        "useful_at_floor": round12(float(emax * floor + emax * wr)) if attainable else None,
    }
