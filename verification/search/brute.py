"""Independent exact enumeration (no numba, Fractions): ALL complete allocations of typed items.
Written separately from efx3.py; used to confirm candidates and to cross-check the fast search.

count_efx(V, m, chores) -> (number of EFX allocations as count matrices, one example or None)
"""
from fractions import Fraction
from itertools import product


def compositions(total, parts):
    """all ways to write total as an ordered sum of `parts` nonnegative integers"""
    if parts == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for rest in compositions(total - first, parts - 1):
            yield (first,) + rest


def is_efx(V, alloc, chores):
    """alloc[i] = tuple of counts per type for agent i"""
    n = len(V)
    k = len(V[0])
    for i in range(n):
        vi_own = sum(V[i][t] * alloc[i][t] for t in range(k))
        for j in range(n):
            if i == j:
                continue
            vi_other = sum(V[i][t] * alloc[j][t] for t in range(k))
            if chores:
                # remove any chore from i's own bundle
                for t in range(k):
                    if alloc[i][t] > 0 and vi_own - V[i][t] > vi_other:
                        return False
            else:
                # remove any good (also a zero-valued one) from j's bundle
                for t in range(k):
                    if alloc[j][t] > 0 and vi_own < vi_other - V[i][t]:
                        return False
    return True


def count_efx(V, m, chores=False, stop_at_first=False):
    V = [[Fraction(x) for x in row] for row in V]
    n = len(V)
    k = len(m)
    per_type = [list(compositions(m[t], n)) for t in range(k)]
    cnt = 0
    example = None
    for choice in product(*per_type):
        alloc = [tuple(choice[t][i] for t in range(k)) for i in range(n)]
        if is_efx(V, alloc, chores):
            cnt += 1
            if example is None:
                example = alloc
            if stop_at_first:
                break
    return cnt, example
