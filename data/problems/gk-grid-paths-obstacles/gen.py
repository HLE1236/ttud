import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

random.seed(2024104)
_os.makedirs(_TDIR, exist_ok=True)

cases = []
# 01: sample 1
cases.append((3, 3, [[0,0,0],[0,1,0],[0,0,0]]))
# 02: sample 2
cases.append((2, 2, [[0,1],[0,0]]))
# 03: 1x1
cases.append((1, 1, [[0]]))
# 04: blocked completely -> 0
cases.append((4, 4, [[0,1,0,0],[1,0,0,0],[0,0,0,0],[0,0,0,0]]))
# 05: 1x1000 no obstacles
cases.append((1, 1000, [[0]*1000]))
# 06: 10x10 random 20% obstacles
g6 = [[1 if random.random() < 0.2 else 0 for _ in range(10)] for _ in range(10)]
g6[0][0] = g6[9][9] = 0
cases.append((10, 10, g6))
# 07: 100x100 sparse obstacles
g7 = [[1 if random.random() < 0.05 else 0 for _ in range(100)] for _ in range(100)]
g7[0][0] = g7[99][99] = 0
cases.append((100, 100, g7))
# 08: 1000x1000 no obstacles (tests MOD)
cases.append((1000, 1000, [[0]*1000 for _ in range(1000)]))
# 09: 1000x1000 sparse obstacles
g9 = [[1 if random.random() < 0.02 else 0 for _ in range(1000)] for _ in range(1000)]
g9[0][0] = g9[999][999] = 0
cases.append((1000, 1000, g9))
# 10: 1000x1000 diagonal wall with 1 gap
g10 = [[0]*1000 for _ in range(1000)]
for i in range(1000):
    if i != 500:
        g10[i][999 - i] = 1
cases.append((1000, 1000, g10))

for idx, (m, n, g) in enumerate(cases, 1):
    with open(f"{_TDIR}/{idx:02d}.in", "w") as f:
        f.write(f"{m} {n}\n")
        for row in g:
            f.write(" ".join(map(str, row)) + "\n")
