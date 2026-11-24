import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random
import subprocess

random.seed(202123)
_os.makedirs(_TDIR, exist_ok=True)

def write_case(idx, grid, words):
    in_path = f"{_TDIR}/{idx:02d}.in"
    out_path = f"{_TDIR}/{idx:02d}.out"
    n = len(grid)
    with open(in_path, "w", encoding="utf-8") as f:
        f.write(f"{n}\n")
        for row in grid:
            f.write(row + "\n")
        f.write(f"{len(words)}\n")
        for w in words:
            f.write(w + "\n")
    if not _STRESS_MODE:
        res = subprocess.run(["ref.exe"], stdin=open(in_path, "r"), stdout=subprocess.PIPE, check=True, text=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(res.stdout)

def rand_bits(length):
    return "".join(random.choice("01") for _ in range(length))

# 01: small hand-crafted sample-like
write_case(1, ["0101", "1100", "0011", "1010"], ["01", "110", "00", "1010", "1111"])
# 02: N=1
write_case(2, ["1"], ["0", "1"])
# 03: N=5 all zeros, duplicates in D
write_case(3, ["00000"] * 5, ["0", "00", "000", "00", "0"])
# 04: N=10, no matches
write_case(4, ["0" * 10 for _ in range(10)], ["1", "10", "01", "111"])
# 05: N=30 random, M=500
write_case(5, [rand_bits(30) for _ in range(30)], [rand_bits(random.randint(1, 15)) for _ in range(500)])
# 06: N=50 random, M=5000
write_case(6, [rand_bits(50) for _ in range(50)], [rand_bits(random.randint(1, 30)) for _ in range(5000)])
# 07: N=100 random, M=10000
write_case(7, [rand_bits(100) for _ in range(100)], [rand_bits(random.randint(1, 20)) for _ in range(10000)])
# 08: N=100, M=100000 short words (len 1..15)
write_case(8, [rand_bits(100) for _ in range(100)], [rand_bits(random.randint(1, 15)) for _ in range(100000)])
# 09: N=100, M=100000 max length 50
write_case(9, [rand_bits(100) for _ in range(100)], [rand_bits(random.randint(1, 50)) for _ in range(100000)])
# 10: N=100 all 1s, M=100000 with all prefixes of length 1..50
words_10 = ["1" * k for k in range(1, 51)] + [rand_bits(50) for _ in range(100000 - 50)]
write_case(10, ["1" * 100 for _ in range(100)], words_10)

print("Generated 10 tests for gk-binary-crossword")
