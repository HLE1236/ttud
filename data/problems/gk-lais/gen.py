import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random
import subprocess

random.seed(202023)
_os.makedirs(_TDIR, exist_ok=True)

def write_case(idx, arr):
    in_path = f"{_TDIR}/{idx:02d}.in"
    out_path = f"{_TDIR}/{idx:02d}.out"
    with open(in_path, "w", encoding="utf-8") as f:
        f.write(f"{len(arr)}\n")
        f.write(" ".join(map(str, arr)) + "\n")
    if not _STRESS_MODE:
        res = subprocess.run(["ref.exe"], stdin=open(in_path, "r"), stdout=subprocess.PIPE, check=True, text=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(res.stdout)

# 01: sample
write_case(1, [2, 34, 4, -3, 4, 5, 42, -6, 45, 7, 9, 10, 11, 12])
# 02: all zeros
write_case(2, [0, 0, 0, 0, 0])
# 03: single non-zero
write_case(3, [0, -5, 0])
# 04: strictly alternating and increasing abs
write_case(4, [1, -2, 3, -4, 5, -6, 7, -8, 9, -10])
# 05: same sign only
write_case(5, [1, 2, 3, 4, 5, 6, 7, 8])
# 06: equal abs values (cannot strictly increase)
write_case(6, [5, -5, 5, -5, 5, -5])
# 07: n=1000 random with zeros and extremes
write_case(7, [random.choice([0, random.randint(-10**9, 10**9)]) for _ in range(1000)])
# 08: n=100000 alternating with noise
write_case(8, [((-1)**i) * (i + 1) if i % 3 != 0 else random.randint(-1000, 1000) for i in range(100000)])
# 09: n=1000000 random
write_case(9, [random.randint(-10**9, 10**9) for _ in range(1000000)])
# 10: n=1000000 worst-case strictly increasing alternating
write_case(10, [((-1)**i) * (i + 1) for i in range(1000000)])

print("Generated 10 tests for gk-lais")
