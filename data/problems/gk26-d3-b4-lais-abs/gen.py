import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202634)
cases = [
    "14\n2 34 4 -3 4 5 42 -6 45 7 9 10 11 12\n",
    "5\n0 -5 -2 0 -9\n",
    "4\n0 0 0 0\n",
    "10\n107 -249 14 -7 -5 17 -9 -44 41 -22\n",
    "8\n-1 2 -3 4 -5 6 -7 8\n",
]
for n, lim in [(30, 50), (500, 1000), (5000, 100000), (100000, 10**9), (200000, 10**9)]:
    arr = [str(rng.randint(-lim, lim)) for _ in range(n)]
    cases.append(f"{n}\n" + " ".join(arr) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
