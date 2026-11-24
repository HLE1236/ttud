import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

_os.makedirs(_TDIR, exist_ok=True)

def write_test(idx, p, s):
    with open(f"{_TDIR}/{idx:02d}.in", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{len(p)}\n")
        f.write(" ".join(map(str, p)) + "\n")
        f.write(s + "\n")

def make_valid_ops(rng, n, target_len):
    ops = []
    in_cage = n
    in_corr = 0
    while len(ops) + in_corr < target_len:
        # Bias toward C or H randomly, also allow empty-op edge cases
        if rng.random() < 0.55:
            ops.append("C")
            if in_cage > 0:
                in_cage -= 1
                in_corr += 1
        else:
            ops.append("H")
            if in_corr > 0:
                in_corr -= 1
                in_cage += 1
    ops.extend(["H"] * in_corr)
    return "".join(ops)

# 01: Sample
write_test(1, [3, 1, 4, 2], "CCHCCHHH")

# 02: Edge n = 1, s = "H" (corridor empty -> no-op)
write_test(2, [1], "H")

# 03: Edge n = 1, s = "CCHH" (extra C and H on empty)
write_test(3, [1], "CCHH")

# 04: n = 5, all C then all H (reverses order)
write_test(4, [1, 2, 3, 4, 5], "CCCCCHHHHH")

# 05-10: Random tests up to n = 100000, |s| = 1000000
rng = random.Random(202012)
configs = [
    (5, 10, 50),
    (6, 100, 500),
    (7, 1000, 5000),
    (8, 20000, 100000),
    (9, 100000, 500000),
    (10, 100000, 1000000),
]
for idx, n, slen in configs:
    p = list(range(1, n + 1))
    rng.shuffle(p)
    s = make_valid_ops(rng, n, slen)
    write_test(idx, p, s)
