"""Independent checker for a refutation file written by refute.py (standard library only; shares no
code with it).  Checks: (1) every line is a complete type-count allocation; (2) the named condition is
really violated, in exact integers; (3) the lines are pairwise different and their number equals the
number of all type-count allocations, prod_t C(m_t + n - 1, n - 1).  Then every allocation violates EFX.
Usage: python check_refutation.py file.txt
"""
import sys
from math import comb


def main():
    with open(sys.argv[1]) as f:
        head = f.readline().split()
        chores = head[0] == "chores"
        n = int(head[1].split("=")[1])
        m = [int(x) for x in head[2].split("=")[1].split(",")]
        V = [[int(x) for x in row.split(",")] for row in head[3].split("=")[1].split(";")]
        assert len(V) == n and all(len(r) == 3 and min(r) >= 0 for r in V)
        seen = set()
        for line in f:
            left, right = line.strip().split(" ; ")
            alloc = tuple(tuple(int(x) for x in b.split(",")) for b in left.split(" | "))
            i, j, t = (int(x) for x in right.split())
            assert len(alloc) == n and all(len(b) == 3 and min(b) >= 0 for b in alloc)
            assert all(sum(b[s] for b in alloc) == m[s] for s in range(3)), "not a complete allocation"
            assert i != j and 0 <= i < n and 0 <= j < n and 0 <= t < 3
            own = sum(V[i][s] * alloc[i][s] for s in range(3))
            oth = sum(V[i][s] * alloc[j][s] for s in range(3))
            if chores:
                assert alloc[i][t] > 0 and own - V[i][t] > oth, ("condition not violated", line)
            else:
                assert alloc[j][t] > 0 and own < oth - V[i][t], ("condition not violated", line)
            assert alloc not in seen
            seen.add(alloc)
    total = 1
    for s in range(3):
        total *= comb(m[s] + n - 1, n - 1)
    assert len(seen) == total, (len(seen), total)
    print(f"REFUTATION VERIFIED: {'chores' if chores else 'goods'}, n={n}, m={m}, V={V}: all {total} "
          f"type-count allocations violate EFX")


if __name__ == "__main__":
    main()
