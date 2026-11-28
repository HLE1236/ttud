import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202644)
cases = [
    "4 4\n1 3 1 5\n2 2 4 1\n5 0 2 3\n0 6 1 2\n",
    "2 3\n10 1 10\n1 20 1\n",
    "3 2\n0 0\n0 0\n0 0\n",
    "5 5\n9 1 1 1 9\n1 1 1 1 1\n1 1 9 1 1\n1 1 1 9 1\n1 9 1 1 1\n",
]
for m, n, hi in [(10, 15, 50), (50, 80, 500), (200, 200, 10000), (500, 500, 100000), (800, 1000, 1000000), (1000, 1000, 1000000)]:
    rows = [" ".join(str(rng.randint(0, hi)) for _ in range(n)) for _ in range(m)]
    cases.append(f"{m} {n}\n" + "\n".join(rows) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
