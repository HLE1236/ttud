import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

_os.makedirs(_TDIR, exist_ok=True)

def write_test(idx, k, arr):
    with open(f"{_TDIR}/{idx:02d}.in", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{len(arr)} {k}\n")
        f.write(" ".join(map(str, arr)) + "\n")

# 01: Sample
write_test(1, 3, [2, 4, 5, 1, 3, 4, 1])

# 02: Edge n = 1, k = 1, negative value
write_test(2, 1, [-100000])

# 03: Edge k = n (whole array)
write_test(3, 5, [-10, 20, -5, 15, 3])

# 04: All negative numbers
write_test(4, 3, [-100, -50, -20, -30, -10, -40])

# 05: k = 1, answer is max element
write_test(5, 1, [1, 2, 3, 100000, -100000, 50])

# 06-10: Random tests up to n = 100000
rng = random.Random(202014)
configs = [
    (6, 50, 10, -100, 100),
    (7, 1000, 50, -1000, 1000),
    (8, 20000, 500, -10000, 10000),
    (9, 100000, 1, -100000, 100000),
    (10, 100000, 10000, -100000, 100000),
]
for idx, n, k, lo, hi in configs:
    arr = [rng.randint(lo, hi) for _ in range(n)]
    write_test(idx, k, arr)
