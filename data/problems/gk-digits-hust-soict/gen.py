import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

_os.makedirs(_TDIR, exist_ok=True)

def write_test(idx, queries):
    with open(f"{_TDIR}/{idx:02d}.in", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{len(queries)}\n")
        for q in queries:
            f.write(f"{q}\n")

# 01: Sample
write_test(1, [17868, 29119, 49862, 78952, 1000002])

# 02: Edge T = 1, small and impossible N
write_test(2, [1])

# 03: Edge boundary sums (smallest possible ~11000, largest ~108000, negative/zero/large)
write_test(3, [10000, 11000, 12345, 107641, 108641, 1000000000])

# 04-10: Random T up to 50 with mix of valid-range N and out-of-range N
rng = random.Random(202013)
for idx, T in [(4, 5), (5, 10), (6, 20), (7, 30), (8, 40), (9, 50), (10, 50)]:
    qs = []
    for i in range(T):
        if i % 7 == 0:
            qs.append(rng.randint(1, 1000000))
        else:
            qs.append(rng.randint(12000, 106000))
    write_test(idx, qs)
