"""Reference runner for the Viridis OS function declared in function.json (stdlib only).

Minimal corridor network (viridis-research P6.MinimalNetwork, PROVEN in runs/2026-11-24_P6).
Habitat patches 0..n-1 are the vertices and corridors the edges of a simple graph: no corridor
joins a patch to itself and no two corridors join the same pair. Exact integer arithmetic. Every
output is a term of the sealed statement: n, m, whether the network is connected, whether it is a
tree (connected and acyclic, computed from the graph, not from the counts), the floor n - 1 that
part 1 puts on a connected network, the corridors above it (m + 1 - n), and, for a connected
network, the corridors whose removal alone disconnects it (part 3: all of them in a tree).
"""
from viridis_fn import InputError  # noqa: F401

MAX_PATCHES = 200
MAX_CORRIDORS = 400


def _index(value, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{where} must be an integer")
    if isinstance(value, float) and not value.is_integer():
        raise InputError(f"{where} must be an integer")
    return int(value)


def _components(n, edges, skip=None):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    count = n
    cycle = False
    for k, (a, b) in enumerate(edges):
        if k == skip:
            continue
        ra, rb = find(a), find(b)
        if ra == rb:
            cycle = True
        else:
            parent[ra] = rb
            count -= 1
    return count, cycle


def run(inputs):
    n = _index(inputs["patch_count"], "patch_count")
    if not 0 <= n <= MAX_PATCHES:
        raise InputError(f"patch_count must be from 0 to {MAX_PATCHES}")
    raw = inputs["corridors"]
    if not isinstance(raw, list) or len(raw) > MAX_CORRIDORS:
        raise InputError(f"corridors must be a list of at most {MAX_CORRIDORS} pairs")
    edges = []
    seen = set()
    for k, pair in enumerate(raw):
        if not isinstance(pair, list) or len(pair) != 2:
            raise InputError(f"corridors[{k}] must be a pair [patch, patch]")
        a = _index(pair[0], f"corridors[{k}][0]")
        b = _index(pair[1], f"corridors[{k}][1]")
        if not (0 <= a < n and 0 <= b < n):
            raise InputError(f"corridors[{k}] names a patch outside 0..{n - 1}")
        if a == b:
            raise InputError(f"corridors[{k}] joins patch {a} to itself (a simple network has no loops)")
        key = (min(a, b), max(a, b))
        if key in seen:
            raise InputError(f"corridors[{k}] repeats the corridor {key[0]}-{key[1]} (a simple network has one per pair)")
        seen.add(key)
        edges.append((a, b))
    m = len(edges)
    components, cycle = _components(n, edges)
    # Mathlib's Connected needs at least one patch.
    connected = n >= 1 and components == 1
    is_tree = connected and not cycle
    disconnecting = None
    if connected:
        disconnecting = [k for k in range(m) if _components(n, edges, skip=k)[0] != 1]
    return {
        "patch_count_n": n,
        "corridor_count": m,
        "connected": connected,
        "is_tree": is_tree,
        "minimum_corridors": max(n - 1, 0),
        "corridors_above_minimum": (m + 1 - n) if connected else None,
        "disconnecting_corridors": disconnecting,
    }
