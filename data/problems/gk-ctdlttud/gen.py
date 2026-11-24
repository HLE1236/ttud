import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

_os.makedirs(_TDIR, exist_ok=True)

def write_test(idx, n):
    with open(f"{_TDIR}/{idx:02d}.in", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{n}\n")

# 01: Sample
write_test(1, 300079)

# 02: Edge N = 1 (impossible -> 0)
write_test(2, 1)

# 03: Edge N = 9999999 (impossible -> 0)
write_test(3, 9999999)

# 04-10: Valid and near-boundary sums
# Generate some actual valid sums from random permutations so tests have non-zero answers too
rng = random.Random(202021)
valid_sums = []
for _ in range(10):
    digits = rng.sample(range(10), 6)
    C, T, D, L, G, U = digits
    if C == 0 or T == 0:
        continue
    ctdlgt = C * 100000 + T * 10000 + D * 1000 + L * 100 + G * 10 + T
    ttud = T * 1000 + T * 100 + U * 10 + D
    valid_sums.append(ctdlgt + ttud)

for idx in range(4, 10):
    write_test(idx, valid_sums[(idx - 4) % len(valid_sums)])

# 10: A valid sum near upper bound
write_test(10, 987654)
