import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random
import subprocess

random.seed(202221)
_os.makedirs(_TDIR, exist_ok=True)

def write_case(idx, n, A, B, arr):
    in_path = f"{_TDIR}/{idx:02d}.in"
    out_path = f"{_TDIR}/{idx:02d}.out"
    with open(in_path, "w", encoding="utf-8") as f:
        f.write(f"{n} {A} {B}\n")
        f.write(" ".join(map(str, arr)) + "\n")
    if not _STRESS_MODE:
        res = subprocess.run(["ref.exe"], stdin=open(in_path, "r"), stdout=subprocess.PIPE, check=True, text=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(res.stdout)

# 01: sample
write_case(1, 6, 50, 150, [30, 60, 120, 180, 40, 200])
# 02: boundary A and B (A and B themselves should NOT be counted)
write_case(2, 5, 50, 150, [49, 50, 100, 150, 151])
# 03: n=1 below A
write_case(3, 1, 10, 20, [0])
# 04: n=1 inside [A, B]
write_case(4, 1, 10, 20, [15])
# 05: all inside [A, B] -> 0
write_case(5, 100, 100, 500, [random.randint(100, 500) for _ in range(100)])
# 06: all outside [A, B] -> n
write_case(6, 100, 100, 500, [random.choice([random.randint(0, 99), random.randint(501, 1000)]) for _ in range(100)])
# 07: n=10000 random
write_case(7, 10000, 250, 750, [random.randint(0, 1000) for _ in range(10000)])
# 08: n=200000 random
write_case(8, 200000, 1, 1000, [random.randint(0, 1000) for _ in range(200000)])
# 09: n=200000 tight A=500, B=501
write_case(9, 200000, 500, 501, [random.randint(0, 1000) for _ in range(200000)])
# 10: n=200000 general max
write_case(10, 200000, 120, 880, [random.randint(0, 1000) for _ in range(200000)])

print("Generated 10 tests for gk-air-quality-pm25")
