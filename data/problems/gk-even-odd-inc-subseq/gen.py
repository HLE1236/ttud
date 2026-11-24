import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

random.seed(2024103)
_os.makedirs(_TDIR, exist_ok=True)

cases = []
# 01: sample
cases.append([5, 2, 3, 4, 6, 7, 8, 9, 10, 11])
# 02: n=1
cases.append([-5])
# 03: all equal
cases.append([4] * 50)
# 04: strictly decreasing -> 1
cases.append([1000 - i for i in range(100)])
# 05: negative and positive mix
cases.append([-10, -7, -8, -5, -6, -3, -4, -1, 0, 1, 2, 3])
# 06: alternating parity increasing
cases.append([i for i in range(200)])
# 07: random n=300
cases.append([random.randint(-1000, 1000) for _ in range(300)])
# 08: random n=1000 small range
cases.append([random.randint(-50, 50) for _ in range(1000)])
# 09: n=1000 all even increasing
cases.append([2 * i - 1000 for i in range(1000)])
# 10: n=1000 random 10^9
cases.append([random.randint(-10**9, 10**9) for _ in range(1000)])

for idx, a in enumerate(cases, 1):
    with open(f"{_TDIR}/{idx:02d}.in", "w") as f:
        f.write(f"{len(a)}\n" + " ".join(map(str, a)) + "\n")
