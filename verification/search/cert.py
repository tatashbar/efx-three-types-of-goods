"""Exact existence certificates for EFX with three types of goods, over ALL real valuations.

Why not integer grids: around the He-Tao chores counterexample the non-existence region needs costs like
(20, 1, 7); nothing with small integers.  A grid search would have missed it (chores_scan.py).

Method (branch and bound aligned with the constraints; all arithmetic in exact integers).
* Agent i's valuation is a ray v_i in the cone R^3_{>=0}; a region for agent i is a polyhedral cone R_i
  given by its extreme rays (integer vectors) in cyclic order.  Start: R_i = the whole orthant.
* For an allocation X, agent i's EFX conditions are linear in v_i alone:
      v_i . (X_i - X_j + e_t) >= 0   for all j != i and all types t present in X_j.
  They hold on all of R_i iff they hold at every extreme ray of R_i.
* A box R_1 x ... x R_n is CERTIFIED by X if X satisfies every agent's conditions at every extreme ray.
  The search looks for such an X directly (depth-first search with the conditions taken over all rays).
* If no allocation certifies the box: take the interior point c_i = sum of the rays of R_i; find an EFX
  allocation X0 at (c_1..c_n).  If there is NONE, (c_1..c_n) is an integer instance without an EFX
  allocation: a COUNTEREXAMPLE (confirmed by brute.py).  Otherwise X0 violates some condition
  v_i . d >= 0 at some ray of R_i; split R_i by the plane d = 0 into two cones and recurse.
* The result is a binary tree: inner nodes (agent, d), leaves (allocation).  A separate script
  (verify_cert.py) recomputes the cones from the splits and checks every leaf, with its own code.

Usage: python cert.py n m1 m2 m3 [max_nodes] [--chores]
"""
import json
import math
import os
import sys
import time
import numpy as np
from numba import njit
from efx3 import bundles, exists
from brute import count_efx

MAXV = 24


