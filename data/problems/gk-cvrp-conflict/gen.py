import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random
import subprocess

random.seed(202314)
_os.makedirs(_TDIR, exist_ok=True)

def write_case(idx, n, K, Q, d, c, conflicts):
    in_path = f"{_TDIR}/{idx:02d}.in"
    out_path = f"{_TDIR}/{idx:02d}.out"
    with open(in_path, "w", encoding="utf-8") as f:
        f.write(f"{n} {K} {Q}\n")
        f.write(" ".join(map(str, d)) + "\n")
        for row in c:
            f.write(" ".join(map(str, row)) + "\n")
        f.write(f"{len(conflicts)}\n")
        for u, v in conflicts:
            f.write(f"{u} {v}\n")
    if not _STRESS_MODE:
        res = subprocess.run(["ref.exe"], stdin=open(in_path, "r"), stdout=subprocess.PIPE, check=True, text=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(res.stdout)

def rand_matrix(n):
    c = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(n + 1):
            if i != j:
                c[i][j] = random.randint(2, 29)
    return c

def rand_conflicts(n, m):
    pairs = [(i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1)]
    return random.sample(pairs, min(m, len(pairs)))

# 01: sample
write_case(
    1, 3, 2, 7, [3, 2, 3],
    [[0, 2, 3, 1], [4, 0, 1, 3], [2, 3, 0, 4], [3, 2, 4, 0]],
    [(1, 2)]
)
# 02: impossible due to K=2 and 3 mutually conflicting nodes (triangle)
write_case(2, 3, 2, 20, [2, 2, 2], rand_matrix(3), [(1, 2), (2, 3), (1, 3)])
# 03: impossible due to capacity Q too small
write_case(3, 4, 2, 8, [5, 5, 5, 5], rand_matrix(4), [])
# 04: no conflicts, 1 truck unused
write_case(4, 4, 3, 20, [3, 4, 2, 5], rand_matrix(4), [])
# 05: n=6, K=3, Q=10, some conflicts
write_case(5, 6, 3, 10, [random.randint(2, 6) for _ in range(6)], rand_matrix(6), rand_conflicts(6, 4))
# 06: n=8, K=3, Q=15, medium
write_case(6, 8, 3, 15, [random.randint(2, 7) for _ in range(8)], rand_matrix(8), rand_conflicts(8, 6))
# 07: n=10, K=4, Q=18, dense conflicts
write_case(7, 10, 4, 18, [random.randint(2, 8) for _ in range(10)], rand_matrix(10), rand_conflicts(10, 12))
# 08: n=11, K=4, Q=20, sparse conflicts (max n, K)
write_case(8, 11, 4, 20, [random.randint(2, 8) for _ in range(11)], rand_matrix(11), rand_conflicts(11, 5))
# 09: n=11, K=4, Q=25, no conflicts (max n, K)
write_case(9, 11, 4, 25, [random.randint(2, 9) for _ in range(11)], rand_matrix(11), [])
# 10: n=11, K=4, Q=15, tight capacity & conflicts
write_case(10, 11, 4, 15, [random.randint(3, 6) for _ in range(11)], rand_matrix(11), rand_conflicts(11, 8))

print("Generated 10 tests for gk-cvrp-conflict")
