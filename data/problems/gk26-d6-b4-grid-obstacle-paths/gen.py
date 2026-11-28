import sys, os, random
tdir = sys.argv[1]
rng = random.Random(202664)
cases = [
    "3 3 0\n0 0 0\n0 1 0\n0 0 0\n",
    "3 3 1\n0 2 0\n2 1 0\n0 2 0\n",
    "2 2 0\n1 0\n0 0\n",
    "2 2 1\n2 0\n0 2\n",
    "4 4 2\n0 2 0 0\n0 1 2 0\n2 0 0 2\n0 0 2 0\n",
]
for m, n, K in [(15, 20, 3), (50, 50, 5), (150, 150, 6), (300, 300, 8), (500, 500, 10)]:
    rows = []
    for i in range(m):
        row = []
        for j in range(n):
            if (i == 0 and j == 0) or (i == m - 1 and j == n - 1):
                row.append(0)
            else:
                r = rng.random()
                row.append(1 if r < 0.12 else (2 if r < 0.25 else 0))
        rows.append(" ".join(map(str, row)))
    cases.append(f"{m} {n} {K}\n" + "\n".join(rows) + "\n")
for idx, c in enumerate(cases, 1):
    open(os.path.join(tdir, f"{idx:02d}.in"), "w", encoding="utf-8").write(c)
