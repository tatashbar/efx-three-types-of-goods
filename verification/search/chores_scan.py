"""How rare are chores counterexamples near the He-Tao structure?  Four agents with costs
(r, 1, q), (r, 1, q), (r, q, 1), (r, q, 1), multiplicities (a, s, s) with a in 2..4, s in 3..6, and
2 <= q <= 12, 1 <= r <= 40.  Lists the pairs (q, r) with NO EFX allocation (strong form, chores).
Needs numpy and numba and the module efx3.py.  Usage: python chores_scan.py"""
import numpy as np
from efx3 import bundles, exists
out = np.zeros(4, dtype=np.int64)
for a in (2, 3, 4):
    for s in (3, 4, 5, 6):
        m = np.array([a, s, s], dtype=np.int64)
        bx = bundles(m)
        hits = []
        for q in range(2, 13):
            for r in range(1, 41):
                V = np.array([[r, 1, q], [r, 1, q], [r, q, 1], [r, q, 1]], dtype=np.int64)
                if not exists(V, m, bx, True, out):
                    hits.append((q, r))
        print(f"m=({a},{s},{s}): {len(hits)} of {11*40} (q,r) without EFX; smallest r: {min([h[1] for h in hits], default=None)}; all: {hits}", flush=True)
