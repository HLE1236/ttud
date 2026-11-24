import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

_os.makedirs(_TDIR, exist_ok=True)

def write_test(idx, arr):
    with open(f"{_TDIR}/{idx:02d}.in", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{len(arr)}\n")
        f.write(" ".join(map(str, arr)) + "\n")

# 01: Sample
write_test(1, [3, 6, 1, 7, 8, 2])

# 02: Edge n = 1
write_test(2, [42])

# 03: Strictly increasing -> 1 segment
write_test(3, list(range(1, 1001)))

# 04: Equal elements -> n segments (strictly increasing required)
write_test(4, [5] * 1000)

# 05: Strictly decreasing -> n segments
write_test(5, list(range(1000, 0, -1)))

# 06-10: Random tests up to n = 100000
rng = random.Random(202011)
write_test(6, [rng.randint(0, 100) for _ in range(100)])
write_test(7, [rng.randint(0, 1000) for _ in range(5000)])
write_test(8, [rng.randint(0, 10**9) for _ in range(50000)])
write_test(9, list(range(0, 100000)))
write_test(10, [rng.randint(0, 10**9) for _ in range(100000)])
