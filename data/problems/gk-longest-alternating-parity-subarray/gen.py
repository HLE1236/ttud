import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

random.seed(2023201)
_os.makedirs(_TDIR, exist_ok=True)

def solve(a):
    cur = 1
    ans = 1
    for i in range(1, len(a)):
        if (a[i] & 1) != (a[i - 1] & 1):
            cur += 1
        else:
            cur = 1
        ans = max(ans, cur)
    return ans if ans >= 2 else 0

cases = []
# 01: sample
cases.append([1, 2, 3, 4, 5, 9, 8, 5, 8, 10])
# 02: n=2 same parity -> 0
cases.append([4, 8])
# 03: n=2 diff parity -> 2
cases.append([7, 10])
# 04: all odd -> 0
cases.append([2 * i + 1 for i in range(50)])
# 05: all alternating
cases.append([(i % 2) + 1 + 2 * random.randint(0, 100) for i in range(100)])
# 06: alternating at the end
cases.append([2] * 30 + [1, 2, 3, 4, 5, 6, 7])
# 07: random n=1000
cases.append([random.randint(1, 1000000) for _ in range(1000)])
# 08: random with forced runs n=10000
a8 = []
for _ in range(200):
    L = random.randint(1, 80)
    p = random.randint(0, 1)
    for k in range(L):
        a8.append(random.randint(1, 500000) * 2 - ((p + k) & 1))
cases.append(a8[:10000])
# 09: max n=100000 alternating
cases.append([random.randint(1, 499999) * 2 + (i & 1) for i in range(100000)])
# 10: max n=100000 random
cases.append([random.randint(1, 1000000) for _ in range(100000)])

for idx, a in enumerate(cases, 1):
    with open(f"{_TDIR}/{idx:02d}.in", "w") as f:
        f.write(f"{len(a)}\n" + " ".join(map(str, a)) + "\n")
    with open(f"{_TDIR}/{idx:02d}.out", "w") as f:
        f.write(f"{solve(a)}\n")
