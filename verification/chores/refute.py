"""Write a refutation file for a typed instance with NO EFX allocation: one line per type-count
allocation, naming a violated condition.  Goods: line "x_1 | ... | x_n ; i j t" means agent i envies
agent j even after removing a good of type t from X_j.  Chores: agent i, after removing a chore of type
t from its own bundle, still has higher cost than X_j.
Usage: python refute.py out.txt [--chores] n m1 m2 m3 v11 v12 v13 v21 ...   (integers)
"""
import sys
from brute import compositions
from itertools import product


def violation(V, alloc, chores):
    n = len(V)
    for i in range(n):
        own = sum(V[i][t] * alloc[i][t] for t in range(3))
        for j in range(n):
            if i == j:
                continue
            oth = sum(V[i][t] * alloc[j][t] for t in range(3))
            for t in range(3):
                if chores:
                    if alloc[i][t] > 0 and own - V[i][t] > oth:
                        return i, j, t
                else:
                    if alloc[j][t] > 0 and own < oth - V[i][t]:
                        return i, j, t
    return None


def main():
    chores = "--chores" in sys.argv
    a = [x for x in sys.argv[1:] if x != "--chores"]
    out = a[0]
    nums = [int(x) for x in a[1:]]
    n = nums[0]
    m = nums[1:4]
    V = [nums[4 + 3 * i: 7 + 3 * i] for i in range(n)]
    lines = 0
    with open(out, "w") as f:
        f.write(f"{'chores' if chores else 'goods'} n={n} m={m[0]},{m[1]},{m[2]} V=" + ";".join(",".join(str(x) for x in r) for r in V) + "\n")
        for choice in product(*[list(compositions(m[t], n)) for t in range(3)]):
            alloc = [tuple(choice[t][i] for t in range(3)) for i in range(n)]
            v = violation(V, alloc, chores)
            if v is None:
                print("THIS ALLOCATION IS EFX, the instance is not a counterexample:", alloc)
                sys.exit(1)
            f.write(" | ".join(",".join(str(x) for x in b) for b in alloc) + f" ; {v[0]} {v[1]} {v[2]}\n")
            lines += 1
    print(f"refutation written: {out}, {lines} allocations")


if __name__ == "__main__":
    main()
