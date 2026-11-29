"""EFX with few types of items: exact existence check (integers only).

Model.  n agents, k types of items, m[t] identical copies of type t (identical for every agent).
Agent i has an integer value V[i][t] >= 0 per copy of type t; valuations are additive.  A bundle is a
vector of counts x = (x_1..x_k); a complete allocation is n bundles summing to m.

Goods, EFX in the strong form (EFX_0: remove ANY good of the envied bundle, also a zero-valued one):
    for all i != j and every type t with x_j[t] > 0:   v_i(X_i) >= v_i(X_j) - V[i][t].
Chores (V = costs), EFX: for all i != j and every type t with x_i[t] > 0:
    c_i(X_i) - V[i][t] <= c_i(X_j).

`exists` does a depth-first search over the bundles of agents 0..n-2 (the last agent takes the rest),
pruning with the pairwise conditions.  All arithmetic is in int64.
"""
import numpy as np
from numba import njit


def bundles(m):
    """all count vectors x with 0 <= x <= m, as an (nb, k) int64 array, in mixed-radix order"""
    k = len(m)
    grids = np.meshgrid(*[np.arange(mt + 1) for mt in m], indexing="ij")
    return np.stack([g.ravel() for g in grids], axis=1).astype(np.int64)


@njit(cache=True)
def tables(V, bx, chores):
    """val[i, b] = value of bundle b for agent i; red[i, b] = value after removing the item that matters:
    goods: the least valued good present (strong EFX);  chores: the least costly chore present."""
    n, k = V.shape
    nb = bx.shape[0]
    val = np.zeros((n, nb), dtype=np.int64)
    red = np.zeros((n, nb), dtype=np.int64)
    for i in range(n):
        for b in range(nb):
            s = 0
            mn = -1
            for t in range(k):
                if bx[b, t] > 0:
                    s += V[i, t] * bx[b, t]
                    if mn < 0 or V[i, t] < mn:
                        mn = V[i, t]
            val[i, b] = s
            red[i, b] = s - mn if mn >= 0 else 0
    return val, red


@njit(cache=True)
def compat(val, red, i, b, j, c, chores):
    if chores:
        return red[i, b] <= val[i, c] and red[j, c] <= val[j, b]
    return val[i, b] >= red[i, c] and val[j, c] >= red[j, b]


@njit(cache=True)
def exists(V, m, bx, chores, out):
    """True iff an EFX allocation exists; out[i] = bundle index of agent i for the one found"""
    n, k = V.shape
    nb = bx.shape[0]
    val, red = tables(V, bx, chores)
    radix = np.ones(k, dtype=np.int64)
    for t in range(k - 2, -1, -1):
        radix[t] = radix[t + 1] * (m[t + 1] + 1)
    rem = np.zeros((n, k), dtype=np.int64)
    for t in range(k):
        rem[0, t] = m[t]
    cur = np.full(n, -1, dtype=np.int64)       # current bundle index tried at each depth
    d = 0
    while d >= 0:
        if d == n - 1:
            b = 0
            for t in range(k):
                b += rem[d, t] * radix[t]
            ok = True
            for e in range(d):
                if not compat(val, red, e, cur[e], d, b, chores):
                    ok = False
                    break
            if ok:
                cur[d] = b
                for i in range(n):
                    out[i] = cur[i]
                return True
            d -= 1
            continue
        b = cur[d] + 1
        found = False
        while b < nb:
            fits = True
            for t in range(k):
                if bx[b, t] > rem[d, t]:
                    fits = False
                    break
            if fits:
                ok = True
                for e in range(d):
                    if not compat(val, red, e, cur[e], d, b, chores):
                        ok = False
                        break
                if ok:
                    found = True
                    break
            b += 1
        if found:
            cur[d] = b
            for t in range(k):
                rem[d + 1, t] = rem[d, t] - bx[b, t]
            d += 1
            cur[d] = -1
        else:
            cur[d] = -1
            d -= 1
    return False


def exists_py(V, m, chores=False):
    V = np.array(V, dtype=np.int64)
    m = np.array(m, dtype=np.int64)
    bx = bundles(m)
    out = np.zeros(V.shape[0], dtype=np.int64)
    ok = exists(V, m, bx, chores, out)
    return ok, ([tuple(int(x) for x in bx[b]) for b in out] if ok else None)