def reduce_ray(r):
    g = math.gcd(math.gcd(abs(r[0]), abs(r[1])), abs(r[2]))
    return (r[0] // g, r[1] // g, r[2] // g) if g > 1 else tuple(r)


def dot(p, d):
    return p[0] * d[0] + p[1] * d[1] + p[2] * d[2]


def clip(poly, d, sign):
    """the part of the cone where sign * (v . d) >= 0; poly = extreme rays in cyclic order"""
    out = []
    k = len(poly)
    for a in range(k):
        p = poly[a]
        q = poly[(a + 1) % k]
        sp = sign * dot(p, d)
        sq = sign * dot(q, d)
        if sp >= 0:
            out.append(p)
        if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
            r = reduce_ray(tuple(p[t] * abs(sq) + q[t] * abs(sp) for t in range(3)))
            out.append(r)
    res = []
    for r in out:
        if not res or res[-1] != r:
            res.append(r)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


@njit(cache=True)
def exists_robust(verts, nv, m, bx, out, chores):
    """an allocation whose EFX conditions hold at every ray of every agent's cone, if one exists"""
    n = verts.shape[0]
    k = 3
    nb = bx.shape[0]
    maxv = verts.shape[1]
    val = np.zeros((n, maxv, nb), dtype=np.int64)
    red = np.zeros((n, maxv, nb), dtype=np.int64)
    for i in range(n):
        for a in range(nv[i]):
            for b in range(nb):
                s = 0
                mn = -1
                for t in range(k):
                    if bx[b, t] > 0:
                        s += verts[i, a, t] * bx[b, t]
                        if mn < 0 or verts[i, a, t] < mn:
                            mn = verts[i, a, t]
                val[i, a, b] = s
                red[i, a, b] = s - mn if mn >= 0 else 0
    radix = np.ones(k, dtype=np.int64)
    for t in range(k - 2, -1, -1):
        radix[t] = radix[t + 1] * (m[t + 1] + 1)
    rem = np.zeros((n, k), dtype=np.int64)
    for t in range(k):
        rem[0, t] = m[t]
    cur = np.full(n, -1, dtype=np.int64)
    d = 0
    while d >= 0:
        last = d == n - 1
        if last:
            b = 0
            for t in range(k):
                b += rem[d, t] * radix[t]
            start = b
            stop = b + 1
            if cur[d] >= 0:
                cur[d] = -1
                d -= 1
                continue
        else:
            start = cur[d] + 1
            stop = nb
        found = False
        b = start
        while b < stop:
            fits = True
            for t in range(k):
                if bx[b, t] > rem[d, t]:
                    fits = False
                    break
            if fits:
                ok = True
                for e in range(d):
                    c = cur[e]
                    if chores:
                        for a in range(nv[e]):
                            if red[e, a, c] > val[e, a, b]:
                                ok = False
                                break
                        if not ok:
                            break
                        for a in range(nv[d]):
                            if red[d, a, b] > val[d, a, c]:
                                ok = False
                                break
                    else:
                        for a in range(nv[e]):
                            if val[e, a, c] < red[e, a, b]:
                                ok = False
                                break
                        if not ok:
                            break
                        for a in range(nv[d]):
                            if val[d, a, b] < red[d, a, c]:
                                ok = False
                                break
                    if not ok:
                        break
                if ok:
                    found = True
                    break
            b += 1
        if found:
            cur[d] = b
            if last:
                for i in range(n):
                    out[i] = cur[i]
                return True
            for t in range(k):
                rem[d + 1, t] = rem[d, t] - bx[b, t]
            d += 1
            cur[d] = -1
        else:
            cur[d] = -1
            d -= 1
    return False


def violated(polys, X, bxl, chores=False):
    """a condition of X violated at some ray: returns (agent, d) or None.
    goods:  v_i . (X_i - X_j + e_t) >= 0 for t in X_j;   chores:  c_i . (X_j - X_i + e_t) >= 0 for t in X_i"""
    n = len(polys)
    best = None
    for i in range(n):
        xi = bxl[X[i]]
        for j in range(n):
            if i == j:
                continue
            xj = bxl[X[j]]
            for t in range(3):
                if (xi[t] if chores else xj[t]) > 0:
                    if chores:
                        d = (xj[0] - xi[0] + (t == 0), xj[1] - xi[1] + (t == 1), xj[2] - xi[2] + (t == 2))
                    else:
                        d = (xi[0] - xj[0] + (t == 0), xi[1] - xj[1] + (t == 1), xi[2] - xj[2] + (t == 2))
                    neg = sum(1 for r in polys[i] if dot(r, d) < 0)
                    if neg:
                        # prefer the cut that removes few rays of a cone with many rays (balanced-ish)
                        score = (abs(2 * neg - len(polys[i])), -len(polys[i]))
                        if best is None or score < best[0]:
                            best = (score, i, d)
    return None if best is None else (best[1], best[2])


def main():
    chores = "--chores" in sys.argv
    argv = [a for a in sys.argv if not a.startswith("--")]
    n = int(argv[1])
    m = [int(x) for x in argv[2:5]]
    max_nodes = int(argv[5]) if len(argv) > 5 else 2_000_000
    mm = np.array(m, dtype=np.int64)
    bx = bundles(mm)
    bxl = [tuple(int(x) for x in row) for row in bx]
    root = [[(1, 0, 0), (0, 1, 0), (0, 0, 1)] for _ in range(n)]
    out = np.zeros(n, dtype=np.int64)
    # tree stored as nested lists: leaf ["L", [bundles]] ; inner ["S", agent, d, child_ge, child_lt]
    tree = ["?"]
    stack = [(root, tree)]
    leaves = 0
    nodes = 0
    maxcoord = 1
    t0 = time.time()
    counterexample = None
    while stack:
        polys, slot = stack.pop()
        nodes += 1
        if nodes > max_nodes:
            print("STOPPED: node limit reached; open boxes left:", len(stack) + 1)
            break
        verts = np.zeros((n, MAXV, 3), dtype=np.int64)
        nv = np.zeros(n, dtype=np.int64)
        for i in range(n):
            assert len(polys[i]) <= MAXV
            nv[i] = len(polys[i])
            for a, r in enumerate(polys[i]):
                verts[i, a] = r
                maxcoord = max(maxcoord, max(r))
        assert maxcoord < 2 ** 40, "ray coordinates too large for int64 tables"
        if exists_robust(verts, nv, mm, bx, out, chores):
            slot[0] = "L"
            slot.append([bxl[int(b)] for b in out])
            leaves += 1
            continue
        cen = np.array([[sum(r[t] for r in polys[i]) for t in range(3)] for i in range(n)], dtype=np.int64)
        if not exists(cen, mm, bx, chores, out):
            V = [[int(x) for x in row] for row in cen]
            cnt, _ = count_efx(V, m, chores=chores)
            print("COUNTEREXAMPLE CANDIDATE", V, "m =", m, "independent enumeration: EFX allocations =", cnt, flush=True)
            counterexample = {"V": V, "m": m, "independent_count": cnt}
            if cnt == 0:
                break
            raise SystemExit("fast search and independent enumeration disagree: bug")
        X0 = [int(b) for b in out]
        v = violated(polys, X0, bxl, chores)
        assert v is not None
        i, d = v
        ge = clip(polys[i], d, +1)
        lt = clip(polys[i], d, -1)
        assert len(ge) >= 3 and len(lt) >= 3, (polys[i], d, ge, lt)
        slot[0] = "S"
        slot.extend([i, list(d), ["?"], ["?"]])
        p1 = list(polys); p1[i] = ge
        p2 = list(polys); p2[i] = lt
        stack.append((p1, slot[3]))
        stack.append((p2, slot[4]))
        if nodes % 2000 == 0:
            print(f"  nodes {nodes}, leaves {leaves}, open {len(stack)}, max coordinate {maxcoord}, {time.time() - t0:.0f}s", flush=True)
    done = not stack and counterexample is None and nodes <= max_nodes
    print(f"{'CHORES' if chores else 'goods'} n={n} m={m}: nodes {nodes}, leaves {leaves}, finished {done}, max ray coordinate {maxcoord}, "
          f"time {time.time() - t0:.1f}s, counterexample {counterexample}")
    os.makedirs("certs", exist_ok=True)
    name = f"certs/cert_n{n}_{m[0]}_{m[1]}_{m[2]}" + ("_chores" if chores else "") + ".json"
    if done:
        json.dump({"n": n, "m": m, "chores": chores, "tree": tree}, open(name, "w"))
        print("certificate written:", name, os.path.getsize(name), "bytes")
    elif counterexample is not None:
        json.dump(counterexample, open(name.replace("cert_", "counterexample_"), "w"))


if __name__ == "__main__":
    main()
