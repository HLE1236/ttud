import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

random.seed(2023203)
_os.makedirs(_TDIR, exist_ok=True)

cases = []
# 01: sample
cases.append([
    [107, -249, 14, -7, -5, 17, -9, -44, 41, -22],
    [155, 19, 104, -17, 5, 39, 69, -32, 7, 6, -155, -27, 39, -19, -15]
])
# 02: n=1, negative numbers
cases.append([[-1000000000], [0], [7]])
# 03: strictly increasing -> 1
cases.append([[i for i in range(-10, 40)]])
# 04: strictly decreasing same parity -> 1
cases.append([[1000 - 2*i for i in range(100)]])
# 05: strictly decreasing alternating parity -> n
cases.append([[1000 - i for i in range(100)]])
# 06: random T=5, n=500
cases.append([[random.randint(-1000, 1000) for _ in range(500)] for _ in range(5)])
# 07: random T=10, n=2000
cases.append([[random.randint(-10**9, 10**9) for _ in range(2000)] for _ in range(10)])
# 08: random T=5, n=10000
cases.append([[random.randint(-10**9, 10**9) for _ in range(10000)] for _ in range(5)])
# 09: T=2, n=100000 decreasing alternating
cases.append([[10**9 - i for i in range(100000)], [-10**9 + i for i in range(100000)]])
# 10: T=10, n=100000 random
cases.append([[random.randint(-10**9, 10**9) for _ in range(100000)] for _ in range(10)])

for idx, tc in enumerate(cases, 1):
    with open(f"{_TDIR}/{idx:02d}.in", "w") as f:
        f.write(f"{len(tc)}\n")
        for arr in tc:
            f.write(f"{len(arr)}\n" + " ".join(map(str, arr)) + "\n")
