import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

random.seed(2023204)
_os.makedirs(_TDIR, exist_ok=True)

def make_mat(n, lo=1, hi=20):
    d = [[0]*(n+1) for _ in range(n+1)]
    for i in range(n+1):
        for j in range(n+1):
            if i != j:
                d[i][j] = random.randint(lo, hi)
    return d

def make_metric(n):
    pts = [(random.randint(0, 100), random.randint(0, 100)) for _ in range(n+1)]
    d = [[0]*(n+1) for _ in range(n+1)]
    for i in range(n+1):
        for j in range(n+1):
            d[i][j] = abs(pts[i][0]-pts[j][0]) + abs(pts[i][1]-pts[j][1])
    return d

cases = []
# 01: sample
cases.append((6, 2, [
    [0, 9, 9, 9, 7, 2, 9],
    [9, 0, 3, 0, 2, 8, 1],
    [9, 3, 0, 3, 4, 7, 4],
    [9, 0, 3, 0, 2, 8, 1],
    [7, 2, 4, 2, 0, 6, 2],
    [2, 8, 7, 8, 6, 0, 8],
    [9, 1, 4, 1, 2, 8, 0]
]))
# 02: N=1, K=1
cases.append((1, 1, [[0, 42], [42, 0]]))
# 03: N=3, K=5 (K > N)
cases.append((3, 5, make_metric(3)))
# 04: N=5, K=1 (single postman TSP path)
cases.append((5, 1, make_mat(5, 1, 15)))
# 05: N=7, K=2
cases.append((7, 2, make_metric(7)))
# 06: N=8, K=3
cases.append((8, 3, make_mat(8, 1, 30)))
# 07: N=10, K=3
cases.append((10, 3, make_metric(10)))
# 08: N=11, K=4
cases.append((11, 4, make_mat(11, 5, 50)))
# 09: N=12, K=2
cases.append((12, 2, make_metric(12)))
# 10: N=12, K=5
cases.append((12, 5, make_mat(12, 10, 1000)))

for idx, (n, k, d) in enumerate(cases, 1):
    with open(f"{_TDIR}/{idx:02d}.in", "w") as f:
        f.write(f"{n} {k}\n")
        for row in d:
            f.write(" ".join(map(str, row)) + "\n")
