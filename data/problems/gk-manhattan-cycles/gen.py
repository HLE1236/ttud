import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

random.seed(2024101)
_os.makedirs(_TDIR, exist_ok=True)

cases = []
# 01: sample
cases.append(([(41, 67), (34, 0), (69, 24), (78, 58), (62, 64)], 222))
# 02: n=1
cases.append(([(10, 20)], 1))
# 03: n=2
cases.append(([(0, 0), (3, 4)], 14))
# 04: L too small -> 0
cases.append(([(0, 0), (10, 10), (20, 20), (30, 30)], 10))
# 05: L huge -> (n-1)!
cases.append(([(random.randint(0, 100), random.randint(0, 100)) for _ in range(7)], 100000))
# 06: n=8 medium L
cases.append(([(random.randint(0, 100), random.randint(0, 100)) for _ in range(8)], 450))
# 07: n=9
cases.append(([(random.randint(0, 100), random.randint(0, 100)) for _ in range(9)], 500))
# 08: n=10 tight L
cases.append(([(random.randint(0, 100), random.randint(0, 100)) for _ in range(10)], 380))
# 09: n=10 medium L
cases.append(([(random.randint(0, 100), random.randint(0, 100)) for _ in range(10)], 550))
# 10: n=10 large L
cases.append(([(random.randint(0, 100), random.randint(0, 100)) for _ in range(10)], 100000))

for idx, (pts, L) in enumerate(cases, 1):
    with open(f"{_TDIR}/{idx:02d}.in", "w") as f:
        f.write(f"{len(pts)}\n")
        for x, y in pts:
            f.write(f"{x} {y}\n")
        f.write(f"{L}\n")
