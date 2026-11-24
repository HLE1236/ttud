import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random
import subprocess

random.seed(202223)
_os.makedirs(_TDIR, exist_ok=True)

def write_case(idx, m, n, E, grid):
    in_path = f"{_TDIR}/{idx:02d}.in"
    out_path = f"{_TDIR}/{idx:02d}.out"
    with open(in_path, "w", encoding="utf-8") as f:
        f.write(f"{m} {n} {E}\n")
        for row in grid:
            f.write(" ".join(map(str, row)) + "\n")
    if not _STRESS_MODE:
        res = subprocess.run(["ref.exe"], stdin=open(in_path, "r"), stdout=subprocess.PIPE, check=True, text=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(res.stdout)

# 01: sample
write_case(1, 3, 3, 15, [[1, 3, 1], [2, 5, 3], [4, 2, 1]])
# 02: 1x1 valid
write_case(2, 1, 1, 5, [[5]])
# 03: 1x1 invalid (0 paths)
write_case(3, 1, 1, 4, [[5]])
# 04: 1x5 single path
write_case(4, 1, 5, 20, [[3, 4, 5, 2, 6]])
# 05: 4x4 tight E (only a few paths)
write_case(5, 4, 4, 22, [[random.randint(1, 10) for _ in range(4)] for _ in range(4)])
# 06: 6x6 all paths (E=1000, C(10,5)=252 paths)
write_case(6, 6, 6, 1000, [[random.randint(1, 20) for _ in range(6)] for _ in range(6)])
# 07: 10x10 tight E (pruning test)
g7 = [[random.randint(10, 50) for _ in range(10)] for _ in range(10)]
# find min path sum
dp7 = [[10**9]*10 for _ in range(10)]
dp7[0][0] = g7[0][0]
for i in range(10):
    for j in range(10):
        if i > 0: dp7[i][j] = min(dp7[i][j], dp7[i-1][j] + g7[i][j])
        if j > 0: dp7[i][j] = min(dp7[i][j], dp7[i][j-1] + g7[i][j])
write_case(7, 10, 10, dp7[9][9] + 25, g7)
# 08: 15x15 impossible (E < min_path)
g8 = [[random.randint(20, 80) for _ in range(15)] for _ in range(15)]
write_case(8, 15, 15, 100, g8)
# 09: 15x15 tight E near min_path (tests pruning on max grid)
g9 = [[random.randint(10, 40) for _ in range(15)] for _ in range(15)]
dp9 = [[10**9]*15 for _ in range(15)]
dp9[0][0] = g9[0][0]
for i in range(15):
    for j in range(15):
        if i > 0: dp9[i][j] = min(dp9[i][j], dp9[i-1][j] + g9[i][j])
        if j > 0: dp9[i][j] = min(dp9[i][j], dp9[i][j-1] + g9[i][j])
write_case(9, 15, 15, dp9[14][14] + 15, g9)
# 10: 15x15 with high costs on most cells, low-cost corridor
g10 = [[90 for _ in range(15)] for _ in range(15)]
for i in range(15):
    g10[i][0] = 5
    g10[14][i] = 5
    if i > 0: g10[i][1] = 10
write_case(10, 15, 15, 160, g10)

print("Generated 10 tests for gk-grid-paths-bounded-sum")
