import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202632)
cases = [
    "6\n3 5 3 2 7 4\n0 1 2 2 1\n",
    "3\n2 5 3\n0 2\n",
    "1\n1000000009\n\n",
    "5\n1000000000 1000000000 1000000000 0 999999999\n2 2 2 0\n",
    "4\n0 5 6 7\n0 0 0\n",
]
for n, maxv in [(30, 50), (500, 10000), (10000, 10**9), (100000, 10**9), (200000, 10**9)]:
    a = [str(rng.randint(0, maxv)) for _ in range(n)]
    b = [str(rng.randint(0, 2)) for _ in range(n - 1)]
    cases.append(f"{n}\n" + " ".join(a) + "\n" + " ".join(b) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
