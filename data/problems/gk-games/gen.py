import sys as _sys, os as _os
_TDIR = _sys.argv[1] if len(_sys.argv) > 1 else "tests"
_STRESS_MODE = len(_sys.argv) > 1
import os
import random

_os.makedirs(_TDIR, exist_ok=True)

def write_test(idx, lines):
    with open(f"{_TDIR}/{idx:02d}.in", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

# 01-03: Samples
write_test(1, ["3", "1 2", "2 4", "3 4"])
write_test(2, ["4", "100 42", "42 100", "5 42", "100 5"])
write_test(3, ["2", "1 2", "1 2"])

# 04: Min n=2, both match each other
write_test(4, ["2", "1 2", "2 1"])

# 05: n=30, all teams have same home=1, away=2 -> 0 matches
write_test(5, ["30"] + ["1 2" for _ in range(30)])

# 06: n=30, 15 teams (1,2) and 15 teams (2,1) -> 15*15*2 = 450 matches
write_test(6, ["30"] + ["1 2" if i < 15 else "2 1" for i in range(30)])

# 07-10: Random tests up to n=30
rng = random.Random(20171)
for idx, n, max_c in [(7, 10, 5), (8, 20, 10), (9, 30, 20), (10, 30, 100)]:
    lines = [str(n)]
    for _ in range(n):
        h = rng.randint(1, max_c)
        a = rng.randint(1, max_c)
        while a == h:
            a = rng.randint(1, max_c)
        lines.append(f"{h} {a}")
    write_test(idx, lines)
