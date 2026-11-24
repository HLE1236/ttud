import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random
import subprocess

random.seed(202222)
_os.makedirs(_TDIR, exist_ok=True)

def write_case(idx, n, L, H, arr, queries):
    in_path = f"{_TDIR}/{idx:02d}.in"
    out_path = f"{_TDIR}/{idx:02d}.out"
    with open(in_path, "w", encoding="utf-8") as f:
        f.write(f"{n} {L} {H}\n")
        f.write(" ".join(map(str, arr)) + "\n")
        f.write(f"{len(queries)}\n")
        f.write("\n".join(f"{u} {v}" for u, v in queries) + "\n")
    if not _STRESS_MODE:
        res = subprocess.run(["ref.exe"], stdin=open(in_path, "r"), stdout=subprocess.PIPE, check=True, text=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(res.stdout)

# 01: sample
write_case(1, 6, 20, 50, [5, 8, 12, 15, 7, 10], [(1, 3), (2, 5), (1, 6), (4, 6)])
# 02: exact == H (should NOT count as > H)
write_case(2, 4, 5, 10, [3, 4, 3, 1], [(1, 3), (2, 4), (1, 4), (1, 2)])
# 03: n=1, m=1
write_case(3, 1, 1, 5, [6], [(1, 1)])
# 04: all zeros/small, 0 overload
write_case(4, 100, 10, 1000000000, [1] * 100, [(1, 100), (20, 80), (50, 50)])
# 05: large d[i]=10000, sum > 10^9? No, n=200000 * 10000 = 2e9 (tests long long!)
write_case(5, 200000, 100, 1000000000, [10000] * 200000, [(1, 200000), (1, 100000), (1, 100001), (100000, 200000)])
# 06: medium random n=1000, m=5000
arr6 = [random.randint(1, 10000) for _ in range(1000)]
q6 = [(a := random.randint(1, 1000), random.randint(a, 1000)) for _ in range(5000)]
write_case(6, 1000, 10000, 500000, arr6, q6)
# 07: n=50000, m=100000
arr7 = [random.randint(1, 10000) for _ in range(50000)]
q7 = [(a := random.randint(1, 50000), random.randint(a, 50000)) for _ in range(100000)]
write_case(7, 50000, 100000, 50000000, arr7, q7)
# 08: n=200000, m=500000
arr8 = [random.randint(1, 10000) for _ in range(200000)]
q8 = [(a := random.randint(1, 200000), random.randint(a, 200000)) for _ in range(500000)]
write_case(8, 200000, 1000, 200000000, arr8, q8)
# 09: n=200000, m=2000000 (max constraints)
arr9 = [random.randint(1, 10000) for _ in range(200000)]
q9 = [(a := random.randint(1, 200000), random.randint(a, 200000)) for _ in range(2000000)]
write_case(9, 200000, 1000, 300000000, arr9, q9)
# 10: n=200000, m=2000000 all full-range or near-full-range
arr10 = [random.randint(5000, 10000) for _ in range(200000)]
q10 = [(random.randint(1, 1000), random.randint(199000, 200000)) for _ in range(2000000)]
write_case(10, 200000, 1, 1000000000, arr10, q10)

print("Generated 10 tests for gk-network-traffic-overload")
