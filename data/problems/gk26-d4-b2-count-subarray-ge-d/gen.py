import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202642)
cases = [
    "5 12\n1 6 4 2 9\n",
    "4 100\n10 20 30 15\n",
    "5 1\n1 1 1 1 1\n",
    "1 10\n10\n",
    "6 15\n5 5 5 5 5 5\n",
]
for n, maxv in [(50, 100), (1000, 1000), (20000, 10**6), (200000, 10**9), (500000, 10**9)]:
    arr = [rng.randint(1, maxv) for _ in range(n)]
    D = sum(arr[:max(1, n // 4)])
    cases.append(f"{n} {D}\n" + " ".join(map(str, arr)) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
