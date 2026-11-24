import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

_os.makedirs(_TDIR, exist_ok=True)

def write_test(idx, n, a, b):
    with open(f"{_TDIR}/{idx:02d}.in", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{n}\n")
        f.write(" ".join(map(str, a)) + "\n")
        f.write(" ".join(map(str, b)) + "\n")

# 01: Sample
write_test(1, 6, [3, 5, 3, 2, 7, 4], [0, 1, 2, 2, 1])

# 02: Edge n = 1
write_test(2, 1, [1000000008], [])

# 03: Negative intermediate / final result mod 10^9+7
write_test(3, 4, [1, 10, 20, 5], [0, 0, 1])

# 04: All multiplications, large values
write_test(4, 5, [1000000000] * 5, [2, 2, 2, 2])

# 05: All subtractions
write_test(5, 5, [10, 20, 30, 40, 50], [0, 0, 0, 0])

# 06-10: Random tests up to n = 100000
rng = random.Random(20172)
configs = [
    (6, 100, 1000, [0, 1, 2]),
    (7, 1000, 100000, [0, 1, 2]),
    (8, 50000, 1000000000, [0, 1, 2]),
    (9, 100000, 1000000000, [2, 2, 2, 0, 1]),
    (10, 100000, 1000000000, [0, 1, 2]),
]
for idx, n, max_a, ops in configs:
    a = [rng.randint(1, max_a) for _ in range(n)]
    b = [rng.choice(ops) for _ in range(n - 1)]
    write_test(idx, n, a, b)
