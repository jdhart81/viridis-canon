"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Standing ratchet (viridis-research P29.StandingRatchet, PROVEN in
runs/2026-12-12_P29a49020653945). Replays one node of the Standing Ledger from its baseline
exactly as the sealed `run` does: each period's effective reading is the reading (clipped to
h + c under a ceiling c) or, for a missing period, min x w; the window keeps the last V + 1
effective readings, newest first; the recognised level rises to the window minimum only when the
window is full. All arithmetic is exact on naturals, as in Lean.
"""

from viridis_fn import InputError  # noqa: F401

MAX_VALUE = 10**11
MAX_PERIODS = 1000
MAX_V = 1000


def _nat(value, where, cap=MAX_VALUE):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{where} must be a whole number")
    if isinstance(value, float):
        if not value.is_integer():
            raise InputError(f"{where} must be a whole number")
        value = int(value)
    if value < 0:
        raise InputError(f"{where} must be >= 0 (the ledger counts in natural numbers)")
    if value > cap:
        raise InputError(f"{where} must be <= {cap}")
    return value


def run(inputs):
    V = _nat(inputs["persistence_periods"], "persistence_periods", MAX_V)
    b = _nat(inputs["baseline"], "baseline")
    c = inputs.get("ceiling")
    if c is not None:
        c = _nat(c, "ceiling")
    raw = inputs["readings"]
    if not isinstance(raw, list) or len(raw) > MAX_PERIODS:
        raise InputError(f"readings must be a list of at most {MAX_PERIODS} periods")
    rs = [None if r is None else _nat(r, f"readings[{i}]") for i, r in enumerate(raw)]

    h, w, x, win = b, b, b, [b]
    steps = []
    for t, r in enumerate(rs, start=1):
        if r is None:
            eff = min(x, w)
        elif c is None:
            eff = r
        else:
            eff = min(r, h + c)
        new_win = ([eff] + win)[:V + 1]
        full = len(new_win) == V + 1
        new_h = max(h, eff)
        new_w = max(w, min(new_win)) if full else w
        steps.append({
            "period": t,
            "reading": r,
            "high_water_mark_before": h,
            "recognised_level_before": w,
            "latest_reading_before": x,
            "window_before": win,
            "effective_reading": eff,
            "window": new_win,
            "window_full": full,
            "high_water_mark": new_h,
            "recognised_level": new_w,
        })
        h, w, x, win = new_h, new_w, eff, new_win
    return {
        "high_water_mark": h,
        "recognised_level": w,
        "latest_reading": x,
        "window": win,
        "recognised_gain": w - b,
        "ceiling_bound": None if c is None else b + len(rs) * c,
        "steps": steps,
    }
