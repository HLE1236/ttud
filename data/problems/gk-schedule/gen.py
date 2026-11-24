import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random
import subprocess

random.seed(202022)
_os.makedirs(_TDIR, exist_ok=True)

cases = [
    # 01: sample
    (5, [4, 3, 2, 3, 2]),
    # 02: n=1
    (1, [6]),
    # 03: all 6s
    (6, [6, 6, 6, 6, 6, 6]),
    # 04: all 1s (n=15)
    (15, [1] * 15),
    # 05: tight packing 4+2, 3+3
    (8, [4, 2, 4, 2, 3, 3, 5, 1]),
    # 06: 2s and 3s
    (12, [2, 2, 2, 3, 3, 3, 2, 3, 2, 3, 2, 3]),
    # 07: n=15 mixed
    (15, [5, 4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1]),
    # 08: n=15 random
    (15, [random.randint(1, 6) for _ in range(15)]),
    # 09: n=15 random hard
    (15, [random.randint(2, 5) for _ in range(15)]),
    # 10: n=15 all 2s and 5s
    (15, [5, 5, 5, 5, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2]),
]

for idx, (n, arr) in enumerate(cases, 1):
    in_path = f"{_TDIR}/{idx:02d}.in"
    out_path = f"{_TDIR}/{idx:02d}.out"
    with open(in_path, "w", encoding="utf-8") as f:
        f.write(f"{n}\n")
        f.write(" ".join(map(str, arr)) + "\n")
    if not _STRESS_MODE:
        res = subprocess.run(["ref.exe"], stdin=open(in_path, "r"), stdout=subprocess.PIPE, check=True, text=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(res.stdout)
print("Generated 10 tests for gk-schedule")
