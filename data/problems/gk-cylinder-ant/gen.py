import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

random.seed(2024102)
_os.makedirs(_TDIR, exist_ok=True)

cases = []
# 01: sample
cases.append((4, 4, [[1, 3, 1, 5], [2, 2, 4, 1], [5, 0, 2, 3], [0, 6, 1, 2]]))
# 02: 1x1
cases.append((1, 1, [[42]]))
# 03: M=1, N=10
cases.append((1, 10, [[random.randint(0, 500) for _ in range(10)]]))
# 04: M=10, N=1
cases.append((10, 1, [[random.randint(0, 500)] for _ in range(10)]))
# 05: all zeros
cases.append((20, 20, [[0]*20 for _ in range(20)]))
# 06: 50x50 random
cases.append((50, 50, [[random.randint(0, 500) for _ in range(50)] for _ in range(50)]))
# 07: 200x300 random
cases.append((200, 300, [[random.randint(0, 500) for _ in range(300)] for _ in range(200)]))
# 08: 1000x1000 all 500
cases.append((1000, 1000, [[500]*1000 for _ in range(1000)]))
# 09: 1000x1000 wrap-around spiral
g9 = [[0]*1000 for _ in range(1000)]
for j in range(1000):
    g9[(j * 999) % 1000][j] = 500
cases.append((1000, 1000, g9))
# 10: 1000x1000 random
cases.append((1000, 1000, [[random.randint(0, 500) for _ in range(1000)] for _ in range(1000)]))

for idx, (M, N, g) in enumerate(cases, 1):
    with open(f"{_TDIR}/{idx:02d}.in", "w") as f:
        f.write(f"{M} {N}\n")
        for row in g:
            f.write(" ".join(map(str, row)) + "\n")
