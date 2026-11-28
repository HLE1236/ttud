import sys, os, random

tdir = sys.argv[1]
rng = random.Random(202611)

cases = [
    "10 30\n28 31 35 30 32 33 34 29 36 31\n",
    "4 10\n5 10 8 10\n",
    "1 0\n1\n",
    "5 -10\n-11 -10 -9 -8 -5\n",
    "6 1000000000\n1000000000 1000000000 -1000000000 0 999999999 1000000000\n",
]

for n, lo, hi, T in [
    (50, -50, 50, 0),
    (500, -1000, 1000, 100),
    (10000, -100000, 100000, -20000),
    (200000, -10**9, 10**9, 0),
    (1000000, -10**9, 10**9, -5 * 10**8),
]:
    arr = [str(rng.randint(lo, hi)) for _ in range(n)]
    cases.append(f"{n} {T}\n" + " ".join(arr) + "\n")

for idx, content in enumerate(cases, 1):
    with open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8") as f:
        f.write(content)
