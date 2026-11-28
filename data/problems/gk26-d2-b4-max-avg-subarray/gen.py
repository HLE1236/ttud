import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202624)
cases = [
    "7 3\n2 4 5 1 3 4 1\n",
    "5 2\n-5 -2 -3 -8 -1\n",
    "4 4\n10 20 30 40\n",
    "6 1\n-3 9 -1 12 -5 4\n",
    "8 3\n1 100 1 100 100 1 1 1\n",
]
for n, k, lo, hi in [(50, 5, -100, 100), (500, 20, -1000, 1000), (5000, 100, -10000, 10000), (50000, 500, -100000, 100000), (100000, 2500, -100000, 100000)]:
    arr = [str(rng.randint(lo, hi)) for _ in range(n)]
    cases.append(f"{n} {k}\n" + " ".join(arr) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
