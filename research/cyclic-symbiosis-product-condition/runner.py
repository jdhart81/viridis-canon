"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Cyclic symbiosis: the N-partner product condition (viridis-research P3.CyclicSymbiosis, PROVEN
in runs/2026-11-18_P3). N >= 2 partners sit on a cycle; partner i ships a flow x_i to partner
i + 1 at cost c_i per unit and receives its predecessor's flow x_{i-1} (partner 0 receives from
partner N - 1), worth v_i per unit. Net benefit: v_i * x_{i-1} - c_i * x_i. The sealed statement:
a strictly positive flow giving every partner strictly positive net benefit exists iff
prod(c) < prod(v).

Exact rational arithmetic throughout. When the condition holds the runner returns one explicit
such flow (x_0 = 1, x_i = x_{i-1} * (v_i / c_i) * (1 - d) with d = (1 - prod(c)/prod(v)) /
(2(N - 1)), so every partner nets a strictly positive amount); it is one flow among many, not a
recommended or fair one. An optional supplied flow is evaluated partner by partner.
"""
from fractions import Fraction

from viridis_fn import InputError  # noqa: F401

MAX_PARTNERS = 64


def _number(value, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{where} must be a number")
    if isinstance(value, float) and (value != value or value in (float("inf"), float("-inf"))):
        raise InputError(f"{where} must be finite")
    return Fraction(value)


def _vector(inputs, key, positive):
    raw = inputs.get(key)
    if not isinstance(raw, list) or not 2 <= len(raw) <= MAX_PARTNERS:
        raise InputError(f"{key} needs 2 to {MAX_PARTNERS} partners (the statement requires N >= 2)")
    out = [_number(v, f"{key}[{i}]") for i, v in enumerate(raw)]
    if positive:
        for i, f in enumerate(out):
            if f <= 0:
                raise InputError(f"{key}[{i}] must be > 0")
    return out


def _float(f, where, positive=False):
    try:
        x = float(f)
    except OverflowError:
        raise InputError(f"{where} is too large to report as a number") from None
    if positive and x == 0:
        raise InputError(f"{where} is too small to report as a number")
    return x


def _nets(c, v, x):
    n = len(c)
    return [v[i] * x[i - 1] - c[i] * x[i] for i in range(n)]


def run(inputs):
    c = _vector(inputs, "costs", True)
    v = _vector(inputs, "values", True)
    n = len(c)
    if len(v) != n:
        raise InputError("costs and values must list the same partners")
    cost_product = Fraction(1)
    value_product = Fraction(1)
    for i in range(n):
        cost_product *= c[i]
        value_product *= v[i]
    condition = cost_product < value_product

    witness = witness_nets = None
    if condition:
        d = (1 - cost_product / value_product) / (2 * (n - 1))
        x = [Fraction(1)]
        for i in range(1, n):
            x.append(x[-1] * v[i] / c[i] * (1 - d))
        nets = _nets(c, v, x)
        if not (all(e > 0 for e in x) and all(e > 0 for e in nets)):  # pragma: no cover - by construction
            raise AssertionError("witness flow is not strictly beneficial")
        witness = [_float(e, f"witness_flow[{i}]", True) for i, e in enumerate(x)]
        witness_nets = [_float(e, f"witness_nets[{i}]", True) for i, e in enumerate(nets)]

    proposed_nets = proposed_ok = None
    if inputs.get("flow") is not None:
        raw = inputs["flow"]
        if not isinstance(raw, list) or len(raw) != n:
            raise InputError("flow must give one amount per partner")
        f = [_number(e, f"flow[{i}]") for i, e in enumerate(raw)]
        nets = _nets(c, v, f)
        proposed_ok = all(e > 0 for e in f) and all(e > 0 for e in nets)
        proposed_nets = [_float(e, f"proposed_nets[{i}]", e != 0) for i, e in enumerate(nets)]

    return {
        "partner_count": n,
        "cost_product": _float(cost_product, "cost_product", True),
        "value_product": _float(value_product, "value_product", True),
        "product_condition": condition,
        "beneficial_flow_exists": condition,
        "witness_flow": witness,
        "witness_nets": witness_nets,
        "proposed_nets": proposed_nets,
        "proposed_flow_beneficial": proposed_ok,
    }
