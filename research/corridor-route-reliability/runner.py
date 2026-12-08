"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Corridor route reliability (viridis-research P6.SerialParallel, PROVEN in runs/2026-11-26_P6).
One route is a chain of links crossed with probabilities p_i, so its serial success is
prod(p_i). Alternative routes succeed with probabilities q_i, and 1 - prod(1 - q_i) is the
chance that at least one does if they fail independently. Exact rational arithmetic; outputs are
rounded to 12 places only at the end. Every output is a term of the sealed statement: the serial
product and the weakest link it never exceeds (part 1), the parallel value and the best route it
never falls below (part 2), and, for exactly two routes, whether the second route adds nothing,
decided on exact values (part 3).
"""
from fractions import Fraction

from viridis_fn import InputError, round12  # noqa: F401

MAX_ITEMS = 64


def _probabilities(raw, name):
    if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_ITEMS:
        raise InputError(f"{name} needs 1 to {MAX_ITEMS} probabilities")
    out = []
    for i, value in enumerate(raw):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InputError(f"{name}[{i}] must be a number")
        if value != value or value in (float("inf"), float("-inf")):
            raise InputError(f"{name}[{i}] must be a finite number")
        f = Fraction(value)
        if f < 0:
            raise InputError(f"{name}[{i}] must be >= 0 (a probability)")
        if f > 1:
            raise InputError(f"{name}[{i}] must be <= 1 (a probability)")
        out.append(f)
    return out


def run(inputs):
    p = _probabilities(inputs["link_probabilities"], "link_probabilities")
    q = _probabilities(inputs["route_probabilities"], "route_probabilities")
    serial = Fraction(1)
    for x in p:
        serial *= x
    weakest = min(range(len(p)), key=lambda j: (p[j], j))
    miss = Fraction(1)
    for x in q:
        miss *= 1 - x
    parallel = 1 - miss
    best = max(range(len(q)), key=lambda j: (q[j], -j))
    no_gain = None
    if len(q) == 2:
        no_gain = parallel == max(q)
    return {
        "link_count": len(p),
        "route_success": round12(float(serial)),
        "weakest_link": weakest,
        "weakest_link_probability": round12(float(p[weakest])),
        "serial_loss": round12(float(p[weakest] - serial)),
        "route_count": len(q),
        "any_route_success": round12(float(parallel)),
        "best_route": best,
        "best_route_probability": round12(float(q[best])),
        "redundancy_gain": round12(float(parallel - q[best])),
        "two_route_no_gain": no_gain,
    }
