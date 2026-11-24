import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random
import subprocess

random.seed(2023202)
_os.makedirs(_TDIR, exist_ok=True)

def make_mat(n, lo=1, hi=20):
    sz = 2 * n + 1
    c = [[0]*sz for _ in range(sz)]
    for i in range(sz):
        for j in range(sz):
            if i != j:
                c[i][j] = random.randint(lo, hi)
    return c

cases = []
# 01: sample
cases.append((3, 2, 5, [
    [0, 8, 5, 1, 10, 5, 9],
    [9, 0, 5, 6, 6, 2, 8],
    [2, 2, 0, 3, 8, 7, 2],
    [5, 3, 4, 0, 3, 2, 7],
    [9, 6, 8, 7, 0, 9, 10],
    [3, 8, 10, 6, 5, 0, 2],
    [3, 4, 4, 5, 2, 2, 0]
]))
# 02: n=1 feasible
cases.append((1, 1, 5, [[0, 3, 4], [2, 0, 5], [6, 1, 0]]))
# 03: n=1 infeasible (-1)
cases.append((1, 1, 10, [[0, 3, 4], [2, 0, 5], [6, 1, 0]]))
# 04: k=1 (must drop immediately after pickup) infeasible if any c[i][i+n] < D
cases.append((3, 1, 12, make_mat(3, 1, 10)))
# 05: k=1 feasible
cases.append((4, 1, 5, make_mat(4, 5, 15)))
# 06: n=5, k=2
cases.append((5, 2, 12, make_mat(5, 2, 20)))
# 07: n=7, k=3
cases.append((7, 3, 15, make_mat(7, 2, 25)))
# 08: n=9, k=3
cases.append((9, 3, 10, make_mat(9, 1, 30)))
# 09: n=10, k=4
cases.append((10, 4, 20, make_mat(10, 5, 40)))
# 10: n=11, k=3 structured instance
c10 = make_mat(11, 15, 30)
tour10 = [0, 1, 2, 12, 3, 13, 4, 14, 5, 15, 6, 16, 7, 17, 8, 18, 9, 19, 10, 20, 11, 21, 22, 0]
# Fix tour10 so 11 is dropped at 22 and 1 dropped at 12:
tour10 = [0, 1, 2, 12, 3, 13, 4, 14, 5, 15, 6, 16, 7, 17, 8, 18, 9, 19, 10, 20, 11, 21, 22, 0]
for a, b in zip(tour10, tour10[1:]):
    c10[a][b] = 5
cases.append((11, 3, 10, c10))

for idx, (n, k, D, c) in enumerate(cases, 1):
    with open(f"{_TDIR}/{idx:02d}.in", "w") as f:
        f.write(f"{n} {k} {D}\n")
        for row in c:
            f.write(" ".join(map(str, row)) + "\n")
